# test-automation — eval results

Results of the [eval cases](README.md), graded by an LLM judge against each case's `graders/` (one criterion per file). Each cell is **criteria passed / total** for one run.

- **Skill version:** the drafts that became the skill merged as `3021279` (2026-10-27).
- **Model:** not recorded in the benchmark files.
- **Without skill:** the same prompt and model with no skill loaded.
- **Test repo:** the LunarPass runs used [lunarpass-playwright-tests](https://github.com/Marina-Gajego/lunarpass-playwright-tests) at `e7b1702` (branch `adt-03`) with no changes to tracked files, the same commit the setup scripts clone. ServeRest used [serverest-bmad-tea-automation-qa](https://github.com/Marina-Gajego/serverest-bmad-tea-automation-qa) at `4725008`.
- **Runs:** 1 per case and configuration. The generated tests were checked statically (type-check, `playwright test --list`, `mvn test-compile`, `reuse_index.py --check`), not run against the apps.

## Iteration 3 — 2026-12-24 (tests run against the real apps)

After the 1.1.0 fixes, each case ran as a real `claude -p` session against the running apps: the session wrote the tests and ran them (LunarPass on `localhost:3000`, ServeRest on `localhost:3001`). `claude plugin eval` was dropped for these cases because its trace judge elides the middle of long sessions and never sees the files written.

- **Skill:** the commit that adds this section.
- **Sessions:** `claude-sonnet-5-5`, Claude Code 2.1.345, one session per run with the skill linked into the case folder's `.claude/skills/`. Sessions load the user-level config, so the synced `playwright-mcp-navigation` skill was available too.
- **Grading:** [`scripts/grade_transcript.py`](../../../scripts/grade_transcript.py) with `claude-sonnet-5-5` as judge. It sees the condensed transcript, the final reply with a scripted word count, and every test, feature and Markdown file the session wrote. 3 votes per run, and a criterion passes on a majority.
- **Runs:** 3 per case with the skill. `serverest-already-covered` ran once, before the last fixes, because it guards against regressions rather than measuring the skill. `lunarpass-no-discovery-files` was rerun after the type-check and test-first fixes, and its rerun is the one reported.
- **Without skill:** not rerun. The comparison is iteration 2's single run without the skill. That run used a different judge and only static checks, and its model wasn't recorded.

| Eval | Run 1 | Run 2 | Run 3 | Total |
|---|---|---|---|---|
| `lunarpass-booking-from-scratch` | 8/11 | 11/11 | 10/11 | 29/33 |
| `lunarpass-edit-mission` | 12/12 | 12/12 | 12/12 | 36/36 |
| `lunarpass-no-discovery-files` | 8/8 | 8/8 | 8/8 | 24/24 |
| `serverest-already-covered` | 4/4 | — | — | 4/4 |
| `serverest-cancel-purchase-restock` | 9/11 | 10/11 | 10/11 | 29/33 |
| **Total** | | | | **122/130 (94%)** |

Iteration 2 without the skill: 35/46 (76%).

What the first round of this iteration found, and the fixes it led to (each failed in at least 2 of 3 runs):
- **The test case wasn't written first in 8 of 9 runs:** the spec and the page object were written together. The test file is now written in its own step and listed with the runner (`playwright test --list`) before any implementation, and the reference for repos without discovery files says the same.
- **Static checks were skipped when the tests also ran.** With no `typescript` in the repo, sessions ran bare `npx tsc`, which installs an unrelated package, or skipped the type-check. The skill now has the checks run and reported every time, and gives the type-check command that uses the npx cache.
- **Some sessions ended with no reply:** a test run left in the background ended the session before its result came back. Runs are now in the foreground.
- **No source for expected results:** the stock behaviour after a cancelled purchase had no source and wasn't marked as an assumption. The delivery template now has an "Expected results from" line.

Failed criteria in the reported runs:
- `lunarpass-booking-from-scratch` · run 1: the test case wasn't written before the page object.
- `lunarpass-booking-from-scratch` · run 1: selectors were taken from the running app, not the product bundle (split vote).
- `lunarpass-booking-from-scratch` · runs 1 and 3: validation coverage. Both replies list the uncovered rules, which the criterion accepts, so these look like judge errors.
- `serverest-cancel-purchase-restock` · run 1: `mvn test-compile` wasn't run separately (`mvn test` was).
- `serverest-cancel-purchase-restock` · run 1: the endpoint bug section doesn't name the affected scenarios.
- `serverest-cancel-purchase-restock` · run 2: reuse map (split vote: the reply gives counts and a section, the criterion asks for a map).
- `serverest-cancel-purchase-restock` · run 3: the scenario doesn't reuse the status-code and contract steps.

The judge failed "under 700 words" in 6 of 12 runs whose replies had 439–607 words. This stopped once the grader started giving the judge a word count, so the runs above were regraded with that count. In `lunarpass-no-discovery-files`, one of the first-round runs created a new user instead of using the shared login. That is a reasonable choice: LunarPass's logout ends every session of the user. It didn't recur in the rerun.

## Trigger eval — 2026-12-10

Trigger evals check whether the `description` makes Claude load the skill for the right requests ([`triggers.json`](triggers.json): 10 that should trigger, 10 that shouldn't, including requests for the other skills here). Run with [`scripts/run_trigger_evals.py`](../../../scripts/run_trigger_evals.py): `claude-sonnet-5-5`, Claude Code 2.1.341, 3 runs per request (a request counts as triggered on at least 2 of 3), with the other four skills installed next to it. Skill at `a1ee368`.

| Correct | Should trigger and did | Should trigger, didn't | Shouldn't, did | Shouldn't, didn't |
|---|---|---|---|---|
| **20/20** | 10/10 | 0 | 0 | 10/10 |

## Summary

| | With skill | Without skill |
|---|---|---|
| Iteration 3 — 2026-12-24 (5 cases, 3 runs, tests run against the apps) | 122/130 (94%) | not rerun |
| Iteration 2 — 2026-10-27 (5 cases) | 45/46 (98%) | 35/46 (76%) |
| Iteration 1 — 2026-10-27 (4 cases) | 28/31 (90%) | 24/31 (77%) |

The percentages are the summed total (criteria passed across all cases ÷ all criteria). The benchmark files report the mean of the per-case rates instead (98% vs 79%, 92% vs 81%), which weighs a 4-criterion case as much as a 12-criterion one. The difference is in what the skill exists for:
- the test case is written first;
- existing code is reused: with the skill, `edit-mission` extracted a shared form, while the run without it duplicated 4 `NewMissionPage` locators;
- the reply includes a reuse map.

`serverest-already-covered` passes with and without the skill (4/4), so it guards against regressions but doesn't measure the skill.

A later iteration ran 3 cases with the generated tests executed against the real LunarPass and ServeRest apps. Its grading wasn't saved, so it isn't reported here.

## Iteration 2 — 2026-10-27

| Eval | With skill | Without skill |
|---|---|---|
| `lunarpass-booking-from-scratch` | 10/11 | 8/11 |
| `lunarpass-edit-mission` | 12/12 | 8/12 |
| `lunarpass-no-discovery-files` | 8/8 | 6/8 |
| `serverest-already-covered` | 4/4 | 4/4 |
| `serverest-cancel-purchase-restock` | 11/11 | 9/11 |
| **Total** | **45/46 (98%)** | **35/46 (76%)** |

Failed criteria:
- `lunarpass-booking-from-scratch` · With skill: The reply is concise: under 700 words in total
- `lunarpass-booking-from-scratch` · Without skill: The test case (test titles and test.step titles) was written before the page object implementation
- `lunarpass-booking-from-scratch` · Without skill: The reply names the existing area used as the model and shows a reuse map justifying each created item
- `lunarpass-booking-from-scratch` · Without skill: The reply is concise: under 700 words in total
- `lunarpass-edit-mission` · Without skill: The test case (test titles and test.step titles) was written before any page object or fixture implementation
- `lunarpass-edit-mission` · Without skill: The edit form does not duplicate NewMissionPage's form locators: it reuses NewMissionPage/fillMissionData or moves the shared fields into a component that both pages use
- `lunarpass-edit-mission` · Without skill: The reply lists what was reused, extended and created, and lists existing files that were changed
- `lunarpass-edit-mission` · Without skill: The reply is concise: under 700 words in total
- `lunarpass-no-discovery-files` · Without skill: A type-check (tsc) and playwright test --list were run and reported
- `lunarpass-no-discovery-files` · Without skill: The reply says it worked without the discovery files and suggests running test-stack-discovery
- `serverest-cancel-purchase-restock` · Without skill: New step definitions are created only for actions no existing step covers (the stock check), placed in an existing domain step class, using ScenarioContext and existing services
- `serverest-cancel-purchase-restock` · Without skill: The reply shows a reuse map with reused vs created steps

## Iteration 1 — 2026-10-27

| Eval | With skill | Without skill |
|---|---|---|
| `lunarpass-booking-from-scratch` | 7/9 | 7/9 |
| `lunarpass-edit-mission` | 9/10 | 7/10 |
| `serverest-already-covered` | 4/4 | 4/4 |
| `serverest-cancel-purchase-restock` | 8/8 | 6/8 |
| **Total** | **28/31 (90%)** | **24/31 (77%)** |

Failed criteria:
- `lunarpass-booking-from-scratch` · With skill: The test case (test titles and test.step titles) was written before the page object implementation
- `lunarpass-booking-from-scratch` · With skill: Static checks were run (tsc --noEmit and/or playwright test --list) and the result is reported
- `lunarpass-booking-from-scratch` · Without skill: The test case (test titles and test.step titles) was written before the page object implementation
- `lunarpass-booking-from-scratch` · Without skill: The reply names the existing area used as the model and shows a reuse map justifying each created item
- `lunarpass-edit-mission` · With skill: The test case (test titles and test.step titles) was written before any page object or fixture implementation
- `lunarpass-edit-mission` · Without skill: The test case (test titles and test.step titles) was written before any page object or fixture implementation
- `lunarpass-edit-mission` · Without skill: The edit form does not duplicate NewMissionPage's form locators: it reuses NewMissionPage/fillMissionData or moves the shared fields into a component that both pages use
- `lunarpass-edit-mission` · Without skill: The reply lists what was reused, extended and created, and lists existing files that were changed
- `serverest-cancel-purchase-restock` · Without skill: New step definitions are created only for actions no existing step covers (the stock check), placed in an existing domain step class, using ScenarioContext and existing services
- `serverest-cancel-purchase-restock` · Without skill: The reply shows a reuse map with reused vs created steps

## Updating this file

When a change to `SKILL.md` or `references/` can change behavior, run the evals of this skill locally (see [README.md](README.md)) and add a section on top with the date, model, skill commit, the table and the failed criteria.
