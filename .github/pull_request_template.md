## What

<!-- What changes and why. For a new skill: what it does, when it blocks or refuses, and what it never invents. -->

## Files

<!-- One line per file or folder touched, e.g. `skills/<skill>/` — SKILL.md, references, scripts, evals. -->

## Evals

<!-- Which eval cases you ran locally, with which model, and the pass rate (with and without the skill, if you measured it).
     Write "not run" if the change doesn't alter behavior (docs, typos). -->

## Checklist

- [ ] `SKILL.md` frontmatter has `name` (same as the folder) and `description` (≤ 1024 characters)
- [ ] Standard **Language** block is in the skill ([docs/configuration.md](https://github.com/Marina-Gajego/qa-skills/blob/main/docs/configuration.md#for-skill-authors))
- [ ] `references/labels.md` has `en`, `pt-BR` and `es` columns
- [ ] Symlink added in `.claude/skills/` (new skill)
- [ ] Catalog in `README.md` updated, saying what the skill was validated on
- [ ] [`docs/mcp-and-tools.md`](https://github.com/Marina-Gajego/qa-skills/blob/main/docs/mcp-and-tools.md) updated for every MCP server or tool it relies on
- [ ] Example of the skill in action (prompt + result) included above or linked
- [ ] `python3 scripts/validate_skills.py` and `python3 -m unittest discover -s tests -t .` pass (CI runs them too)
- [ ] Evals run locally and `evals/RESULTS.md` updated (if behavior changed)
