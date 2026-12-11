# bug-report-writer — eval results

Results of the [eval cases](README.md), graded by an LLM judge against each case's `graders/` (one criterion per file). Each cell is **criteria passed / total**; percentages are the summed total (criteria passed across all cases ÷ all criteria).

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
