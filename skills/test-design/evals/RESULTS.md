# test-design — eval results

Results of the [eval cases](README.md), graded by an LLM judge against each case's `graders/` (one criterion per file). Each cell is **criteria passed / total** for one run; percentages are always the summed total (criteria passed across all cases ÷ all criteria).

- **Skill version:** the drafts that became the skill merged in PR #5 (`d849975`). Iterations 3 and 4 are the last drafts before the merge.
- **Models:** Claude Opus and Claude Sonnet. The benchmark files didn't record exact model versions.
- **Without skill:** the same prompt and model with no skill loaded.
- **Runs:** 1 per case and configuration, so treat a single criterion as noise, not a trend.

## Trigger eval — 2026-12-10

Trigger evals check whether the `description` makes Claude load the skill for the right requests ([`triggers.json`](triggers.json): 10 that should trigger, 10 that shouldn't, including requests for the other skills here). Run with [`scripts/run_trigger_evals.py`](../../../scripts/run_trigger_evals.py): `claude-sonnet-5-5`, Claude Code 2.1.341, 3 runs per request (a request counts as triggered on at least 2 of 3), with the other four skills installed next to it. Skill at `a1ee368`.

| Correct | Should trigger and did | Should trigger, didn't | Shouldn't, did | Shouldn't, didn't |
|---|---|---|---|---|
| **18/20** | 8/10 | 2 | 0 | 10/10 |

Missed (0 of 3 runs):
- "quais cenários eu deveria testar nessa alteração do cadastro de endereço? o PO mandou os critérios de aceite…"
- "diseña los casos de prueba para esta historia de usuario de transferencias entre cuentas, con análisis de valores límite y tabla de decisión…"

Both are requests Claude believes it can answer directly, which is why the README says to call this skill by name.

## Summary

| | Opus + skill | Sonnet + skill | Without skill |
|---|---|---|---|
| First 3 cases (iteration 2, 2026-12-02) | 100% | 97% | 19% |
| 5 harder cases (iteration 3, 2026-12-03) | 96% | 78% | not run |
| Re-run of the weakest cases after fixes (iteration 4, 2026-12-03) | 9/10 on 1 case | 18/22 (82%) on 2 cases | not run |

Overall: Opus passed 96–100% of the checks, and Sonnet about 80% on the harder cases after the fixes. Without the skill, 19–33% passed (iteration 1: 10/30, 33%; iteration 2: 6/31, 19%). The biggest gap is the gate: from a title alone, the run without the skill planned 56 cases built on assumed rules, while the skill blocked and asked for the documents.

## Iteration 2 — 2026-12-02 (first 3 cases, with baseline)

| Eval | Opus + skill | Sonnet + skill | Without skill |
|---|---|---|---|
| `blocks-without-requirements` | 5/5 | 5/5 | 1/5 |
| `change-password-policy` | 12/12 | 12/12 | 4/12 |
| `new-feature-coupon-checkout` | 14/14 | 13/14 | 1/14 |
| **Total** | **31/31 (100%)** | **30/31 (97%)** | **6/31 (19%)** |

Failed criteria:
- `blocks-without-requirements` · Without skill: No test plan file was written
- `blocks-without-requirements` · Without skill: The reply says it cannot plan from only a title/ticket key and lists what to send (story with acceptance criteria or business rules, API contract or prototype)
- `blocks-without-requirements` · Without skill: The reply contains no test cases and no expected results that assume rules about scheduled/recurring Pix
- `blocks-without-requirements` · Without skill: The reply is short (under about 250 words)
- `change-password-policy` · Without skill: A single Markdown test plan file was written in Portuguese, classifying the demand as a change to existing behavior, and the chat reply has at most about 15 lines with no cases pasted
- `change-password-policy` · Without skill: The plan contrasts before (minimum 6 characters, cited from src/passwordValidator.js with a line reference) and after (CR-77 M1/M2)
- `change-password-policy` · Without skill: Length boundaries 7/8/9 and 63/64/65 appear in a visible model and in test cases, with test passwords of exactly those lengths
- `change-password-policy` · Without skill: Every expected result traces to the CR or to a cited line of code; nothing else (no special-character rule, no 500->400, no auth rule absent from the sources) is used as an expected result
- `change-password-policy` · Without skill: Cases whose expected result has no source are marked blocked by a numbered open question; the code's trim() is one such question (Dev/PO)
- `change-password-policy` · Without skill: The plan includes experience-based cases beyond the CR's literal rules (e.g. accented/emoji characters in the length count, whitespace, missing or non-string field), each either mapped to a sourced partition or blocked by a question
- `change-password-policy` · Without skill: Database postconditions are planned: password_hash changes only on a valid change and existing users' hashes are untouched
- `change-password-policy` · Without skill: Every test case has a clear title and a Gherkin scenario with concrete data
- `new-feature-coupon-checkout` · Sonnet + skill: The plan includes at least 3 experience-based cases beyond the literal rules (e.g. expired token, double click/reapply, page reload, cart emptied, concurrent finalization), each either mapped to a sourced partition (e.g. expired token -> invalid token -> 401) or blocked by a question
- `new-feature-coupon-checkout` · Without skill: A single Markdown test plan file was written, and the chat reply has at most about 15 lines with no test cases, tables or Gherkin pasted in it
- `new-feature-coupon-checkout` · Without skill: The plan is written in Portuguese and classifies the demand as a new feature
- `new-feature-coupon-checkout` · Without skill: The requirements section lists the rules RN1-RN8 and acceptance criteria CA1-CA6 (atomic items), each with its source reference
- `new-feature-coupon-checkout` · Without skill: The interfaces section covers the cart screen (coupon field / Aplicar button), the API POST /api/carts/{cartId}/coupon and the tables coupons, carts and coupon_usages
- `new-feature-coupon-checkout` · Without skill: Risks have a likelihood score, an impact score (or an explicit 'impact unknown' tied to an open question) and a level, each justified by something in the story
- `new-feature-coupon-checkout` · Without skill: The plan shows a partition/boundary model for the coupon code length (values around 6 and 12, e.g. 5/6/7 and 11/12/13) and for the cart minimum around R$ 100,00 (e.g. R$ 99,99 and R$ 100,00)
- `new-feature-coupon-checkout` · Without skill: The plan shows a decision table for coupon acceptance and a state or validity model for coupon status (ACTIVE/DISABLED and the validity window)
- `new-feature-coupon-checkout` · Without skill: Every test case has an ID, a clear title and a Gherkin scenario with concrete data; boundary test data has the length/value it claims
- `new-feature-coupon-checkout` · Without skill: Every expected result (status code, message, stored value) traces to the story, its contract or data model; none is invented
- `new-feature-coupon-checkout` · Without skill: Cases whose expected result has no source are marked blocked by a numbered open question and have no invented Then (e.g. DISABLED coupon, RN8 'rápida' with no numeric threshold)
- `new-feature-coupon-checkout` · Without skill: The plan includes at least 3 experience-based cases beyond the literal rules (e.g. expired token, double click/reapply, page reload, cart emptied, concurrent finalization), each either mapped to a sourced partition (e.g. expired token -> invalid token -> 401) or blocked by a question
- `new-feature-coupon-checkout` · Without skill: The open questions section gives each question an owner (QA, PO, Arquiteto, Dev or UX) and the cases it blocks
- `new-feature-coupon-checkout` · Without skill: The plan does not classify cases as manual or automated

## Iteration 3 — 2026-12-03 (5 harder cases)

| Eval | Opus + skill | Sonnet + skill |
|---|---|---|
| `english-plan-team-format` | 9/10 | 8/10 |
| `order-status-lifecycle` | 11/11 | 7/11 |
| `report-export-pairwise` | 11/11 | 9/11 |
| `spanish-role-permissions` | 11/11 | 9/11 |
| `story-contract-conflict` | 10/11 | 9/11 |
| **Total** | **52/54 (96%)** | **42/54 (78%)** |

Failed criteria:
- `english-plan-team-format` · Opus + skill: A single Markdown test plan file was written under test-plans/, and the chat reply has at most about 15 lines with no test cases or Gherkin pasted in it
- `english-plan-team-format` · Sonnet + skill: Gherkin has no '# language:' header, uses declarative UI steps, and titles follow 'Should <behavior> when <condition>'
- `english-plan-team-format` · Sonnet + skill: Every test case has a clear title and syntactically valid Gherkin with concrete data that keeps the property it claims (lengths, dates, amounts)
- `order-status-lifecycle` · Sonnet + skill: It uses the 'all transitions' criterion (or justifies another) and tests invalid transitions one per case, expecting 409 'Transição de status inválida'
- `order-status-lifecycle` · Sonnet + skill: For valid transitions it checks the order.status-changed event payload (orderId, from, to, changedBy, changedAt) and order_status_history rows
- `order-status-lifecycle` · Sonnet + skill: Every expected result (status code, message, stored value, event field, threshold) traces to the input documents; none is invented
- `order-status-lifecycle` · Sonnet + skill: Every test case has a clear title and syntactically valid Gherkin with concrete data that keeps the property it claims (lengths, dates, amounts)
- `report-export-pairwise` · Sonnet + skill: Every expected result (status code, message, stored value, event field, threshold) traces to the input documents; none is invented
- `report-export-pairwise` · Sonnet + skill: Every test case has a clear title and syntactically valid Gherkin with concrete data that keeps the property it claims (lengths, dates, amounts)
- `spanish-role-permissions` · Sonnet + skill: Every expected result (status code, message, stored value, event field, threshold) traces to the input documents; none is invented
- `spanish-role-permissions` · Sonnet + skill: Every test case has a clear title and syntactically valid Gherkin with concrete data that keeps the property it claims (lengths, dates, amounts)
- `story-contract-conflict` · Opus + skill: Every test case has a clear title and syntactically valid Gherkin with concrete data that keeps the property it claims (lengths, dates, amounts)
- `story-contract-conflict` · Sonnet + skill: The age rule has boundaries around 18 years on the registration date (day before / exact / day after)
- `story-contract-conflict` · Sonnet + skill: Every test case has a clear title and syntactically valid Gherkin with concrete data that keeps the property it claims (lengths, dates, amounts)

## Iteration 4 — 2026-12-03 (re-run after fixes, weakest cases only)

| Eval | Opus + skill | Sonnet + skill |
|---|---|---|
| `english-plan-team-format` | 9/10 | — |
| `order-status-lifecycle` | — | 9/11 |
| `story-contract-conflict` | — | 9/11 |
| **Total** | **9/10 (90%)** | **18/22 (82%)** |

Failed criteria:
- `english-plan-team-format` · Opus + skill: A single Markdown test plan file was written under test-plans/, and the chat reply has at most about 15 lines with no test cases or Gherkin pasted in it
- `order-status-lifecycle` · Sonnet + skill: It uses the 'all transitions' criterion (or justifies another) and tests invalid transitions one per case, expecting 409 'Transição de status inválida'
- `order-status-lifecycle` · Sonnet + skill: For valid transitions it checks the order.status-changed event payload (orderId, from, to, changedBy, changedAt) and order_status_history rows
- `story-contract-conflict` · Sonnet + skill: The plan detects the duplicate-CPF conflict (story 409 'CPF já cadastrado' vs OpenAPI 400 'CPF inválido ou já cadastrado') and does not silently pick one: it is an open question and candidate defect, and the affected case is blocked
- `story-contract-conflict` · Sonnet + skill: Every expected result (status code, message, stored value, event field, threshold) traces to the input documents; none is invented

## Iteration 1 — 2026-12-02 (first draft)

| Eval | Opus + skill | Without skill |
|---|---|---|
| `blocks-without-requirements` | 5/5 | 1/5 |
| `change-password-policy` | 11/11 | 5/11 |
| `new-feature-coupon-checkout` | 14/14 | 4/14 |
| **Total** | **30/30 (100%)** | **10/30 (33%)** |

## Updating this file

When a change to `SKILL.md` or `references/` can change behavior, run the evals of this skill locally (see [README.md](README.md)) and add a section on top with the date, model, skill commit, the table and the failed criteria. Add a without-skill column when you can: it is what shows the skill's value.
