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

# with the app running and the Playwright MCP connected
claude plugin eval skills/exploratory-testing --no-publish --scaffold --mocks off --allow-tools Bash Write Edit "mcp__playwright__*" --runs 1 --case lunarpass-web-mission-control

# with ServeRest on port 3001
claude plugin eval skills/exploratory-testing --no-publish --allow-tools Bash Write Edit --runs 1 --case serverest-api-carts
```

`--no-publish` keeps the HTML report on your machine. Without it, `claude plugin eval` publishes the report to claude.ai when your account supports it, and the report includes the files the run worked on. Never publish the LunarPass session: the app is a course package that can't be redistributed.

`--mocks off` starts the real MCP servers, which run as you outside the sandbox. If the Playwright MCP isn't picked up by `claude plugin eval` in your setup, run the prompt in a normal session and grade it by hand against `graders/`.

The two sessions on a real product take about 10–30 minutes each. The warning case takes about a minute. Results go to `evals/results/`, which git ignores.
