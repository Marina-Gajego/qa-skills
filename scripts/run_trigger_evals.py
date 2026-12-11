#!/usr/bin/env python3
"""Trigger eval for one skill: does its `description` make Claude load it for the right requests?

Runs locally only (it calls `claude -p` and uses your account); never in CI.

Detection follows skill-creator's scripts/run_eval.py: the description under test is installed as a
temporary command `<skill>-skill-<id>`, and a run counts as triggered when Claude's first tool call
is Skill (or Read) naming that command. Two differences, both found while running it on this repo:
  - every run gets its own project folder. With one shared folder, parallel runs see each other's
    temporary command, pick one of the copies, and the others are scored as "not triggered";
  - a run that gets no answer at all (usage limit, auth or API error) is an ERROR and is retried on
    the next invocation, instead of being counted as "not triggered".
The other skills of this repo are installed next to it, so they compete for their own requests,
as they do when someone installs the whole plugin. Run it from outside this repo's .claude/skills:
it builds its folders under --work-dir.

Usage:
  python3 scripts/run_trigger_evals.py test-design --runs 3 --workers 4 --model claude-sonnet-5-5
Progress is saved in <work-dir>/<skill>.state.json; run the same command again to resume.
"""
import argparse
import json
import os
import select
import shutil
import subprocess
import sys
import tempfile
import time
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from validate_skills import parse_frontmatter  # noqa: E402


class RunError(Exception):
    pass


def setup(skill, work):
    """A project folder whose .claude/skills holds every other skill of the repo."""
    base = work / skill
    skills_dir = base / ".claude" / "skills"
    skills_dir.mkdir(parents=True, exist_ok=True)
    for other in sorted((ROOT / "skills").iterdir()):
        link = skills_dir / other.name
        if other.is_dir() and other.name != skill and not other.name.endswith("-workspace") and not link.exists():
            link.symlink_to(other)
    return base


def run_once(query, skill, description, base, model, timeout):
    project = Path(tempfile.mkdtemp(prefix="run-", dir=base.parent))
    (project / ".claude").mkdir()
    (project / ".claude" / "skills").symlink_to(base / ".claude" / "skills")
    name = f"{skill}-skill-{uuid.uuid4().hex[:8]}"
    commands = project / ".claude" / "commands"
    commands.mkdir()
    desc = "\n  ".join(description.split("\n"))
    (commands / f"{name}.md").write_text(f"---\ndescription: |\n  {desc}\n---\n\n# {skill}\n\nThis skill handles: {description}\n")
    env = {k: v for k, v in os.environ.items() if k != "CLAUDECODE"}
    proc = subprocess.Popen(["claude", "-p", query, "--output-format", "stream-json", "--verbose",
                             "--include-partial-messages", "--model", model],
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=project, env=env)
    buf, pending, acc, answered, start = "", None, "", False, time.time()
    try:
        while time.time() - start < timeout:
            if proc.poll() is None:
                ready, _, _ = select.select([proc.stdout], [], [], 1.0)
                if not ready:
                    continue
                chunk = os.read(proc.stdout.fileno(), 8192)
                if not chunk:
                    break
                buf += chunk.decode("utf-8", "replace")
            else:
                buf += (proc.stdout.read() or b"").decode("utf-8", "replace")
            while "\n" in buf:
                line, buf = buf.split("\n", 1)
                try:
                    ev = json.loads(line)
                except ValueError:
                    continue
                if ev.get("type") == "result" and ev.get("is_error"):
                    raise RunError(str(ev.get("result") or ev.get("subtype"))[:200])
                if ev.get("type") != "stream_event":
                    continue
                answered = True
                se = ev.get("event", {})
                kind = se.get("type", "")
                if kind == "content_block_start":
                    block = se.get("content_block", {})
                    if block.get("type") == "tool_use":
                        if block.get("name") in ("Skill", "Read"):
                            pending, acc = block.get("name"), ""
                        else:
                            return False
                elif kind == "content_block_delta" and pending:
                    acc += se.get("delta", {}).get("partial_json", "")
                    if name in acc:
                        return True
                elif kind in ("content_block_stop", "message_stop"):
                    if pending:
                        return name in acc
                    if kind == "message_stop":
                        return False
            if proc.poll() is not None:
                break
        if not answered:
            err = (proc.stderr.read() or b"").decode("utf-8", "replace")[:200] if proc.poll() is not None else "timeout"
            raise RunError(f"no answer: {err}")
        return False
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait()
        shutil.rmtree(project, ignore_errors=True)


def report(items, state):
    tp = fn = fp = tn = 0
    misses = []
    for it in items:
        runs = state.get(it["query"], [])
        triggered = bool(runs) and sum(runs) / len(runs) >= 0.5
        if it["should_trigger"]:
            tp, fn = (tp + 1, fn) if triggered else (tp, fn + 1)
        else:
            fp, tn = (fp + 1, tn) if triggered else (fp, tn + 1)
        if triggered != it["should_trigger"]:
            misses.append(f"  {'FN' if it['should_trigger'] else 'FP'} {sum(runs)}/{len(runs)}  {it['query']}")
    print(f"correct {tp + tn}/{len(items)}  (true positives {tp}, false negatives {fn}, "
          f"false positives {fp}, true negatives {tn})")
    print("\n".join(misses))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("skill")
    ap.add_argument("--runs", type=int, default=3, help="runs per query (a query triggers on >= half)")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--model", default="claude-sonnet-5-5")
    ap.add_argument("--timeout", type=int, default=90)
    ap.add_argument("--work-dir", default=os.path.join(tempfile.gettempdir(), "qa-skills-trigger-evals"))
    a = ap.parse_args()

    skill_md = ROOT / "skills" / a.skill / "SKILL.md"
    description = parse_frontmatter(skill_md.read_text(encoding="utf-8"))["description"]
    items = json.loads((ROOT / "skills" / a.skill / "evals" / "triggers.json").read_text(encoding="utf-8"))
    work = Path(a.work_dir)
    base = setup(a.skill, work)
    state_path = work / f"{a.skill}.state.json"
    state = json.loads(state_path.read_text()) if state_path.exists() else {}

    todo = [it["query"] for it in items for _ in range(a.runs - len(state.get(it["query"], [])))]
    errors = 0
    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        futures = {ex.submit(run_once, q, a.skill, description, base, a.model, a.timeout): q for q in todo}
        for f in as_completed(futures):
            try:
                state.setdefault(futures[f], []).append(f.result())
            except Exception as e:  # noqa: BLE001 - every failure is retried on the next invocation
                errors += 1
                print(f"ERROR {e}", file=sys.stderr)
            state_path.write_text(json.dumps(state, ensure_ascii=False, indent=1))

    complete = sum(1 for it in items if len(state.get(it["query"], [])) >= a.runs)
    print(f"{a.skill}: {complete}/{len(items)} queries complete, model {a.model}, {a.runs} runs each")
    if errors:
        print(f"{errors} runs failed (usage limit, auth or API); run the same command again to resume")
        sys.exit(3)
    report(items, state)


if __name__ == "__main__":
    main()
