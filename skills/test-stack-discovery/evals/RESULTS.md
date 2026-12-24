# test-stack-discovery — eval results

Results of this skill's evals. The README's note on tokens (Opus vs Sonnet) comes from earlier manual runs whose numbers weren't saved.

## Behavior evals — 2026-12-24 (first judged run)

The two [behavior cases](README.md), with and without the skill.

- **Skill:** the commit that adds this section.
- **Sessions:** `claude-sonnet-5-5`, Claude Code 2.1.345. Each run is one `claude -p` session on the case's prompt, in a folder the case's `place-files.sh` set up. "With" sessions have the skill linked into that folder's `.claude/skills/`. "Without" sessions get no skill and no `Skill` tool. Both load the user-level config.
- **Grading:** [`scripts/grade_transcript.py`](../../../scripts/grade_transcript.py) with `claude-sonnet-5-5` as judge. It sees the condensed transcript, the final reply, and every `.qa-skills/` file the session wrote. 3 votes per run, and a criterion passes on a majority.
- **Why not `claude plugin eval`:** a first attempt used it, but its trace judge elides the middle of long sessions and never sees the files written. A discovery's output is mostly files, so most criteria couldn't be judged.
- **Runs:** 3 per case and arm. The "with" runs are the last of several rounds, each after the fixes below. The "without" runs are from the first round, graded before the word-count and grader 11 changes, which don't affect their failures.

| Case | With skill | Without skill |
|---|---|---|
| `lunarpass-separate-test-repo` | 11/11 · 10/11 · 11/11 | 3/11 · 2/11 · 4/11 |
| `serverest-bdd-existing-file` | 10/10 · 10/10 · 9/10 | 1/10 · 1/10 · 5/10 |
| **Total** | **61/63 (97%)** | **16/63 (25%)** |

Without the skill, no run:
- kept the existing `.qa-skills/test-stack.md`;
- showed what changed from it;
- paired the test repo with the LunarPass product folder;
- wrote recipes;
- asked the user's open questions in one block.

Fixes from the earlier rounds:
- **The existing `test-stack.md` was overwritten in 2 of 3 runs.** The check for existing files ran in the working directory, not in the test repo. The skill now looks in the test repo, `inventory.py` lists the existing files in its output, and new versions go beside them as `.new.md`.
- **The replace question came without the differences.** The reply now must show what changed from the existing files before it asks to replace them.
- **Text after the questions.** Sessions added uncertainties, offers or a closing paragraph after the questions. Two rules in the skill caused it: it asked for questions "grouped by topic", which became subheadings, and for a closing line carrying two messages, which became a paragraph. Now the questions are one continuous numbered list, the reply order is fixed, the uncertainties get one line in the summary, and only one closing sentence follows the questions.
- **Starting the app.** In layout B the product README's `yarn setup` was sometimes missed, so its one-time setup, start command and port are now recorded. In layout C the environment question was skipped when the test repo's README described a start command, so it's now asked anyway.
- **Recipe skeletons called helpers without importing them.** A skeleton for a new file now starts with its imports.

Grader 11 now allows one closing sentence after the questions, which may add that the files can be committed. The skill requires that sentence, so the old wording ("questions last") failed every run that followed the skill.

Failed criteria in the reported "with" runs, both judge errors:
- `lunarpass-separate-test-repo` · run 2 · 11: the reply ends with the closing sentence from the skill, and one vote counted it as two sentences.
- `serverest-bdd-existing-file` · run 3 · 07: the judge's reason describes the recipes as complete, but the vote failed it.


## Trigger eval — 2026-12-14 (skill 1.1.0)

Same setup as the 2026-12-10 trigger eval below, with the 1.1.0 description, which adds Portuguese requests to analyze a test repository ("analisa meu repositório de testes") and to check whether it follows POM/OOP. Claude Code 2.1.341. Skill: the commit that adds this section.

| Correct | Should trigger and did | Should trigger, didn't | Shouldn't, did | Shouldn't, didn't |
|---|---|---|---|---|
| **20/20** | 10/10 | 0 | 0 | 10/10 |

Both requests that failed before now trigger the skill.

## Trigger eval — 2026-12-10

Trigger evals check whether the `description` makes Claude load the skill for the right requests ([`triggers.json`](triggers.json): 10 that should trigger, 10 that shouldn't, including requests for the other skills here). Run with [`scripts/run_trigger_evals.py`](../../../scripts/run_trigger_evals.py): `claude-sonnet-5-5`, Claude Code 2.1.341, 3 runs per request (a request counts as triggered on at least 2 of 3), with the other four skills installed next to it. Skill at `a840550`.

| Correct | Should trigger and did | Should trigger, didn't | Shouldn't, did | Shouldn't, didn't |
|---|---|---|---|---|
| **18/20** | 8/10 | 2 | 0 | 10/10 |

Missed (0 of 3 runs):
- "analisa meu repositório de testes em ~/projetos/loja-tests e me explica a arquitetura, como organizam page objects, steps e fixtures"
- "quero saber se a nossa automação segue mesmo POM e OOP ou se tá tudo misturado, com exemplos de arquivo e linha"

## Updating this file

When a change to `SKILL.md` or `references/` can change behavior, run the evals of this skill locally (see [README.md](README.md)) and add a section on top with the date, model, skill commit, the table and the failed criteria. When the `description` changes, run `python3 scripts/run_trigger_evals.py test-stack-discovery`.
