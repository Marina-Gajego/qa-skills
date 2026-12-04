# bug-report-writer — eval results

Results of the [eval cases](README.md), graded by an LLM judge against each case's `graders/` (one criterion per file). Each cell is **criteria passed / total**; percentages are the summed total (criteria passed across all cases ÷ all criteria).

- **Skill version:** `36a4a44` (2026-10-06), compared with the skill's previous version.
- **Model:** not recorded in the benchmark file.
- **Baseline:** the previous version of the skill, not a run without any skill. A no-skill baseline hasn't been measured yet.

## Iteration 2 — 2026-10-06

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

When a change to `SKILL.md` or `references/` can change behavior, run the evals of this skill locally (see [README.md](README.md)) and add a section on top with the date, model, skill commit, the table and the failed criteria. A without-skill column would show the skill's value better than the comparison with the previous version.
