#!/usr/bin/env python3
"""Static checks for this repository's skills. Standard library only; no LLM, no network.

Frontmatter and naming are also checked by the official validator
(`skills-ref validate`, https://github.com/agentskills/agentskills/tree/main/skills-ref),
which CI runs too. This script adds the rules that are specific to this repository
(CONTRIBUTING.md): symlinks in .claude/skills/, labels.md, eval structure and
no machine-specific absolute paths.

Usage: python3 scripts/validate_skills.py [repo_root]
Exit code 0 when every check passes, 1 otherwise.
"""
import json
import os
import re
import subprocess
import sys

MAX_NAME = 64
MAX_DESCRIPTION = 1024
MAX_SKILL_LINES = 500
SEMVER_RE = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
# /Users/<name>/ or /home/<name>/ at the start of a path (not features/Users/...), or C:\
ABSOLUTE_PATH_RE = re.compile(r"(?<![\w.~-])/(?:Users|home)/[^/\s]+/|(?<![\w])[A-Za-z]:\\")
REFERENCE_RE = re.compile(r"references/[A-Za-z0-9_./-]*[A-Za-z0-9_/]")
LABELS_HEADER_RE = re.compile(r"^\|\s*en\s*\|\s*pt-BR\s*\|\s*es\s*\|", re.M)
# written by `claude plugin eval` inside evals/: run output and MCP mocks, not eval cases
EVAL_TOOL_DIRS = {"results", "mocks"}
TEXT_EXT = {".md", ".yaml", ".yml", ".json", ".sh", ".py", ".js", ".ts", ".txt", ".feature", ""}


def is_skill_dir(path):
    return os.path.isdir(path) and not path.endswith("-workspace")


def unquote(value):
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] == "'":
        return value[1:-1].replace("''", "'")
    if len(value) >= 2 and value[0] == value[-1] == '"':
        try:
            return json.loads(value)
        except ValueError:
            return value[1:-1]
    return value


def parse_frontmatter(text):
    """Top-level `key: value` pairs of a YAML frontmatter (plain, quoted or block scalars)."""
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---", 4)
    if end == -1:
        return None
    lines = text[4:end].split("\n")
    data, i = {}, 0
    while i < len(lines):
        m = re.match(r"^([A-Za-z_][\w-]*):(.*)$", lines[i])
        i += 1
        if not m:
            continue
        key, value = m.group(1), m.group(2).strip()
        if not value and i < len(lines) and re.match(r"^[ \t]+[A-Za-z_][\w-]*:( |$)", lines[i]):
            mapping = {}
            while i < len(lines) and lines[i].startswith((" ", "\t")):
                sub = re.match(r"^[ \t]+([A-Za-z_][\w-]*):(.*)$", lines[i])
                if sub:
                    mapping[sub.group(1)] = unquote(sub.group(2))
                i += 1
            data[key] = mapping
            continue
        if value[:1] in ("|", ">"):
            block = []
            while i < len(lines) and (not lines[i].strip() or lines[i].startswith((" ", "\t"))):
                block.append(lines[i].strip())
                i += 1
            joiner = "\n" if value[0] == "|" else " "
            data[key] = joiner.join(block).strip()
        else:
            plain = value[:1] not in ("'", '"')
            invalid = plain and (": " in value or " #" in value)
            # plain or quoted scalars may continue on indented lines
            while i < len(lines) and lines[i].startswith((" ", "\t")):
                part = lines[i].strip()
                invalid = invalid or (plain and (": " in part or part.endswith(":") or part.startswith("#")
                                                 or " #" in part))
                value += " " + part
                i += 1
            if invalid:
                data.setdefault("_invalid", []).append(key)
            data[key] = unquote(value)
    return data


def yaml_top_level(text):
    """Top-level keys of a simple YAML file (case.yaml)."""
    return parse_frontmatter("---\n" + text + "\n---")


def plugin_version(root):
    """The version of the plugin in .claude-plugin/marketplace.json, or None."""
    path = os.path.join(root, ".claude-plugin", "marketplace.json")
    try:
        plugins = json.load(open(path, encoding="utf-8")).get("plugins", [])
    except (OSError, ValueError):
        return None
    versions = [p.get("version") for p in plugins if isinstance(p, dict) and p.get("version")]
    return versions[0] if versions else None


def semver(text):
    m = SEMVER_RE.match(text or "")
    return tuple(int(x) for x in m.groups()) if m else None


def check_version(rel, fm, released, errors):
    """metadata.version: the release in which the skill last changed (CHANGELOG.md, top)."""
    meta = fm.get("metadata")
    version = meta.get("version") if isinstance(meta, dict) else None
    if not version:
        errors.append(f"{rel}/SKILL.md: no `metadata.version` (the release in which the skill last changed, e.g. \"1.0.0\")")
    elif not semver(version):
        errors.append(f"{rel}/SKILL.md: metadata.version `{version}` is not MAJOR.MINOR.PATCH")
    elif semver(released) and semver(version) > semver(released):
        errors.append(f"{rel}/SKILL.md: metadata.version `{version}` is newer than the plugin version `{released}` "
                      f"in .claude-plugin/marketplace.json; both are bumped together when releasing")


def check_skill(root, name, errors):
    skill_dir = os.path.join(root, "skills", name)
    rel = f"skills/{name}"
    skill_md = os.path.join(skill_dir, "SKILL.md")
    if not os.path.isfile(skill_md):
        errors.append(f"{rel}: SKILL.md is missing")
        return
    text = open(skill_md, encoding="utf-8").read()
    fm = parse_frontmatter(text)
    if fm is None:
        errors.append(f"{rel}/SKILL.md: no YAML frontmatter (--- ... ---) at the top")
        return
    for key in fm.get("_invalid", []):
        errors.append(f"{rel}/SKILL.md: `{key}` contains `: ` or ` #` without quotes, which is invalid YAML; "
                      f"wrap the value in single quotes (and double any ' inside)")
    for key in ("name", "description"):
        if not fm.get(key):
            errors.append(f"{rel}/SKILL.md: frontmatter has no `{key}`")
    fm_name = fm.get("name", "")
    if fm_name and fm_name != name:
        errors.append(f"{rel}/SKILL.md: name `{fm_name}` differs from the folder name `{name}`")
    if fm_name and not NAME_RE.match(fm_name):
        errors.append(f"{rel}/SKILL.md: name `{fm_name}` is not kebab-case (a-z, 0-9, single hyphens)")
    if len(fm_name) > MAX_NAME:
        errors.append(f"{rel}/SKILL.md: name has {len(fm_name)} characters (max {MAX_NAME})")
    check_version(rel, fm, plugin_version(root), errors)
    desc = fm.get("description", "")
    if len(desc) > MAX_DESCRIPTION:
        errors.append(f"{rel}/SKILL.md: description has {len(desc)} characters (max {MAX_DESCRIPTION})")
    n_lines = text.count("\n") + (0 if text.endswith("\n") else 1)
    if n_lines >= MAX_SKILL_LINES:
        errors.append(f"{rel}/SKILL.md: {n_lines} lines (keep it under {MAX_SKILL_LINES}; move detail to references/)")
    for ref in sorted(set(REFERENCE_RE.findall(text))):
        if not os.path.exists(os.path.join(skill_dir, ref)):
            errors.append(f"{rel}/SKILL.md cites `{ref}`, which does not exist")
    labels = os.path.join(skill_dir, "references", "labels.md")
    if not os.path.isfile(labels):
        errors.append(f"{rel}: references/labels.md is missing (CONTRIBUTING step 4)")
    elif not LABELS_HEADER_RE.search(open(labels, encoding="utf-8").read()):
        errors.append(f"{rel}/references/labels.md: no table with `| en | pt-BR | es |` columns")


def check_symlinks(root, skills, errors):
    link_dir = os.path.join(root, ".claude", "skills")
    links = sorted(os.listdir(link_dir)) if os.path.isdir(link_dir) else []
    for link in links:
        path = os.path.join(link_dir, link)
        if not os.path.islink(path):
            errors.append(f".claude/skills/{link}: is not a symlink")
            continue
        target = os.path.realpath(path)
        expected = os.path.realpath(os.path.join(root, "skills", link))
        if not os.path.isdir(target):
            errors.append(f".claude/skills/{link}: points to `{os.readlink(path)}`, which does not exist")
        elif target != expected:
            errors.append(f".claude/skills/{link}: points to `{os.readlink(path)}`, expected ../../skills/{link}")
    for name in skills:
        if name not in links:
            errors.append(f"skills/{name}: no symlink in .claude/skills/ "
                          f"(ln -s ../../skills/{name} .claude/skills/{name})")


def check_evals(root, name, errors):
    evals_dir = os.path.join(root, "skills", name, "evals")
    if not os.path.isdir(evals_dir):
        return
    for case in sorted(os.listdir(evals_dir)):
        case_dir = os.path.join(evals_dir, case)
        if not os.path.isdir(case_dir) or case in EVAL_TOOL_DIRS:
            continue
        rel = f"skills/{name}/evals/{case}"
        for required in ("prompt.md", "case.yaml"):
            if not os.path.isfile(os.path.join(case_dir, required)):
                errors.append(f"{rel}: {required} is missing")
        graders = os.path.join(case_dir, "graders")
        if not os.path.isdir(graders) or not [g for g in os.listdir(graders) if not g.startswith(".")]:
            errors.append(f"{rel}: graders/ is missing or empty (one check per file)")
        case_yaml = os.path.join(case_dir, "case.yaml")
        if os.path.isfile(case_yaml):
            data = yaml_top_level(open(case_yaml, encoding="utf-8").read()) or {}
            if data.get("name") != case:
                errors.append(f"{rel}/case.yaml: name `{data.get('name')}` differs from the folder name `{case}`")
            if not data.get("expected_outcome"):
                errors.append(f"{rel}/case.yaml: no `expected_outcome`")


def check_triggers(root, name, errors):
    """evals/triggers.json: skill-creator trigger eval, a list of {"query", "should_trigger"}."""
    path = os.path.join(root, "skills", name, "evals", "triggers.json")
    if not os.path.isfile(path):
        return
    rel = f"skills/{name}/evals/triggers.json"
    try:
        items = json.load(open(path, encoding="utf-8"))
    except ValueError as e:
        errors.append(f"{rel}: invalid JSON ({e})")
        return
    if not isinstance(items, list) or not items:
        errors.append(f"{rel}: must be a non-empty list of {{\"query\", \"should_trigger\"}}")
        return
    for i, item in enumerate(items):
        if not (isinstance(item, dict) and isinstance(item.get("query"), str) and item["query"].strip()
                and isinstance(item.get("should_trigger"), bool)):
            errors.append(f"{rel}: item {i} needs a non-empty `query` and a boolean `should_trigger`")
    queries = [i.get("query") for i in items if isinstance(i, dict)]
    if len(set(queries)) != len(queries):
        errors.append(f"{rel}: duplicated queries")
    positives = sum(1 for i in items if isinstance(i, dict) and i.get("should_trigger") is True)
    if positives == 0 or positives == len(items):
        errors.append(f"{rel}: needs both should_trigger true and false cases")


def check_absolute_paths(root, name, errors):
    """Every text file of the skill (SKILL.md, references/, scripts/, evals/), not only evals."""
    skill_dir = os.path.join(root, "skills", name)
    evals_dir = os.path.join(skill_dir, "evals")
    for dirpath, dirnames, filenames in os.walk(skill_dir):
        dirnames[:] = [d for d in dirnames if not d.startswith(".") and d != "__pycache__"
                       and not (dirpath == evals_dir and d in EVAL_TOOL_DIRS)]
        for f in filenames:
            if os.path.splitext(f)[1] not in TEXT_EXT:
                continue
            path = os.path.join(dirpath, f)
            rel = os.path.relpath(path, root)
            try:
                lines = open(path, encoding="utf-8").read().splitlines()
            except (OSError, UnicodeDecodeError):
                continue
            for n, line in enumerate(lines, 1):
                if ABSOLUTE_PATH_RE.search(line):
                    errors.append(f"{rel}:{n}: machine-specific absolute path; use a relative path")


def git(root, *args):
    """stdout of a git command, or None (no git, shallow history, path not tracked)."""
    try:
        out = subprocess.run(["git", "-C", root, *args], capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return None
    return out.stdout if out.returncode == 0 else None


def behavior_part(text):
    """What can change a skill's behavior: its description and its body (not name or metadata)."""
    fm = parse_frontmatter(text or "") or {}
    end = text.find("\n---", 4) if text and text.startswith("---\n") else -1
    return (fm.get("description", ""), text[end + 4:] if end != -1 else text or "")


def check_stale_results(root, name, warnings):
    """Warn when a commit after the last one touching evals/RESULTS.md changed references/ or
    the description or body of SKILL.md (a change of metadata.version alone doesn't count)."""
    results = f"skills/{name}/evals/RESULTS.md"
    skill_md = f"skills/{name}/SKILL.md"
    if not os.path.isfile(os.path.join(root, results)):
        return
    last = (git(root, "log", "-1", "--format=%H", "--", results) or "").strip()
    if not last:
        return
    commits = (git(root, "log", "--format=%H", f"{last}..HEAD", "--", skill_md, f"skills/{name}/references") or "").split()
    for commit in commits:
        files = (git(root, "show", "--format=", "--name-only", commit) or "").split()
        if any(f.startswith(f"skills/{name}/references/") for f in files):
            break
        before = git(root, "show", f"{commit}^:{skill_md}")
        after = git(root, "show", f"{commit}:{skill_md}")
        if before is None or after is None or behavior_part(before) != behavior_part(after):
            break
    else:
        return
    warnings.append(f"{results}: SKILL.md or references/ changed after the last results (commit {commit[:7]}); "
                    f"if the change can alter behavior, run the evals and add a section (docs/evals.md)")


def main():
    root = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), ".."))
    skills_root = os.path.join(root, "skills")
    skills = sorted(d for d in os.listdir(skills_root) if is_skill_dir(os.path.join(skills_root, d)))
    errors, warnings = [], []
    for name in skills:
        check_skill(root, name, errors)
        check_evals(root, name, errors)
        check_triggers(root, name, errors)
        check_absolute_paths(root, name, errors)
        check_stale_results(root, name, warnings)
    check_symlinks(root, skills, errors)
    for w in warnings:
        print(f"WARNING {w}")
    for e in errors:
        print(f"ERROR {e}")
    print(f"\n{len(skills)} skills checked: " + (f"{len(errors)} error(s)" if errors else "all checks passed"))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
