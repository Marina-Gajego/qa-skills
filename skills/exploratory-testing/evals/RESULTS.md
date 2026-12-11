# exploratory-testing — eval results

Results of the [eval cases](README.md), graded by an LLM judge against each case's `graders/` (one criterion per file, 3 judge votes, majority wins). Each cell is **criteria passed / total**; percentages are the summed total.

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
