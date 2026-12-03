# Test design techniques

How to choose, apply and show each technique in the plan. Definitions and coverage criteria follow the ISTQB Foundation Level syllabus v4.0.1 (ch. 4) and the Advanced Test Analyst syllabus v3.1.2 (ch. 3). The examples use an imaginary rule stated in a story ("the coupon code has 6 to 12 characters") — in a real plan every value comes from the demand's sources.

## Contents
1. Choosing techniques (signals)
2. Equivalence partitioning
3. Boundary value analysis
4. Decision table testing
5. State transition testing
6. Classification tree and pairwise testing
7. Use case / scenario testing
8. Combining techniques
9. Error guessing and checklists (experience-based)
10. Coverage summary in the plan

## 1. Choosing techniques
Read each test condition and look for the signal. Several signals → several techniques; that's normal.

| Signal in the requirement | Technique |
|---|---|
| Any data element with rules: input field, request field, parameter, output, config, date/time value | Equivalence partitioning |
| Ordered values with limits: lengths, amounts, quantities, dates, ages, counts, percentages | Boundary value analysis (on top of partitions) |
| "If A and B then X; if A and not B then Y" — outcome depends on a combination of conditions | Decision table |
| Statuses, lifecycle, workflow, "can only … when …", allowed actions per status | State transition |
| Many parameters/configurations, each with several values, too many combinations | Classification tree + pairwise |
| An actor reaching a goal through steps, with alternative and error paths | Use case / scenario |
| Always, after the systematic techniques | Error guessing (fault attacks) and checklists |

Depth follows risk (risk.md): high-risk conditions get the stronger coverage criterion (3-value boundaries, all transitions, all decision rules); low-risk ones the lighter one. Say which one you used and why, in one line under the model.

## 2. Equivalence partitioning (EP)
Divide a data element into partitions whose values the system is expected to treat the same way; one test per partition is enough, because a defect found by one value of the partition should be found by any other. Partitions must not overlap and must not be empty.

**Derive:**
1. For each data element in the condition, list the **valid** partitions (processed per the rule) and the **invalid** ones (rejected/ignored per the rule) — from the source, not from intuition.
2. Think beyond the obvious range: type (number vs text), format, empty/absent, null, size, character set, case — but an invalid partition only gets an expected result if the source says how it's handled; otherwise it's a question.
3. Pick one representative value per partition.

**Show in the plan:**

| ID | Element | Partition | Valid? | Representative | Source |
|---|---|---|---|---|---|
| P1 | code length | 6–12 characters | ✅ | `PROMO10` (7) | AC-2 |
| P2 | code length | < 6 characters | ❌ | `AB12` (4) | AC-2 |
| P3 | code length | > 12 characters | ❌ | `PROMOCAO2026XY` (14) | AC-2 |
| P4 | code presence | absent / empty | ❌ | `""` | contract: `code` required |

**Coverage:** each partition, valid and invalid, exercised at least once. With several elements: **Each Choice** — every partition of every element at least once (it doesn't cover combinations; decision tables or pairwise do).

**Pitfalls:** combining several invalid partitions in one case (the first rejection hides the others — one invalid partition per negative case); inventing partitions the source doesn't define the handling of; forgetting output partitions (e.g. discount result above/below a cap).

## 3. Boundary value analysis (BVA)
Exercise the edges of ordered partitions — where developers misplace or omit limits. Only for ordered partitions.

- **2-value BVA:** for each boundary, the boundary value and its closest neighbor in the adjacent partition.
- **3-value BVA:** the boundary value and both neighbors. More rigorous: if `x ≤ 10` were coded `x = 10`, 2-value (10, 11) wouldn't notice; 3-value adds 9 and does.

Use 3-value for high-risk limits, 2-value otherwise, and say which.

**Derive:** from each ordered partition, take min and max; add the neighbor(s) at the step the domain uses (1 character, 1 unit, R$ 0,01, 1 day, 1 second). **The step is part of the rule** — if the source doesn't say whether R$ 100,00 is included in "minimum R$ 100", the boundary is ambiguous: that's an open question, not a choice.

**Show in the plan:**

| ID | Boundary | Values (3-value) | Expected | Source |
|---|---|---|---|---|
| B1 | min length 6 | 5 ❌ · 6 ✅ · 7 ✅ | 5 rejected; 6, 7 accepted | AC-2 |
| B2 | max length 12 | 11 ✅ · 12 ✅ · 13 ❌ | 13 rejected | AC-2 |

**Coverage:** all boundary values identified (2-value), or boundaries plus both neighbors (3-value), each exercised at least once.

**Pitfalls:** "between 6 and 12" with no inclusive/exclusive statement — ask; boundaries of outputs and of time (expiry at 23:59:59 vs 00:00:00, time zone); boundaries of collections (0, 1, max items).

## 4. Decision table testing
For rules where combinations of conditions lead to different outcomes. Conditions and actions are rows; each column is a rule (a unique combination) with its actions.

**Derive:**
1. List the conditions (from the source) and the actions/outcomes.
2. Build the full table (2ⁿ columns for n Boolean conditions; extended entries for multi-valued conditions).
3. Remove infeasible columns (mark `N/A` in your working, drop them from coverage); collapse columns where a condition doesn't change the outcome (`–`).
4. Every column whose outcome the source doesn't define → **open question**. This is the technique's second value: it exposes gaps and contradictions in the requirements.

**Show in the plan:**

| Conditions / Actions | R1 | R2 | R3 | R4 |
|---|---|---|---|---|
| Coupon active | T | T | T | F |
| Cart ≥ minimum | T | T | F | – |
| First use by customer | T | F | – | – |
| **Discount applied** | X | | | |
| **Rejection: "already used"** | | X | | |
| **Rejection: below minimum** | | | X | |
| **Rejection: inactive** | | | | ⚠️ Q-02 |

Notation: T true · F false · – irrelevant · X action happens · blank action doesn't happen.

**Coverage:** every feasible column exercised at least once. Many conditions → minimize (collapse) or prioritize columns by risk, and say so.

## 5. State transition testing
For behavior that depends on a status and events. Model as a state diagram (mermaid) **and** a state table — the table shows the invalid transitions (empty cells) that the diagram hides.

Transition label: `event [guard] / action`.

**Show in the plan:**

```mermaid
stateDiagram-v2
    [*] --> Active: created
    Active --> Exhausted: last use [uses = limit]
    Active --> Expired: validity ends
    Active --> Disabled: admin disables
    Disabled --> Active: admin enables
```

| State \ Event | use | validity ends | disable | enable |
|---|---|---|---|---|
| Active | Active / Exhausted [limit] | Expired | Disabled | — |
| Exhausted | ❌ (expected: Q-04) | — | ? (Q-05) | — |
| Expired | ❌ "expired" (AC-5) | — | — | — |
| Disabled | ❌ (AC-6) | — | — | Active |

**Coverage, from weakest to strongest:**
- **All states:** every state visited.
- **Valid transitions (0-switch):** every valid transition exercised — the most used criterion.
- **All transitions:** every valid transition plus an attempt at every invalid one, **one invalid transition per case** (several in one case cause defect masking). Use for high-risk lifecycles (payments, orders, permissions).

**Pitfalls:** transitions nobody specified (can a disabled coupon expire?) — questions, not assumptions; guards on time; what happens to dependent data on each transition.

## 6. Classification tree and pairwise testing
When several parameters each have several values (a form with many fields, a configurable feature, browser × OS × language) and testing every combination isn't feasible.

**Classification tree:** classifications = parameters (inputs, environment, preconditions); classes = their partitions. Draw it as a nested list or table. It gives **test data combinations, not expected results** — each combination still needs its expected result from the source.

**Pairwise:** every pair of values of any two parameters appears in at least one combination. Rationale: most failures come from one parameter or the interaction of two (Kuhn et al.: 66% single, 97% one or two, in the domain studied). Residual risk: interactions of three or more — call it out for high-risk areas and add specific combinations the risk analysis points to.

**Derive:**
1. Reduce each parameter's values with EP first.
2. Mark incompatible combinations (constraints) and must-have combinations (high risk, most used).
3. Generate the set: `python3 -I <skill>/scripts/pairwise.py params.json` (see the script header for the format; it honors constraints and required rows). Without Python, build the table by hand and verify every pair.
4. Fill each row's expected result from the source.

**Coverage:** 100% of value pairs. Show the parameter table and the generated combinations table in the plan.

## 7. Use case / scenario testing
For actor-goal flows (checkout, registration, approval). Write the flows from the source:

- **Basic flow** — the main success path.
- **Alternative flows** — other valid paths to the goal (pay with coupon, pay without).
- **Exception/error flows** — failures and how the system handles them (payment declined, session expired).

**Coverage:** one case for the basic flow, plus at least one per alternative and per exception flow. Mutually compatible alternatives may share a case when the plan must be small; separate cases diagnose better.

**Pitfalls:** use cases rarely define every exception — build a decision table or flow from the narrative to find the missing ones (→ questions); end-to-end flows across interfaces (screen → API → database → email) are where integration defects live: plan at least the basic flow end to end.

## 8. Combining techniques
Techniques feed each other. Typical combinations:
- Decision table conditions that are ranges → partition and bound each condition; cases cover every rule *and* the boundaries of the partitioned conditions.
- State transition guards with limits (`[uses = limit]`) → boundaries on the guard (limit − 1, limit, limit + 1 attempt).
- Classification tree → feeds EP, BVA and pairwise.
- Use case steps → each input step gets EP/BVA; each decision point gets a decision table.

There is no single best technique; pick by applicability, risk and what the source lets you model.

## 9. Experience-based: error guessing and checklists
Run them after the systematic techniques, to fill their blind spots. They have no formal coverage — list which attack/checklist items you applied.

**Error guessing / fault attacks** — anticipate defects by type:
- **Input:** valid input rejected; missing/extra/wrong-type parameters; whitespace, case, accents and Unicode, emoji; leading zeros; very long values; special characters (`' " < > ; --`); copy-paste with hidden characters.
- **Output:** wrong format (currency, date, decimals, rounding), wrong value, truncated text, wrong language.
- **Logic:** missing case, wrong operator (`<` vs `≤`), wrong precedence of rules.
- **Computation:** rounding, overflow, division by zero, currency precision.
- **Interfaces:** field name or type mismatch between screen, API and database; contract drift; null vs absent field.
- **Data:** uninitialized/default values, duplicates, stale cache, existing records created under an old rule.

**Heuristics** (test ideas, not results):
- **Zero, One, Many** — no items, one, many (and the maximum).
- **Some, None, All** — of permissions, options, selected items.
- **Beginning, Middle, End** — position in lists, strings, periods.
- **Goldilocks** — too small, too big, just right.
- **CRUD** — for each entity the demand touches: create, read, update, delete, and what each does to related data.
- **Follow the data** — trace a value from entry to every place it's stored, shown or sent.
- **Interrupt** — refresh, back button, double click/submit, timeout, network drop, concurrent edit in two sessions.
- **Starve** — no permission, expired session, full disk/quota, downstream service unavailable.

**Checklists:** test-types.md has the per-interface and per-quality-characteristic checklists. Use only items relevant to the demand; each item becomes a condition only if the source defines the expected behavior — otherwise a question.

## 10. Coverage summary in the plan
Close the technique section with one table:

| Technique | Applied to | Criterion | Items | Covered by cases |
|---|---|---|---|---|
| EP | code, cart value | Each Choice | 9 partitions | 9/9 |
| BVA | code length, cart minimum | 3-value / 2-value | 10 values | 8/10 (2 blocked by Q-01) |
| Decision table | coupon acceptance | all feasible rules | 4 rules | 3/4 (R4 blocked by Q-02) |
| State transition | coupon status | all transitions | 6 valid + 5 invalid | 11/11 |
