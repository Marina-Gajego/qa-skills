# Risk analysis

Risk-based testing (ISTQB FL v4.0.1 §5.2): the risk analysis decides the test scope, the test types, the techniques and coverage depth, and the priority of each case. The plan lists **product risks** — what could be wrong in the product — not project risks (deadlines, people, tools); a project risk that blocks testing (no test environment for the integration) goes to open questions instead.

## Identify
Walk the requirements and interfaces with these categories:

| Category | Examples of product risk |
|---|---|
| BUS — business rule | wrong calculation, rule applied in the wrong combination, wrong outcome for a status |
| DATA — data integrity | partial writes, wrong values persisted, old records broken by a new rule, duplicates |
| SEC — security | access to another user's data, role escalation, sensitive data exposed |
| INT — integration | contract mismatch between screen, API and other systems; downstream failure handling |
| PERF — performance | slow response or failure under the stated load/volume |
| UX — usability/accessibility | user can't complete or understand the flow; inaccessible screen |
| REG — regression | existing behavior that shares code/data broken by the change |

Every risk is grounded in something in the sources: the complexity of a rule, a change to stored data, a role-based rule, an external dependency, a history the user mentioned. Don't list generic risks ("the system may have bugs") or speculate about business impact the sources don't support.

## Assess
Score likelihood and impact from 1 to 3; level = likelihood × impact.

| | 1 | 2 | 3 |
|---|---|---|---|
| **Likelihood** | simple, stable logic, little change | moderate complexity or some unknowns | complex rule, many combinations, new integration, change to existing data, open questions on the rule |
| **Impact** | cosmetic, easy workaround, few users | degraded experience with a workaround | money, data loss/corruption, security, legal, main flow blocked |

| Level | Score | Effect on the plan |
|---|---|---|
| High | 6–9 | strongest criteria (3-value BVA, all transitions, all decision rules); negative and integration cases; priority **P1** |
| Medium | 3–4 | standard criteria (2-value BVA, valid transitions, collapsed tables); priority **P2** |
| Low | 1–2 | each-choice partitions, main flows; priority **P3** |

Impact the sources don't let you judge → write "impact unknown" and add an open question for the PO; score likelihood only and treat the risk as medium until answered.

## Show in the plan

| ID | Risk | Category | Requirements / interfaces | L | I | Level | Justification (source) |
|---|---|---|---|---|---|---|---|
| R-01 | Discount applied when the cart is below the minimum | BUS | REQ-04 · `POST /checkout/coupon` | 2 | 3 | 6 High | rule combines 3 conditions (AC-3, AC-4) and affects the charged amount |

## Priority of cases
A case takes the priority of the highest-level risk it covers. Cases that cover a requirement but no listed risk are P3 unless they're the main success flow (P2). Keep priority about **importance**, not execution order.
