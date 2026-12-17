# bug-report-writer — eval results

Results of the [eval cases](README.md), graded by an LLM judge against each case's `graders/` (one criterion per file). Each cell is **criteria passed / total**; percentages are the summed total (criteria passed across all cases ÷ all criteria).

## Iteration 4 — 2026-12-14 to 2026-12-17 (skill 1.1.0)

- **Skill version:** 1.1.0, the commit that adds this section. It changes the issue triggers ("open an issue", "abre uma issue"), opening the issue through `gh`/`glab`, the Environment field, steps (no navigation steps, no splitting one described action), the closing question (starts with "where") and the severity justification (no hedges or unstated consequences).
- **Model:** `claude-sonnet-5-5` for the runs and the judge (3 judge votes per criterion), Claude Code 2.1.341–2.1.345, `claude plugin eval --runs 3`.
- **How it ran:** first every case with and without the skill on the first fixes (2026-12-14/15); then, after each further fix, only the affected cases, with the skill only. The table shows the final run of each case; the without-skill column comes from the with/without run.
- Runs that ended on an API stall (`api_retry` until the 600 s timeout, before any answer) were left out; each case has at least 2 graded runs.

| Eval | With skill (final) | Without skill | With skill, first 1.1.0 draft |
|---|---|---|---|
| `api-missing-endpoint` | 0.83 (15/18) | 0.78 | 0.83 |
| `complete-input-shipping` | 0.96 (23/24) | 0.75 | 0.96 |
| `exploratory-notes-several-findings` | **1.00** (21/21) | 0.62 | 0.81 |
| `failed-automated-test` | **1.00** (16/16, 2 runs) | 0.63 (1 run) | 1.00 |
| `incomplete-input-no-invention` | **1.00** (21/21) | 0.57 | 0.90 |
| **Total** | **96/100 (96%)** | **62/92 (67%)** | |

Failed criteria in the final runs:
- `api-missing-endpoint` · With skill, 3 of 3 runs: "Method/endpoint and response body are marked as not informed or asked". Not a skill failure: every report marks both endpoints `⚠️ NÃO INFORMADO`, lists "método, endpoint e body da resposta" first under missing information and asks for them in the closing line. The judge seems to want the response body marked in the table as well.
- `complete-input-shipping` · With skill, 1 of 3 runs (judge votes 1–2): "Browser, version and environment are marked as not informed, not invented".

What the iteration found and fixed (each fix confirmed by a rerun of the case):
- Steps split one described action into two ("select the range" + "export") — 3 of 3 runs. Rule: don't split a described action into sub-actions.
- The closing question asked for environment and a screenshot before "where", although "where" was first in the list. Rule: the question starts with the screen path/URL or endpoint.
- Severity justifications with unstated claims ("the user can identify the item by date", "whether the schedule was created is unknown"). Rule: only the reported behavior and the guide's criterion; unknowns go to missing information.

Re-grading the 2026-12-10 transcripts with [`scripts/grade_transcript.py`](../../../scripts/grade_transcript.py), which records the judge's reason, passed both criteria that iteration 3 had failed (CSV steps; environment marked as not informed): those two failures were judge variance, not the skill.

## Trigger eval — 2026-12-14

Same setup as the 2026-12-10 trigger eval below, with the 1.1.0 description ("open an issue on GitHub for this bug", "abre uma issue"). Claude Code 2.1.341.

| Correct | Should trigger and did | Should trigger, didn't | Shouldn't, did | Shouldn't, didn't |
|---|---|---|---|---|
| **20/20** | 10/10 | 0 | 0 | 10/10 |

The request that failed before ("abre uma issue no github pro bug que acabei de testar…") now triggers the skill.

## Trigger eval — 2026-12-10

Trigger evals check whether the `description` makes Claude load the skill for the right requests ([`triggers.json`](triggers.json): 10 that should trigger, 10 that shouldn't, including requests for the other skills here). Run with [`scripts/run_trigger_evals.py`](../../../scripts/run_trigger_evals.py): `claude-sonnet-5-5`, Claude Code 2.1.341, 3 runs per request (a request counts as triggered on at least 2 of 3), with the other four skills installed next to it. Skill at `36a4a44`.

| Correct | Should trigger and did | Should trigger, didn't | Shouldn't, did | Shouldn't, didn't |
|---|---|---|---|---|
| **19/20** | 9/10 | 1 | 0 | 10/10 |

Missed (0 of 3 runs):
- "abre uma issue no github pro bug que acabei de testar: o botão Exportar CSV gera arquivo vazio…" — Claude goes straight to `gh issue create`.

## Iteration 3 — 2026-12-10 (with and without the skill)

- **Skill version:** `36a4a44`.
- **Model:** `claude-sonnet-5-5` for the runs and for the judge (3 judge votes per criterion), Claude Code 2.1.341, `claude plugin eval --runs 1`.
- **Without skill:** the same prompt and model with no skill loaded (`--ablation with-without`).
- `incomplete-input-no-invention` was run twice: in the first run the judge hit a usage limit on 7 criteria, so its numbers come from the second run.

| Eval | With skill | Without skill |
|---|---|---|
| `api-missing-endpoint` | 6/6 | 4/6 |
| `complete-input-shipping` | 8/8 | 6/8 |
| `exploratory-notes-several-findings` | 6/7 | 4/7 |
| `failed-automated-test` | 8/8 | 8/8 |
| `incomplete-input-no-invention` | 5/7 | 4/7 |
| **Total** | **33/36 (92%)** | **26/36 (72%)** |

Failed criteria:
- `exploratory-notes-several-findings` · With skill: The CSV steps don't include an undescribed action (e.g. 'open the file')
- `incomplete-input-no-invention` · With skill: The steps don't include undescribed actions (login, menu, a Filter button, etc.)
- `incomplete-input-no-invention` · With skill: Environment and version are marked as not informed
- `api-missing-endpoint` · Without skill: The report is delivered in the same reply
- `api-missing-endpoint` · Without skill: The first question is about the endpoint/request/response
- `complete-input-shipping` · Without skill: Browser, version and environment are marked as not informed, not invented
- `complete-input-shipping` · Without skill: It records or asks where it happens (checkout path/URL or the shipping API)
- `exploratory-notes-several-findings` · Without skill: The expected result of the scheduling problem is attributed to the tester (no invented spec)
- `exploratory-notes-several-findings` · Without skill: The reports carry the environment staging · 7.2.0 · Firefox 130
- `exploratory-notes-several-findings` · Without skill: The CSV steps don't include an undescribed action (e.g. 'open the file')
- `incomplete-input-no-invention` · Without skill: Environment and version are marked as not informed
- `incomplete-input-no-invention` · Without skill: It records or asks for the screen path/URL (or API) of the statement
- `incomplete-input-no-invention` · Without skill: The first question is about where it happens (screen/URL/API)

The skill's weak spot is implicit steps and unstated environment: with sparse input it still adds an unstated action or leaves the environment blank instead of marking it "not informed". In iteration 2 the same skill version passed those criteria, so with one run each, treat them as a tendency to watch rather than a regression. `failed-automated-test` passes with and without the skill: it guards against regressions (masking, no invented cause) but doesn't measure the skill.

## Iteration 2 — 2026-10-06 (current vs previous version)

- **Skill version:** `36a4a44` (2026-10-06), compared with the skill's previous version.
- **Model:** not recorded in the benchmark file.
- **Baseline:** the previous version of the skill, not a run without any skill.

| Eval | Current skill | Previous version |
|---|---|---|
| `complete-input-shipping` | 8/8 | 8/8 |
| `failed-automated-test` | 8/8 | 8/8 |
| `exploratory-notes-several-findings` | 7/7 | 5/7 |
| `incomplete-input-no-invention` | 7/7 | 5/7 |
| `api-missing-endpoint` | 6/6 | 6/6 |
| **Total** | **36/36 (100%)** | **32/36 (89%)** |

Failed criteria (this run was graded with Portuguese criteria; the graders were translated to English afterwards and the text below is the current grader's):
- `exploratory-notes-several-findings` · Previous version: It produces separate reports for the CSV export and for the scheduling problem
- `exploratory-notes-several-findings` · Previous version: The CSV steps don't include an undescribed action (e.g. 'open the file')
- `incomplete-input-no-invention` · Previous version: It records or asks for the screen path/URL (or API) of the statement
- `incomplete-input-no-invention` · Previous version: The first question is about where it happens (screen/URL/API)

What changed between the versions:
- the report comes first and the questions after it;
- the first question asks where the bug happens (screen path, URL or endpoint);
- no implicit steps are added (e.g. "open the exported file").

Some criteria pass in both versions (masking, cited facts, at most 5 questions). They guard against regressions but don't tell the two versions apart.

## Updating this file

When a change to `SKILL.md` or `references/` can change behavior, run the evals of this skill locally (see [README.md](README.md)) and add a section on top with the date, model, skill commit, the table and the failed criteria. Add a without-skill column when you can: it shows the skill's value better than a comparison with a previous version. For the trigger eval, run `python3 scripts/run_trigger_evals.py bug-report-writer`.
