# test-stack-discovery evals

Two cases on real, public test repos. Each case's `place-files.sh` clones its repo at a fixed commit into the scaffold folder, so the cases run on any machine:

| Case | Repo (commit) | What it checks |
|---|---|---|
| `lunarpass-separate-test-repo` | [lunarpass-playwright-tests](https://github.com/Marina-Gajego/lunarpass-playwright-tests) (`e7b1702`) + the LunarPass app as a sibling folder | layout B (separate test repo paired with the product), POM + fixtures architecture, recipes, questions in one block |
| `serverest-bdd-existing-file` | [serverest-bmad-tea-automation-qa](https://github.com/Marina-Gajego/serverest-bmad-tea-automation-qa) (`4725008`) + an existing v1 `.qa-skills/test-stack.md` | layout C (tests only), Cucumber + REST Assured architecture, the existing file is not overwritten, AI-agent folders are ignored |

## Prerequisites

- `git` and network access (the setup clones from GitHub).
- **`lunarpass-separate-test-repo` needs the LunarPass app.** It is a course package that can't be redistributed, so set `LUNARPASS_APP_DIR` to your copy in `.evals.env` at the repo root ([docs/evals.md](../../../docs/evals.md)); the setup links it as `./LunarPass`, next to `./LunarPassTests`, and stops with a message when it's missing. The app doesn't need to be running: the skill is read-only.
- Nothing else: the skill never runs the tests.

## Running

The cases use the `claude plugin eval` format (`prompt.md` + `case.yaml` + `graders/`). The setup script only runs with `--scaffold`, and the tools the cases need must be granted:

```bash
echo 'LUNARPASS_APP_DIR=/path/to/LunarPass' >> .evals.env   # claude plugin eval doesn't pass env vars to the setup
claude plugin eval skills/test-stack-discovery --no-publish --scaffold --allow-tools Bash Write Edit --runs 1
```

`--no-publish` keeps the HTML report on your machine. Without it, `claude plugin eval` publishes the report to claude.ai when your account supports it, and the report includes the files the run worked on. The LunarPass app is a course package that can't be redistributed, so never publish those runs.

A full discovery takes about 8–12 minutes per case. Results go to `evals/results/`, which git ignores.
