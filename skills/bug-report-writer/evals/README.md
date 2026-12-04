# bug-report-writer evals

Five cases that run on any machine (no app, no network). They check that the report is built only from what the user gave:

| Case | Input | What it checks |
|---|---|---|
| `complete-input-shipping` | a complete description in Portuguese | report first, facts kept, no invented steps or environment, ≤ 5 questions |
| `incomplete-input-no-invention` | two lines, Chrome only | no invented steps, impact or cause; the first question asks where it happens |
| `failed-automated-test` | a failing Playwright spec + CI log (`files/ci-failure/`) | steps from the test code, environment from the log, token and CPF masked, no root cause as fact |
| `exploratory-notes-several-findings` | session notes in English with three findings | one report per finding, the doubtful one stays suspected, nothing added |
| `api-missing-endpoint` | a Postman test without the endpoint | doesn't invent the method or endpoint; asks for it first |

Trigger cases for the description are in [triggers.json](triggers.json).

## Running

```bash
claude plugin eval skills/bug-report-writer --no-publish --scaffold --allow-tools Write --runs 3
```

`--no-publish` keeps the HTML report on your machine. Without it, `claude plugin eval` publishes the report to claude.ai when your account supports it, and the report includes the files the run worked on.

`--scaffold` is only needed by `failed-automated-test`, which copies its input files. A run takes about 40 seconds per case. Results go to `evals/results/`, which git ignores. Publish the numbers in [RESULTS.md](RESULTS.md).
