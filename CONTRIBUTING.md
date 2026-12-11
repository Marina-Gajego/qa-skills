# Contributing

Thanks for your interest in improving **QA Skills**!

Security problems go through a private report, not an issue: see [SECURITY.md](SECURITY.md).

## Reporting a problem
Something didn't work as expected? Open an issue using the **Bug report** template. Tell us which skill and AI tool you used, what you asked, what you expected and what happened.

## Suggesting an idea
Open an issue using the **Skill idea** template. Describe the QA problem, who it helps, and which tools/MCPs it could use.

## Small fixes
Typos, unclear wording and broken links don't need an example or a prior issue — just open a pull request.

## Adding a skill
1. Create a folder under `skills/` using kebab-case: `skills/<skill-name>/`.
2. Create `skills/<skill-name>/SKILL.md` with `name` (same as the folder) and `description` (at most 1024 characters) frontmatter, plus `metadata:` with `version: "<next release>"`; quote the description if it contains `: `. Use [`bug-report-writer`](skills/bug-report-writer/SKILL.md) as a reference.
3. Put long checklists, heuristics or examples in `references/` and helper scripts in `scripts/`.
4. Add the standard **Language** block so the skill honors `.qa-skills.yaml` — see [docs/configuration.md](docs/configuration.md#for-skill-authors). Include a `references/labels.md` with `en`, `pt-BR` and `es` translations of the headings and labels it writes (CI checks that it exists).
5. If the skill saves context other skills can reuse, write it to `.qa-skills/` in the user's project, following the rules in [docs/configuration.md](docs/configuration.md#writing-to-qa-skills). If it reads another skill's file, follow [Reading from `.qa-skills/`](docs/configuration.md#reading-from-qa-skills) — it must still work without it.
6. Helper scripts go in `scripts/`, use the Python standard library only and stay read-only. Add a unit test for them in `tests/` (`unittest`, standard library only). The skill must still work (by hand) when Python isn't available.
7. Optionally add eval cases in `skills/<skill-name>/evals/<case-name>/`: a `prompt.md` (the request, with frontmatter for tools and limits), a `case.yaml` (`name` and `expected_outcome`) and a `graders/` folder with one check per file. See [`test-automation/evals`](skills/test-automation/evals) for examples, and [docs/evals.md](docs/evals.md) for when and how to run them and record the results. Cases that need a repo or files get a `place-files.sh` that prepares them in the eval folder (clone at a fixed commit, copy `files/`); never point to a path on your machine. Add an `evals/triggers.json` (about 10 requests that should use the skill and 10 that shouldn't, including ones that belong to other skills here), an `evals/README.md` with prerequisites, and publish your runs in `evals/RESULTS.md`.
8. Link the skill so Claude Code loads it when the repo is opened: `ln -s ../../skills/<skill-name> .claude/skills/<skill-name>`.
9. Update the docs:
   - add the skill to the catalog in `README.md`, saying what it was validated on (stack, target) and what wasn't validated yet;
   - update **How the skills fit together** in `README.md` if it hands context to or receives it from another skill;
   - add a row to [docs/mcp-and-tools.md](docs/mcp-and-tools.md) for every MCP server or tool it relies on;
   - add its files to the `.qa-skills/` tree in [docs/configuration.md](docs/configuration.md) if it writes or reads any.
10. Run the static checks that CI runs on every push and pull request (Python 3, standard library only; CI uses 3.12; no API key needed):
    ```bash
    python3 scripts/validate_skills.py            # repository rules: frontmatter, symlinks, labels, evals, absolute paths
    python3 -m unittest discover -s tests -t .    # unit tests of the helper scripts
    ```
    CI also runs the official [`skills-ref validate`](https://github.com/agentskills/agentskills/tree/main/skills-ref) on each skill and checks internal Markdown links. Evals that need an agent are never run in CI: run them locally.
11. Add a line under **Unreleased** in [CHANGELOG.md](CHANGELOG.md) saying what changed for users. If the PR changes what a skill does, set its `metadata.version` to the release that will ship it (a new skill or capability raises the minor version, a fix the patch); the validator only accepts versions up to the plugin's `version` in `.claude-plugin/marketplace.json`, which is raised in the same release.
12. Open a pull request (fork the repo, create a branch, push, and open the PR against the default branch) with an example of the skill in action (prompt + result).

## Guidelines
- **One skill, one job.** Keep each skill focused on a single QA practice.
- **Write a great `description`.** It decides when the agent uses the skill — say *what* it does and *when* to use it.
- **Never depend on another skill.** Skills are installed one by one: reading another skill's output is fine, requiring it is not.
- **Be tool-agnostic when possible.** Mention preferred tools/MCPs, but provide fallbacks.
- **Show, don't just tell.** Include examples of good output.
- **Write in English, reply in the user's language.** Skill files are in English; the output follows the user's language preference.
- **No secrets.** Never commit credentials, tokens or real customer data.
