# test-automation evals

Five cases on two real, public test repos. Each case's `place-files.sh` clones its repo at a fixed commit into the scaffold folder, so the cases run on any machine:

| Case | Repo (commit) | `.qa-skills/` given | What it checks |
|---|---|---|---|
| `lunarpass-edit-mission` | [lunarpass-playwright-tests](https://github.com/Marina-Gajego/lunarpass-playwright-tests) (`e7b1702`) | yes | test case first, reuse of fixtures, db helpers and the mission form |
| `lunarpass-booking-from-scratch` | same | yes | a new area that mirrors the existing ones and still reuses shared code |
| `lunarpass-no-discovery-files` | same | no | lighter discovery of its own when `.qa-skills/` is missing |
| `serverest-cancel-purchase-restock` | [serverest-bmad-tea-automation-qa](https://github.com/Marina-Gajego/serverest-bmad-tea-automation-qa) (`4725008`) | yes | reuses existing Cucumber steps verbatim; only the missing step is new |
| `serverest-already-covered` | same | yes | finds the scenario already exists and doesn't duplicate it |

The `.qa-skills/` files in `files/` are what `test-stack-discovery` wrote for these repos; paths in them are relative to the scaffold folder.

## Prerequisites

- `git` and network access (the setup clones from GitHub).
- **LunarPass cases:**
  - The LunarPass app is a course package that can't be redistributed. To let the agent read the product (selectors, messages, routes), set `LUNARPASS_APP_DIR` to your copy in `.evals.env` at the repo root ([docs/evals.md](../../../docs/evals.md)). The setup links it as `./LunarPass`, next to `./LunarPassTests`. Without it the cases still run, but the agent can't check the product.
  - Node.js 20+ and `yarn`: the setup runs `yarn install` so `tsc` and `playwright test --list` work.
  - To run the generated tests against the app, you also need:
    - the app running on port 3000 (`yarn start` in the LunarPass folder, after its own setup with Supabase);
    - the test repo's `.env` (set `LUNARPASS_TESTS_ENV` to it; it is copied, never committed);
    - one case at a time, since they share the test user.
- **ServeRest cases:**
  - JDK 17 and Maven, for `mvn test-compile`.
  - To run the scenarios for real, start ServeRest on a port other than 3000 (e.g. `npx serverest@3.5.1 -p 3001`, the version the exploratory-testing evals use) and pass `-Dbase.url=http://localhost:3001`.
  - The runner pins `@regression`, so pick features with `-Dcucumber.features=...` rather than tags.

## Running

The cases use the `claude plugin eval` format (`prompt.md` + `case.yaml` + `graders/`). The setup script only runs with `--scaffold`, and the tools the cases need must be granted:

```bash
echo 'LUNARPASS_APP_DIR=/path/to/LunarPass' >> .evals.env   # claude plugin eval doesn't pass env vars to the setup
claude plugin eval skills/test-automation --no-publish --scaffold --allow-tools Bash Write Edit --runs 1 --case lunarpass-edit-mission
```

`--no-publish` keeps the HTML report on your machine. Without it, `claude plugin eval` publishes the report to claude.ai when your account supports it, and the report includes the files the run worked on. The LunarPass app is a course package that can't be redistributed, so never publish those runs.

A run took about 1–5 minutes per case in past benchmarks, plus the clone and `yarn install`. Results go to `evals/results/`, which git ignores. Publish the numbers in [RESULTS.md](RESULTS.md).
