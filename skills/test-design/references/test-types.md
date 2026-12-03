# Test types and interface checklists

Use this in session 2 to decide which test types apply, and in sessions 3–4 to find conditions per interface. Each checklist item is a **question to ask of the sources** — it becomes a test condition only when a source says what should happen; when the item matters but no source answers it, it becomes an open question.

## Contents
1. Test types (decide: applies / not applicable / needs a source)
2. UI (screens)
3. REST API
4. Database validation
5. Integrations, queues, events, jobs
6. Security
7. Performance
8. Accessibility and usability
9. Compatibility
10. Changes to existing behavior (regression and impact)

## 1. Test types
Based on the ISO/IEC 25010 product quality characteristics. Record each row in the plan's test-type matrix.

| Type | Covers | Applies when the sources… |
|---|---|---|
| Functional | correctness and completeness of the rules | always (the core of the plan) |
| Integration / end-to-end | data flowing between screen, API, database, other systems | the demand crosses more than one interface or system |
| API contract | request/response structure, types, required fields, status codes | an API is created or changed, or has consumers |
| Database validation | what is persisted, constraints, transactions | the demand creates/changes/deletes stored data |
| Security | authentication, authorization, data exposure, input handling | there are users, roles, personal or financial data, or external input |
| Performance | response time, throughput, load, volume | a target is stated, or the demand touches a high-volume path (→ ask for the target) |
| Reliability | error handling, recovery, retries, idempotency | there are external calls, payments, async processing |
| Accessibility | WCAG conformance of new/changed screens | there is a UI change |
| Usability | understandable messages, flow, feedback to the user | there is a UI change with user decisions |
| Compatibility | browsers, devices, OS, API versions, coexisting consumers | a target platform list exists, or an API changes for existing consumers |
| Regression | behavior that must not change | the demand changes existing behavior or shared code/data |
| Data migration | existing records under a new rule | stored data structure or meaning changes |

**Not applicable** needs a reason from the sources ("no UI in this demand"). **Needs a source** when the type matters but its target is missing — the condition is planned, its expected result is an open question (performance with no response-time target, accessibility with no stated level).

## 2. UI (screens)
- Each field: partitions and boundaries (techniques.md); required vs optional; default value; mask/format; max length enforced while typing vs on submit.
- Messages: exact text from the prototype/story; where they appear; when they clear.
- Buttons and states: enabled/disabled rules, loading state, double submit.
- Navigation: entry points, back, refresh, deep link, session expiry mid-flow.
- What the screen shows after success/failure, and whether it matches what was stored (follow the data).
- Permissions: what each role sees and can do on this screen.
- Empty, one, many, maximum items in lists; pagination, sorting, filters if any.

## 3. REST API
For each endpoint (method + path) the demand creates or changes:
- **Contract:** required/optional fields, types, formats, enums, nullability, extra/unknown fields, response schema — from the OpenAPI/spec.
- **Status codes:** only those the contract or story defines for each condition. RFC 9110 semantics help find conditions to ask about — 400 (client error), 401 (not authenticated), 403 (understood but refused), 404 (no current representation — or not disclosed), 409 (conflict with the resource's current state), 412 (precondition in headers false), 422 (syntax fine but cannot be processed) — **but the expected code for this product comes from its contract**; if the contract doesn't say, ask.
- **Method semantics (RFC 9110 §9.2):** GET/HEAD/OPTIONS are safe (no state change); PUT and DELETE are idempotent (same effect when repeated). **PATCH is neither safe nor idempotent by definition (RFC 5789)**, and neither is POST — a repeated POST/PATCH (retry, double click) is a condition worth planning: what does the source say should happen?
- **Auth:** without token, invalid/expired token, valid token of another user (object-level authorization), role without permission.
- **Input attacks:** wrong types, empty body, huge payload, special characters, injection strings — expected handling from the contract.
- **Collections:** pagination limits, sorting, filtering, empty results.
- **Concurrency:** two requests changing the same resource (optimistic locking, `If-Match` → 412) when the source defines it.
- **Consumers:** who else calls this endpoint (change demands) — does the change break them?

## 4. Database validation
Plan as postconditions of the cases (what must be true in the database after the action):
- **Persistence:** every field from the request/screen stored in the right column, with the right type, format, precision, time zone, encoding.
- **Defaults and generated values:** IDs, timestamps, status, audit fields (`created_at`, `created_by`, `updated_*`) — when the data model defines them.
- **Constraints:** unique, not null, foreign keys, check constraints — what does the system do when one is violated (the error the user/API sees)?
- **Nothing persisted on rejection:** a rejected request leaves no partial record.
- **Transactions:** multi-step writes are all-or-nothing (order + items + stock); what happens on failure halfway.
- **Deletes:** hard vs soft delete; related records (cascade, orphaned, blocked).
- **Derived data:** counters, balances, stock, totals updated consistently.
- **Existing data** (changes): records created under the old rule — do they still load, display, validate, and get migrated as the source says?

## 5. Integrations, queues, events, jobs
- Message/event published: when, payload fields, to which topic/queue — from the contract.
- Consumer behavior: duplicate message (idempotency), out-of-order, malformed message, dead-letter handling.
- Downstream unavailable: timeout, retry policy, fallback, what the user sees.
- Scheduled jobs: trigger time, time zone, run with no data, run twice, partial failure.
- Emails/notifications: trigger, recipient, content from the source, not sent on failure.

## 6. Security
Plan only what the sources and the demand's surface justify. OWASP API Security Top 10 (2023) as a checklist for APIs:
- API1 Broken Object Level Authorization — access another user's object by ID.
- API2 Broken Authentication — missing, invalid, expired credentials.
- API3 Broken Object Property Level Authorization — reading or writing fields the user shouldn't (mass assignment, excessive data in responses — passwords, internal fields).
- API4 Unrestricted Resource Consumption — limits on size, rate, page size.
- API5 Broken Function Level Authorization — admin-only operations with a regular role.
- API6 Unrestricted Access to Sensitive Business Flows — abuse of a flow at scale (coupon brute force, mass purchase).
- API7 Server Side Request Forgery — user-supplied URLs fetched by the server.
- API8 Security Misconfiguration — error details, stack traces, headers.
- API9 Improper Inventory Management — old versions/endpoints still exposed.
- API10 Unsafe Consumption of APIs — trusting third-party responses.
For screens: input sanitization (XSS), sensitive data on screen/logs/URLs, session handling. The expected behavior (status, message) comes from the sources; if security requirements aren't stated, the condition is planned and the expected result goes to the architect.

## 7. Performance
Only with a target from the sources (response time, throughput, concurrent users, data volume, SLA/SLO). Plan the condition (load profile from the use cases, volume of data, the endpoint/flow) and the target. **No target → open question to the architect/PO**; never write "should respond in under 2 seconds" without a source.

## 8. Accessibility and usability
- Accessibility (WCAG): keyboard navigation and focus order, labels for fields, error messages announced and associated to the field, contrast, text alternatives, no information by color only. The conformance level (A/AA) comes from the sources or is a question.
- Usability: messages say what happened and what to do; the user can recover from errors without losing input; consistent with the rest of the product (prototype as source).

## 9. Compatibility
Browsers, devices, OS versions, screen sizes, API versions — only from a stated support list. Combinations explode → classification tree + pairwise (techniques.md §6).

## 10. Changes to existing behavior
A change plan has three extra concerns:
- **Before × after.** For each changed rule: the old behavior (source: doc of the current system, code `path:line`, existing tests) and the new one (source: the change request). A case for the new behavior, and — where the change could leak — a case proving the old behavior is gone.
- **What must not change (regression).** Neighbor behaviors that share the code, screen, endpoint or data: list them with their source and plan a focused regression set, prioritized by risk. Not "run everything": name what and why.
- **Impact on consumers and data.** Other screens, APIs, reports, integrations that use what changed; records created under the old rule (still valid? migrated? displayed?); feature flags and rollout (old and new coexisting) when the sources mention them.
