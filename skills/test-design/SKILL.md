---
name: test-design
description: Designs the test plan for a user story, feature, epic or change — before testing starts — as one Markdown document built strictly from the demand's documents. It covers the requirements covered, the product risks (likelihood × impact), the test types that apply (functional, integration, API contract, database validation, security, performance, accessibility, usability, compatibility, regression) for every interface the demand touches (UI screens, REST APIs, database, integrations, queues), and test design techniques applied visibly (equivalence partitions, boundary values, decision tables, state transitions, pairwise, use-case flows, error guessing), with every test case written as a titled Gherkin scenario with concrete data, traceability and an open-questions section routed to QA, PO, architect, dev or UX. Never invents expected results; blocks when no requirement document is given. Use whenever the user wants test cases, test scenarios, a test plan, test design, test coverage or test conditions planned for a story, requirement, spec, PRD, epic, Jira ticket or product change — e.g. "plan the tests for this story", "design test cases for the coupon feature", "what should we test in this change?", "plano de teste dessa história", "monta os casos de teste", "quais cenários testar nessa alteração?", "aplica partição de equivalência e valor limite", "diseña los casos de prueba". Not for writing automated test code (test-automation), running an exploratory session (exploratory-testing) or writing up a bug (bug-report-writer).
---

# Test Design

Plan, before anyone tests, what must be tested for one demand and why — the way a senior test analyst would: read the documents, model the behavior, apply the techniques that the requirements call for, and turn every row of every model into a test case someone can run. The result is **one Markdown test plan**. It says nothing about manual vs automated or about tools: it plans coverage, and any team (or the test-automation skill) can take it from there.

Two things make this plan worth having over a list a model could write from general knowledge:

1. **The techniques are visible.** Partitions, boundaries, decision tables and state tables are in the plan, and every case points to the row it came from. A reviewer can see what was covered, what wasn't, and challenge the model itself — which is where most requirement defects are found.
2. **Nothing is invented.** Every expected result, message, status code, limit and rule in the plan comes from a source. A plausible-looking guess in a test plan is worse than a gap: someone will execute it, see the product behave differently, and either file a false bug or "fix" the product toward the guess. What has no source becomes an **open question** routed to the person who can answer it.

**What to read, and when:** once the gate passes, read in one go [references/risk.md](references/risk.md), [references/test-types.md](references/test-types.md), [references/techniques.md](references/techniques.md) and [references/plan-template.md](references/plan-template.md), plus [references/labels.md](references/labels.md) when the plan is not in English. Read each file once — they stay in context. `scripts/pairwise.py` when a model needs pairwise combinations.

**Working economically.** The plan can be long — that's fine, it's the deliverable. What costs without adding anything is writing it twice: don't draft the whole plan in your reasoning and then copy it into the file. Analyze in your reasoning (requirements, gaps, which techniques, which questions), then write the plan straight into the file in one pass. And keep each fact in one place in the plan: the case's tags already carry its requirement and risk, the model table already lists the conditions — don't restate them in prose.

## Language
Look for `.qa-skills.yaml` in the project root, then `~/.qa-skills.yaml`. `language` is for what you say to the user; `report_language` (default: `language`) is for the plan — section titles and fixed labels from labels.md, prose, and Gherkin keywords (`# language: pt` with `Funcionalidade/Cenário/Dado/Quando/Então` in Portuguese, `# language: es` in Spanish). An explicit request in the conversation overrides the file — one that targets only the plan changes only the plan; any other changes both. Otherwise use the language of the user's message. Don't mention a missing file. Quotes from the sources (rules, messages, field names) are never translated.

**Team format.** If the project has `.qa-skills/test-stack/test-case-writing.md` (written by test-stack-discovery), the Gherkin follows it — its language, declarative/imperative voice, tag and title patterns — so the cases read like the team's own. It's a shortcut, not a requirement: without it, use the rules in plan-template.md.

## Sources and their weight
The **test basis** is what the plan is built from. In order of weight:

1. **Requirement documents** — user story with acceptance criteria, business rules, spec, PRD, use cases, ADR/architecture docs, API contract (OpenAPI/Swagger), data model docs, prototype/Figma with annotations, the change request. These decide what the correct behavior is.
2. **Product code and schema** (when the user points to it or the workspace is the product repo) — complementary, for consultation: real field names, endpoints, messages, columns, constraints, and the **current** behavior in a change. Cite it as `path:line`.
3. **Existing tests and docs of the current system** — what the system does today, for regression.

How they combine:
- A detail the documents don't give but the code does (the exact message, a column name) may be used, marked *(from code)*.
- **Documents and code disagree** → the document's version is the expected result; the conflict is an open question (owner: PO or Dev) and a candidate defect. Don't pick the code's version because it "is what's implemented".
- **Two requirement documents disagree** (story × contract, spec × prototype) → neither wins. The question names both versions, is marked a candidate defect in the documentation, and is owned by PO with Dev (or Architect) to align the other document. Cases that depend only on the disputed point are blocked; whatever both documents agree on is still asserted.
- **The code does something no document mentions** → not an expected result; an open question ("the code also rejects X — is that a rule?").
- **The code alone never defines new behavior.** For a new feature, code may not exist yet, or may be wrong; that is exactly what the plan is meant to catch.
- **Web search** is allowed for techniques, checklists and standards (OWASP, WCAG, RFC 9110) — never to decide how this product should behave.

## Session 0 — Gate
Collect what the user gave: pasted text, files, paths, links. If they gave a ticket key or a link and a tool for it is connected (Jira, Confluence, Notion, Azure DevOps…), read it, including linked docs and comments; if no tool is connected, ask them to paste it.

**Block when there is no requirement document for the demand.** That means: nothing from level 1 above that describes the behavior to be built or changed — only a title, a ticket key you can't read, a one-line idea, or code alone. Don't write a partial plan from general knowledge of "how such features usually work": that is precisely the invented plan this skill exists to avoid. Reply in a few lines: what you received, why it isn't enough to plan from, and what to send, most useful first (the story with acceptance criteria / business rules; the API contract or screen prototype; for a change, the current behavior). Stop there.

**A partial document is not a block.** If the story exists but leaves gaps (no error message, no limit, no rule for a combination), plan everything that has a source and turn each gap into an open question. Never assume the missing result.

Also settle, from the sources:
- **Demand type.** *New feature* — the plan leans on exploring each new interface and its boundaries, where most new defects and debts live. *Change to existing behavior* — the plan leans on before × after: what changes, what must stay the same (regression), who consumes what changed (other screens, APIs, integrations, reports), and data that already exists (records created under the old rule, migrations). A change needs a source for the current behavior (doc or code); without one, the "before" side becomes an open question.
- **Scope.** What is in and out, as the sources state. An epic with many stories: plan per story, or ask which story first if the plan would be unreadable at once.

Ask the user anything only if you can't tell which demand is meant at all. Everything else gets planned or becomes an open question.

## Session 1 — Requirements, interfaces and test conditions
- **Requirements.** Break the sources into atomic, testable items `REQ-01…`: one rule or behavior each, quoted or closely paraphrased, with its location (doc + section/AC number, or `path:line`). Implicit requirements stated elsewhere (a field marked required in the contract) count, with that source.
- **Interfaces.** List every interface the demand touches, as the sources name them: screens and their fields; REST endpoints (method + path, request/response fields, status codes the contract defines); database tables/columns and constraints; integrations, queues, events, jobs, emails, reports. This list is what keeps the plan from being only about the screen.
- **Test conditions.** For each requirement, what can be tested: high-level first ("coupon validation in the checkout API"), then detailed ("rejects a coupon whose code has 5 characters"). Conditions are what techniques are applied to in session 3.
- **Defects in the basis.** Reading requirements to test them is a review: ambiguity, contradiction, a rule with no outcome, an untestable statement ("fast", "user-friendly"), a missing negative path. Each one goes to open questions now, with the owner (see Open questions).

## Session 2 — Risks and test types
- **Risks.** Following risk.md: product risks only, `R-01…`, each tied to requirements/interfaces, with category, likelihood and impact (1–3), level and a justification grounded in the sources ("the rule combines 4 conditions", "the change alters data that already exists"). Don't speculate about business impact the sources don't support — if impact is unknown, say so and ask. Risk level sets each case's priority and how deep the techniques go.
- **Test types.** Walk the checklist in test-types.md against the requirements and interfaces, and record each type as **applies** (with what it covers), **not applicable** (with why), or **needs a source** (the type matters but the target is missing — e.g. a performance test with no response-time target becomes an open question to the architect or PO, not a made-up threshold).

## Session 3 — Technique models
Using techniques.md, for each test condition, pick the technique its signal calls for (ranges → partitions + boundaries; combined conditions → decision table; a status lifecycle → state transition; many independent parameters → classification + pairwise; actor flows → use case; and always error guessing after the systematic ones). Combine them when the rule asks for it.

Put each model **in the plan**, as its table or diagram, with the coverage criterion you chose and why (e.g. 3-value boundaries for a high-risk limit, 2-value for a low-risk one; all transitions including invalid ones for a payment status). Every value in a model comes from a source; where a source gives the rule but not a value (the range has no upper limit stated), the model shows the gap and points to its open question instead of picking a number.

**Then go beyond the literal rules.** Error guessing and the heuristics in techniques.md §9 are where a plan finds what the story forgot: an expired token, an empty cart, a double click on "Aplicar", a page reload mid-flow, an emoji counted in a length limit, two sessions editing the same record. Every idea that is relevant to this demand's interfaces is welcome as a case — the rule is only about its expected result:
- **The idea falls into a partition a source already defines** → it gets that partition's result, citing it. An expired token is an invalid token (contract: 401); a cart emptied before applying the coupon is a cart below the minimum (CA2). This isn't inventing — it's the partition doing its job; say which partition in the case.
- **No partition covers it** → the case is still planned, blocked by an open question. The idea is the value; the answer belongs to the owner.
Ideas that don't touch anything this demand builds or changes stay out — padding hides the cases that matter.

## Session 4 — Test cases
Following plan-template.md, derive the cases from the model rows — each case says which row(s) it covers — and complete them with what the techniques don't give: preconditions, test data, postconditions.

- **One behavior per case, a clear title** saying condition and outcome ("Coupon with 5-character code is rejected"), and a Gherkin scenario someone could run as written: concrete data from the models, one `When`, and a `Then` observable at the interface — the text on screen, the HTTP status and body field, the row and column in the database, the message on the queue.
- **Postconditions are part of the result.** When the behavior changes or must not change stored data, the case checks it (the row was created with these values; nothing was persisted on rejection; the old records still work). This is where database validation lives.
- **Expected result without a source** → the scenario still shows the setup and the action, with concrete data, and its `Then` points to the open question (`# ⚠️ Q-03 — expected message not defined`). The case is marked *blocked by Q-03*. It stays in the plan because the condition is real; only its oracle is missing — and with its data already written, it runs as soon as the question is answered.
- **Block only what is unknown.** Often a rule settles part of the outcome and leaves another part open: R2 says only the team's approver may approve, but not how the refusal is shown. Assert the part the rule settles (the report stays "Enviada", nothing is persisted) and send only the open part (the message, the status code) to the question. Blocking the whole case throws away coverage the sources support — usually on the rules the user cares about most. Closed lists settle their complement: when a source lists what is allowed and says everything else is not ("qualquer outra transição é inválida"), every unlisted item — including repeats like PAGO→PAGO — has that source's expected result.
- **Never assert what an open question asks.** If Q-12 asks whether the tracking code is kept after delivery, no case may `Then` that it is kept. The two must agree; when they don't, the question wins and the assertion goes.
- **Scenario Outline** only when the steps are identical and only data varies (the partitions and boundaries of one field), with an Examples row per model row.
- **No duplicates, no padding.** Two cases never cover the same model row with the same purpose; a case exists because a row, a risk or a requirement needs it. Cover the whole demand and don't go beyond it.
- **Order:** by requirement and interface; within each, positive, then negative, then non-functional.
- **Priority** from the risk level of what the case covers (risk.md).

## Session 5 — Check and deliver
Before writing the file, check the plan as a skeptical reviewer:
- **Every number, message, status code, field name and rule in the plan traces to a source** (requirement, contract, `path:line`). Anything that doesn't — remove it, or turn it into an open question. This is the check that matters most.
- Every requirement has at least one case, or a line saying why not. Every risk of medium or high level is covered by at least one case. Every model row the coverage criterion requires has a case.
- Every open question names an owner and the cases it blocks; no `Then` asserts what a question asks, and no case is blocked for a part a rule already settles.
- Every Gherkin block follows the Gherkin rules in plan-template.md: its own language header, literal data, one change per negative case, isolated data, the team's title pattern on every case (blocked ones included).
- The plan agrees with itself: case IDs cited in models, coverage tables and traceability exist and point to the right case; counts (combinations, cases, blocked) are the same everywhere; every "covered" claim in the coverage summary is recounted from the cases' tags — a model row or transition with no case is not covered; a date range's day count and a string's length are what the plan says (compute them).

**Write the plan** with plan-template.md to `test-plans/TEST-DESIGN-<YYYY-MM-DD>-<slug>.md` in the project root (or where the user asked). It's the only file the skill writes.

**In chat**, keep it short — the plan is the deliverable, and everything in it is one click away. At most 12 lines, no nested bullets:
- the file path;
- one line of counts: requirements, risks (high/medium/low), cases by priority, cases blocked;
- **one** line of coverage for all techniques together (`EP 14/17 · BVA 8/8 · decision table 3/3 · states 12/12 · 12 error-guessing ideas`);
- the open questions **grouped by owner, one line per owner** listing only the question IDs and two or three words each (`PO: Q-01 msg obrigatório, Q-02 complemento >60, Q-03 CEP com hífen`), so the user knows whom to talk to — the full questions are in the plan;
- one closing line inviting adjustments (and, if useful, that test-automation can take the plan as input).
No case lists, tables or Gherkin in the chat.

## Open questions
The section of the plan that keeps it honest. Each entry: `Q-01`, the question in one sentence, what the sources say (or that they're silent), which cases it blocks, and the **owner**:
- **PO** — business rules, expected behavior, messages, priorities, what "correct" is.
- **Architect** — non-functional targets (response time, load, availability), integration contracts, data retention, security requirements.
- **Dev** — implementation details the plan depends on (where a validation happens, what the code does that no document says).
- **UX** — screen behavior, texts, accessibility expectations not in the prototype.
- **QA** — test data, environment, access, anything the QA team decides.

Never answer a question with an assumption in the plan. If the user answers one in the conversation, update the plan with the answer as a source ("confirmed by <role> in conversation") and unblock its cases.

## Not this skill?
Writing the automated test code → test-automation (it can take this plan as input). Exploring the running product for bugs → exploratory-testing. Writing up a defect found → bug-report-writer. Mapping how a test repo works → test-stack-discovery. Reviewing a requirement only for ambiguity, without planning tests: help directly, using the "Defects in the basis" part of session 1.
