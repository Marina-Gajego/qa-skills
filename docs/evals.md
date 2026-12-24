# Running evals

Evals check how a skill behaves ("did it reuse the step?", "did it block without a requirement?"), so they need an agent and an LLM. **They never run in CI.** The pipeline only runs static checks (see [CONTRIBUTING](../CONTRIBUTING.md)). You run the evals on your machine and commit the results, so anyone reading the README can check the numbers.

| What | Where it runs | Needs an agent? | Time |
|---|---|---|---|
| Static checks + script tests | GitHub Actions, every pull request and push to `main` | no | under a minute |
| Trigger evals (`evals/triggers.json`) | your machine, when a `description` changes | yes | a few minutes per skill |
| Behavior evals (`evals/<case>/`) | your machine, when a skill changes and before a release | yes | under a minute to ~30 min per case |

Evals that need an agent use the tokens of your own Claude account or API key.

## When to run

- **A change to `SKILL.md` or `references/` that can change behavior** (a new rule, a reworded step, a template change): run the behavior evals of that skill. Typos and wording that doesn't change instructions don't need a run.
- **A change to the `description`:** run that skill's trigger evals. The description decides when agents load the skill.
- **Before tagging a release:** run the behavior evals of every skill that changed since the last tag.

## What to run

Only the skill you changed. Each skill's `evals/README.md` lists its cases, their prerequisites and the command.

```bash
# behavior evals of one skill (add --case <name> to run one case)
claude plugin eval skills/<skill> --no-publish --scaffold --allow-tools Bash Write Edit --runs 1
```

- `--no-publish` keeps the HTML report on your machine. Without it, `claude plugin eval` publishes the report to claude.ai when your account supports it, and the report includes the files the run worked on. Some eval inputs can't be redistributed (the LunarPass app is a course package).
- `--scaffold` runs each case's `place-files.sh`. Those scripts copy fixtures or clone public repos at a fixed commit, so read them before the first run.
- Results go to `skills/<skill>/evals/results/`, which git ignores.
- **Local paths (LunarPass cases).** `claude plugin eval` doesn't pass environment variables to `place-files.sh`, so `export LUNARPASS_APP_DIR=…` has no effect there. Put the paths in a `.evals.env` file at the repo root (git ignores it), one `NAME=value` per line: `LUNARPASS_APP_DIR=/path/to/LunarPass` and, for cases that log in, `LUNARPASS_TESTS_ENV=/path/to/LunarPassTests/.env`. A variable set in the environment still wins, for scripts you run yourself.
- **Long sessions and file outputs.** `claude plugin eval`'s trace judge elides the middle of long sessions and doesn't see the files a session wrote. For the `test-stack-discovery` and `test-automation` cases, the 2026-12-24 results ran each case as a `claude -p` session in a folder its `place-files.sh` set up, and graded it with `scripts/grade_transcript.py`, which shows the judge the transcript, the final reply and the files written. Their `RESULTS.md` describe the setup.
- When the target resolves as a plugin, `claude plugin eval` also runs a baseline without it (`--ablation with-without`). The with/without difference is the most convincing number to publish.

**Trigger evals** use the [skill-creator](https://github.com/anthropics/skills/tree/main/skills/skill-creator) format: a list of `{"query", "should_trigger"}`. Run them with:

```bash
python3 scripts/run_trigger_evals.py <skill> --runs 3 --workers 4 --model claude-sonnet-5-5
```

It uses skill-creator's detection with two fixes: each run gets its own project folder (with a shared folder, parallel runs see each other's temporary skill and are undercounted), and a run that gets no answer (usage limit, API error) is retried instead of counted as "not triggered". Progress is saved, so after a usage limit you run the same command again. Run it from your shell, not from a session opened in this repository: the repo's `.claude/skills/` would shadow the description under test.

**Cases `claude plugin eval` can't run.** Its sandbox refuses shell connections to `localhost`, and in our runs it didn't load MCP servers from `.mcp.json`. Sessions on a local app run as a normal `claude -p` session and are graded with `scripts/grade_transcript.py` against the same `graders/`; [exploratory-testing/evals](../skills/exploratory-testing/evals/README.md) shows the commands.

## Recording the result

Add a section at the top of `skills/<skill>/evals/RESULTS.md` with:
- date, exact model (e.g. `claude-opus-5-5`) and the skill's commit;
- a table of criteria passed per case, with a without-skill column when you have one;
- the failed criteria, word for word;
- for trigger evals: true positives, false positives and false negatives.

`scripts/validate_skills.py` (and CI) warns when a commit changed a skill's description, body or `references/` after its last `RESULTS.md`; a change of `metadata.version` alone doesn't count. Commit `RESULTS.md` together with the skill change, and tick "Evals run locally and `evals/RESULTS.md` updated" in the pull request template. If the README quotes a number, update it to match.
