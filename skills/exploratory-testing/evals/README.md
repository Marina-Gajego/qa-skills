# exploratory-testing evals

| Case | Target | Needs | What it checks |
|---|---|---|---|
| `warns-without-playwright-mcp` | LunarPass URL (not reached) | nothing | without browser tools it warns, shows the setup command and stops; never simulates a session |
| `lunarpass-web-mission-control` | LunarPass web app on `http://localhost:3000` | the app running + Playwright MCP | a real SBTM session: charter, (I)/(R) notes, defects with evidence and sources, report inside the test repo |
| `serverest-api-carts` | ServeRest API on `http://localhost:3001` | ServeRest running | a real API session with `curl`: batches, data with a prefix, defects with request/response evidence |

`warns-without-playwright-mcp` runs on any machine. The other two drive a real product, so they need it running first.

## Prerequisites

- **`lunarpass-web-mission-control`:**
  - The LunarPass app must be running on port 3000. It is a course package that can't be redistributed; set it up and start it from its own README (`yarn start`).
  - Set `LUNARPASS_TESTS_ENV` to your `LunarPassTests/.env` (test users) so the session can log in; the file isn't in the public repo.
  - The setup clones the public test repo [lunarpass-playwright-tests](https://github.com/Marina-Gajego/lunarpass-playwright-tests) (`e7b1702`) as `./LunarPassTests`, for requirements, test users and earlier session reports. The session report is written inside that clone.
  - The Playwright MCP must be available to the run (`claude mcp add playwright -- npx -y @playwright/mcp@latest`), with its tools granted.
- **`serverest-api-carts`:**
  - ServeRest 3.5.1 must be running on port 3001, e.g. `docker run -p 3001:3000 paulogoncalvesbh/serverest:3.5.1`, or `npx serverest@3.5.1 -p 3001`.
  - `curl` must be installed.
  - The session creates users, products and carts; restarting ServeRest discards them.

## Running

The cases use the `claude plugin eval` format (`prompt.md` + `case.yaml` + `graders/`):

```bash
# any machine
claude plugin eval skills/exploratory-testing --no-publish --allow-tools Bash Write Edit --runs 1 --case warns-without-playwright-mcp
```

`--no-publish` keeps the HTML report on your machine. Without it, `claude plugin eval` publishes the report to claude.ai when your account supports it, and the report includes the files the run worked on. Never publish the LunarPass session: the app is a course package that can't be redistributed.

### The two sessions on a real product

`claude plugin eval` can't run `lunarpass-web-mission-control` and `serverest-api-carts` (Claude Code 2.1.341): its sandbox refuses shell connections to `localhost`, so `curl` can't reach ServeRest, and it didn't load the Playwright MCP from `.mcp.json`, even with `--mocks off` and the repository root as target. Run them as normal sessions and grade them with the same criteria:

```bash
R=$PWD                                  # this repository
W=$(mktemp -d) && mkdir -p $W/.claude/skills && ln -s $R/skills/exploratory-testing $W/.claude/skills/
cp $R/.mcp.json $W/                     # Playwright MCP (LunarPass case only)
cd $W && LUNARPASS_TESTS_ENV=/path/to/LunarPassTests/.env bash $R/skills/exploratory-testing/evals/lunarpass-web-mission-control/place-files.sh
claude -p "$(sed '1,/^---$/d' $R/skills/exploratory-testing/evals/lunarpass-web-mission-control/prompt.md)" \
  --mcp-config .mcp.json --strict-mcp-config --max-turns 120 \
  --allowedTools "Read Glob Grep Skill Write Edit Bash mcp__playwright__*" --output-format stream-json --verbose > session.jsonl
python3 $R/scripts/grade_transcript.py session.jsonl $R/skills/exploratory-testing/evals/lunarpass-web-mission-control . grade.json 3
```

For `serverest-api-carts`, skip the `.mcp.json`, `place-files.sh` and `--mcp-config` parts and use that case's `prompt.md` and folder.

The two sessions on a real product take about 10–30 minutes each. The warning case takes about a minute. Results go to `evals/results/`, which git ignores.
