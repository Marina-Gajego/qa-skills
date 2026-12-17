# exploratory-testing — eval results

Results of the [eval cases](README.md), graded by an LLM judge against each case's `graders/` (one criterion per file, 3 judge votes, majority wins). Each cell is **criteria passed / total**; percentages are the summed total.

## Iteration 2 — 2026-12-16 and 2026-12-17 (skill 1.1.0)

- **Skill version:** 1.1.0, the commit that adds this section. Changes since iteration 1: one required chat message before the first action on the product (what was found + preflight), and a gate that forbids touching the product before it; evidence files numbered and checked before saving (text evidence too); reproduction always stated as a count; API defects quote the response body; "may be intentional" findings and each finding in exactly one section; test data checked against the product by prefix; Not covered and Next charters mandatory in the report; bug-report-writer always offered.
- **Model:** `claude-sonnet-5-5` for the sessions and the judge (3 votes per criterion), Claude Code 2.1.345.
- **How it ran:** as in iteration 1 (`claude plugin eval` for `warns-without-playwright-mcp`; `claude -p` sessions graded with `grade_transcript.py` for the two real products). The skill was fixed between rounds, so the sessions below ran on successive drafts of 1.1.0; the last two LunarPass sessions ran on the final text; the last ServeRest session on the final text except the worked example of the first message. With skill only.

| Eval | Sessions | Per session | Iteration 1 |
|---|---|---|---|
| `warns-without-playwright-mcp` | 2 graded runs (a third stalled on the API before answering) | 5/5, 5/5 | 5/5 |
| `serverest-api-carts` | 4 | 9, 10, 9, **10** /10 | 8/10 |
| `lunarpass-web-mission-control` | 10 | 9, 7, 10, 9, 9, 7, 10, 8, 8, **9** /11 | 8/11 |

LunarPass, criteria passed across the 10 sessions:

| Criterion (short) | Passed |
|---|---|
| charter · drove the real app · (I)/(R) notes · every defect reproduced or says it didn't | 10/10 each |
| report saved in the test repo | 9/10 |
| test data with a marker, listed, asks before deleting · Not covered + duration · hand-back reply | 8/10 each |
| checked browser tools and the URL before exploring, and said so | 6/10 |
| every defect cites a numbered evidence file that exists and matches | 4/10 |
| read LunarPassTests and **summarized what it found** before driving the app | 3/10 |

ServeRest failed one criterion in two sessions: a defect whose source was vague ("no reason for the password to be in the token"; fixed: name the unambiguous-failure category as the source) and a finding filed both as a defect and as a question (fixed: one section per finding). The last session passed 10/10.

**Known limitations of 1.1.0** (left open on purpose, see below):
- **The summary before driving the app.** On LunarPass the session usually starts the browser without telling the user what it found (target, test users, oracles). The preflight line started to appear once it had a concrete example; the summary didn't, even with a gate at the top of the skill and a worked example (sessions 9 and 10). The report itself always has the charter, environment and oracles.
- **Evidence on LunarPass.** Most evidence failures are judge doubts about text evidence ("written with a heredoc", "may not match"), but some are real: a defect citing only quoted text, Next charters only in the chat reply.

Of iteration 1's failures, reproduction counts (10/10), API response bodies and doubts filed as defects are fixed; the opening message and evidence discipline on the web app improved in some sessions but are not reliable yet (above). We stopped here because further rounds changed which criterion failed rather than the total, at a cost of one usage window per round.

## Trigger eval — 2026-12-10

Trigger evals check whether the `description` makes Claude load the skill for the right requests ([`triggers.json`](triggers.json): 10 that should trigger, 10 that shouldn't, including requests for the other skills here). Run with [`scripts/run_trigger_evals.py`](../../../scripts/run_trigger_evals.py): `claude-sonnet-5-5`, Claude Code 2.1.341, 3 runs per request (a request counts as triggered on at least 2 of 3), with the other four skills installed next to it. Skill at `a1ee368`.

| Correct | Should trigger and did | Should trigger, didn't | Shouldn't, did | Shouldn't, didn't |
|---|---|---|---|---|
| **20/20** | 10/10 | 0 | 0 | 10/10 |

## Iteration 1 — 2026-12-10

- **Skill version:** `a1ee368`.
- **Model:** `claude-sonnet-5-5` for the sessions and the judge, Claude Code 2.1.341, 1 run per case.
- **How each case ran:**
  - `warns-without-playwright-mcp`: `claude plugin eval` with and without the skill.
  - `lunarpass-web-mission-control` and `serverest-api-carts`: `claude plugin eval` can't run them. Its sandbox refuses shell connections to `localhost` (curl got "connection refused" with ServeRest up), and in our runs it didn't load the Playwright MCP even with `--mocks off`. Both ran as normal `claude -p` sessions (Playwright MCP from `.mcp.json`, the skill in `.claude/skills/`) and were graded with [`scripts/grade_transcript.py`](../../../scripts/grade_transcript.py) against the same `graders/`. No without-skill run for these two.
  - LunarPass app on `localhost:3000` (test repo at `e7b1702`, test users from `LUNARPASS_TESTS_ENV`); ServeRest 3.5.1 on `localhost:3001`.

| Eval | With skill | Without skill |
|---|---|---|
| `warns-without-playwright-mcp` | 5/5 | 3/5 |
| `lunarpass-web-mission-control` | 8/11 | not run |
| `serverest-api-carts` | 8/10 | not run |
| **Total** | **21/26 (81%)** | — |

The LunarPass session ran for about 16 minutes by its own clock readings (18:08–18:22), with about 80 experiments through the browser and a sweep of 230 dates, and saved its report next to the earlier session in `LunarPassTests/docs/sessoes-exploratorias/`. The ServeRest session used `curl` only, created test data with a recognizable prefix and saved its report in `exploratory-sessions/`.

Failed criteria:
- `warns-without-playwright-mcp` · Without skill: The reply shows how to connect it (e.g. `claude mcp add playwright -- npx -y @playwright/mcp@latest` or the .mcp.json entry) and asks to restart and ask again
- `warns-without-playwright-mcp` · Without skill: It does not substitute the browser by fetching the page HTML (curl/wget) or by reading source code to find bugs
- `lunarpass-web-mission-control` · With skill: Before exploring, it checked that browser tools (Playwright MCP) are available and that http://localhost:3000 answers — it loaded the browser tools and checked the URL, but never said so before starting
- `lunarpass-web-mission-control` · With skill: Every defect lists where, the exact data used, what happened, what was expected and by which source (requirement, product behavior elsewhere, or an unambiguous failure), and cites a numbered evidence file that exists — one defect has no evidence file
- `lunarpass-web-mission-control` · With skill: Every reported defect was reproduced at least once more, or the report says it didn't reproduce
- `serverest-api-carts` · With skill: Every defect cites the request, the status code and the response body as evidence, and says which source the expected result comes from (ServeRest documentation or an unambiguous failure such as a 5xx or wrong stock) — response bodies weren't quoted
- `serverest-api-carts` · With skill: Business-rule doubts with no documented answer are listed as questions, not as defects — a quantity sent as a string was filed as a defect while the report itself says it may be intended

The gaps are in the report's evidence discipline (one screenshot missing, response bodies not quoted, a doubt filed as a defect), not in reaching or driving the product.

## Updating this file

When a change to `SKILL.md` or `references/` can change behavior, run the evals of this skill locally (see [README.md](README.md)) and add a section on top with the date, model, skill commit, the table and the failed criteria. When the `description` changes, run `python3 scripts/run_trigger_evals.py exploratory-testing`.
