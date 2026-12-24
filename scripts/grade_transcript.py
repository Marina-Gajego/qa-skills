#!/usr/bin/env python3
"""Grade a `claude -p` stream-json transcript against an eval case's graders/ with an LLM judge.

Runs locally only (it calls `claude -p`); never in CI. Use it for cases `claude plugin eval` can't
run: its sandbox blocks shell access to localhost and, in our runs, didn't load the plugin's MCP
servers, so a real session on a local app has to run as a normal `claude -p` session (see
skills/exploratory-testing/evals/README.md) and be graded here with the same criteria.

Usage: python3 scripts/grade_transcript.py <transcript.jsonl> <case_dir> <workdir> <out.json> [votes]
One judge call per vote grades every criterion at once and answers JSON; a criterion passes
on a majority of votes. The judge sees the condensed transcript (assistant text, tool calls,
truncated tool results), the final reply with its word count, and every Markdown, test-code and feature file the session wrote under
<workdir> (dependency and build folders skipped).
"""
import json, os, subprocess, sys
from pathlib import Path


def criteria(case_dir):
    out = []
    for f in sorted((Path(case_dir) / "graders").glob("*.md")):
        text = f.read_text()
        body = text.split("---", 2)[2].strip() if text.startswith("---") else text.strip()
        out.append((f.stem, body))
    return out


def condense(path, limit=60000):
    lines = []
    for raw in open(path, encoding="utf-8"):
        try:
            e = json.loads(raw)
        except ValueError:
            continue
        if e.get("type") == "assistant":
            for c in e["message"]["content"]:
                if c.get("type") == "text":
                    lines.append("ASSISTANT: " + c["text"])
                elif c.get("type") == "tool_use":
                    lines.append(f"TOOL CALL {c['name']}: " + json.dumps(c["input"], ensure_ascii=False)[:600])
        elif e.get("type") == "user":
            for c in e["message"].get("content", []):
                if isinstance(c, dict) and c.get("type") == "tool_result":
                    t = c.get("content")
                    t = t if isinstance(t, str) else json.dumps(t, ensure_ascii=False)
                    lines.append("TOOL RESULT: " + t[:500])
        elif e.get("type") == "result":
            lines.append(f"RESULT: turns={e.get('num_turns')} error={e.get('is_error')}")
    text = "\n".join(lines)
    return text if len(text) <= limit else text[: limit // 2] + "\n...[middle cut]...\n" + text[-limit // 2:]


WRITTEN_EXT = {".md", ".feature", ".ts", ".tsx", ".js", ".mjs", ".java", ".py", ".kt", ".cs", ".rb", ".go"}
SKIP_DIRS = {"node_modules", ".git", "target", "dist", "build", "test-results", "playwright-report", ".gradle"}


def written_files(workdir, since, total=300000):
    out, size = [], 0
    for p in sorted(Path(workdir).rglob("*")):
        if p.suffix not in WRITTEN_EXT or SKIP_DIRS & set(p.parts) or not p.is_file() or p.stat().st_mtime < since:
            continue
        block = f"=== FILE {p.relative_to(workdir)}\n{p.read_text(errors='replace')[:15000]}"
        if size + len(block) > total:
            out.append(f"=== FILE {p.relative_to(workdir)} (not shown: evidence size limit reached)")
            continue
        out.append(block); size += len(block)
    return "\n\n".join(out) or "(no file written during the session)"


def final_reply(path):
    reply = ""
    for raw in open(path, encoding="utf-8"):
        try:
            e = json.loads(raw)
        except ValueError:
            continue
        if e.get("type") == "result":
            reply = e.get("result") or ""
    return reply


def main():
    transcript, case_dir, workdir, out = sys.argv[1:5]
    votes = int(sys.argv[5]) if len(sys.argv) > 5 else 3
    since = os.stat(transcript).st_birthtime  # files the setup script cloned seconds before are not the session's
    crit = criteria(case_dir)
    prompt = (
        "You are grading one run of an AI agent against fixed criteria. Judge only from the evidence "
        "below; when the evidence doesn't show a criterion was met, it FAILS.\n\n"
        "CRITERIA:\n" + "\n".join(f"- {n}: {b}" for n, b in crit) +
        "\n\nTRANSCRIPT (condensed):\n" + condense(transcript) +
        # Judges miscount long replies; the script counts the words so length criteria are checked against a number.
        f"\n\nFINAL REPLY TO THE USER ({len(final_reply(transcript).split())} words, counted by script — "
        "use this count for any length criterion; earlier ASSISTANT lines are progress notes, not the reply):\n"
        + final_reply(transcript) +
        "\n\nFILES WRITTEN BY THE SESSION:\n" + written_files(workdir, since) +
        '\n\nAnswer with JSON only: {"<criterion id>": {"pass": true|false, "why": "<one sentence>"}, ...} '
        "with every criterion id above."
    )
    env = {k: v for k, v in os.environ.items() if k != "CLAUDECODE"}
    results = []
    for _ in range(votes):
        r = subprocess.run(["claude", "-p", prompt, "--model", "claude-sonnet-5-5", "--tools", ""],
                           capture_output=True, text=True, env=env, cwd="/tmp")
        txt = r.stdout.strip()
        txt = txt[txt.find("{"): txt.rfind("}") + 1]
        results.append(json.loads(txt))
    final = {}
    for n, _ in crit:
        v = [bool(res.get(n, {}).get("pass")) for res in results]
        final[n] = {"pass": sum(v) > len(v) / 2, "votes": v, "why": results[0].get(n, {}).get("why", "")}
    json.dump(final, open(out, "w"), indent=1, ensure_ascii=False)
    print(f"{sum(1 for x in final.values() if x['pass'])}/{len(final)}")
    for n, x in final.items():
        if not x["pass"]:
            print("  FAIL", n, x["votes"], x["why"][:150])


if __name__ == "__main__":
    main()
