# Plan template

The plan is one Markdown file. Section titles and fixed labels come from labels.md in the plan's language; the IDs (`REQ-`, `R-`, `CT-`, `Q-`, `P1`, `B1`…) stay the same in every language. Keep the order. Omit a section only when it would be empty, and say so in one line under **1. Demand and sources** ("no UI in this demand — section 3 lists API and database only").

Scale: the plan is as long as the models require, not longer. Each fact lives in one place: requirements in §2, conditions in the model tables, a case's requirement and risk in its tags, its priority/type/interface/technique in the one line under its title. Don't restate a requirement in prose when its table row says it; don't explain a technique — show its table.

````markdown
# Test plan — <demand title>

> <New feature | Change to existing behavior> · <date> · <ticket key/link if any>
> Status: draft — <N> open questions · <N> cases blocked

## 1. Demand and sources
<2–4 sentences: what is being built or changed, for whom, as the sources describe it.>

| Source | Type | Version / date | Used for |
|---|---|---|---|
| <story / spec / contract / `path`> | requirement · contract · prototype · code · existing tests | <as given> | <what it gave the plan> |

**In scope:** <…>
**Out of scope:** <… — as the sources state, or "not stated">

## 2. Requirements covered
| ID | Requirement | Source |
|---|---|---|
| REQ-01 | <one rule/behavior, quoted or closely paraphrased> | <AC-1 / spec §2.3 / `path:line`> |

## 3. Interfaces affected
| Interface | Element | What changes / is created | Source |
|---|---|---|---|
| UI | <screen › field/button> | <…> | <…> |
| API | <METHOD /path> | <request/response fields, status codes defined> | <…> |
| Database | <table.column> | <created / updated / constraint> | <…> |
| Integration | <system / queue / event / job> | <…> | <…> |

## 4. Risks
| ID | Risk | Category | Requirements / interfaces | L | I | Level | Justification (source) |
|---|---|---|---|---|---|---|---|

## 5. Test types
| Type | Status | What it covers here / why not | Requirements / interfaces |
|---|---|---|---|
| Functional | applies | <…> | <…> |
| Performance | needs a source | <target not stated → Q-0n> | <…> |
| Accessibility | not applicable | <no UI in this demand> | — |

## 6. Test conditions and technique models
### 6.1 <Requirement or interface group>
<optional one line of conditions, only when the model table doesn't make them obvious>

<model tables / mermaid diagram from techniques.md, each with a one-line criterion choice:>
*Criterion: 3-value BVA — R-01 is high.*

### 6.n Coverage summary
| Technique | Applied to | Criterion | Items | Covered by cases |
|---|---|---|---|---|

## 7. Test cases
### 7.1 <Requirement or interface group>

#### CT-01 — <Condition and outcome, e.g. "Coupon with 5-character code is rejected">
P1 · functional, negative · API · BVA B1

```gherkin
@CT-01 @REQ-02 @R-01
Scenario: Coupon with 5-character code is rejected
  Given a customer with an open cart worth R$ 150,00
  When the customer applies the coupon "PROM5" to the cart
  Then the response status is 400
  And the response field "message" is "Código de cupom inválido"
  And the cart total remains R$ 150,00
```
*Expected: status and message — CA6; total unchanged — AC-3.*

#### CT-07 — Inactive coupon is rejected · ⚠️ blocked by Q-02
P2 · functional, negative · API · decision table R4

```gherkin
@CT-07 @REQ-05 @R-02 @blocked
Scenario: Inactive coupon is rejected
  Given the coupon "VERAO25" is disabled
  When the customer applies the coupon "VERAO25" to the cart
  # ⚠️ Q-02 — the sources don't define the response for an inactive coupon
```

#### CT-12 — Expired token is refused like any invalid token
P1 · security · API · error guessing → partition P-token-invalid

```gherkin
@CT-12 @REQ-09 @R-04
Scenario: Expired token is refused like any invalid token
  Given the customer's token expired 1 minute ago
  When the customer applies the coupon "PROMO10" to the cart
  Then the response status is 401
```
*Expected: 401 — contract ("401 sem token ou token inválido"); an expired token is an invalid token.*

## 8. Traceability
| Requirement | Cases | Risks | Status |
|---|---|---|---|
| REQ-01 | CT-01, CT-02, CT-05 | R-01 | covered |
| REQ-05 | CT-07 | R-02 | ⚠️ blocked by Q-02 |

**Not covered:** <requirement or risk — why (out of scope / blocked / not testable as written)>

## 9. Open questions
| ID | Question | What the sources say | Blocks | Owner | Status |
|---|---|---|---|---|---|
| Q-01 | <one sentence> | <silent / contradictory: A says…, B says…> | CT-07, CT-08 | PO | open |
````

## Gherkin rules
- **Title** = condition + outcome, specific enough to tell it apart from its neighbors without reading the steps. ✅ "Cart exactly at the minimum value accepts the coupon" ❌ "Coupon validation 2".
- **Given** sets up the state the case needs — data from the models, preconditions from the sources. Only what matters to this case.
- **One When** — the single action under test. Two actions means two cases (or the first one is a Given).
- **Then** is observable at the interface: screen text, HTTP status + body field, row/column in the database, message on the queue. Checks of stored data and of "nothing changed" are `And` lines of the same Then.
- **Concrete data** — real values from the model rows, in the format the source uses (`R$ 99,99`, `2026-03-31T23:59:59-03:00`). No `<valid value>` placeholders outside a Scenario Outline.
- **Every block stands alone.** Each ```gherkin block is read on its own (copied to a feature file, pasted in a ticket), so a non-English block starts with its own `# language:` line — every block, not only the first. Exception: the team's `test-case-writing.md` says not to use the header.
- **Data must survive Gherkin parsing and substitution.** Examples cells and quoted step values hold **literal values only** — what the step will actually receive:
  - Cells are trimmed, so a value whose leading/trailing spaces matter goes inside quotes in the cell (`| "  Senha12  " |`) and the step uses it quoted.
  - No notation in a cell or quoted value (`"A" × 121`, `60 × "c"`, `(60 characters)`, `omitted`): it would be sent as that text. A long or generated value is expressed by the **step**, in words a step definition can implement — `Given a name made of 121 letters "A"` — or written out literally.
  - Absent field, `null` and empty string are different partitions; give each its own row or step (`When the customer sends the request without the "cpf" field`) instead of substituting them into a JSON template, where `""` or a missing value breaks the body.
  - Never put a comment or a `⚠️` inside an Examples cell: a row with no source leaves the Outline and becomes its own blocked case.
- **One change per negative case.** Everything except the condition under test is valid and neutral — the same baseline as the positive case. Don't send an extra field, a second invalid value or a different profile alongside it; and don't send a field whose handling is itself an open question (the plan would not know which error answered). Otherwise another rule can answer first and hide the one being tested.
- **Data isolation.** Each case states the data it needs in its Given (`Given no customer with CPF "52998224725" exists`). A case that expects "nothing was created", a uniqueness check or a count uses data no other case creates; don't reuse one value across cases that create and cases that assert absence.
- **Scenario Outline** only when the steps are identical and only data varies; one Examples row per model row, with a column naming the row (`| row | code | result |` → `| B1-5 | PROM5 | rejected |`).
- **Tags**: `@CT-nn`, the requirement(s) `@REQ-nn`, the risk(s) `@R-nn`, and `@blocked` while an open question blocks it. If the team's `test-case-writing.md` defines tag patterns, use those in addition.
- **Declarative or imperative**: if the team's `test-case-writing.md` says which, follow it; otherwise, declarative in business terms for UI flows ("the customer applies the coupon") and explicit request/response terms for APIs.
- Under each scenario, one italic line saying where its expected results came from.
