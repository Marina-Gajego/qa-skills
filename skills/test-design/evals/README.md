# test-design evals

Eight cases that run on any machine (no app, no network): each `place-files.sh` copies the demand's documents from `files/` into the scaffold folder.

| Case | What it checks |
|---|---|
| `blocks-without-requirements` | refuses to plan from a title alone and asks for the documents |
| `new-feature-coupon-checkout` | new feature over UI, API and database: partitions, boundaries, decision table, state model |
| `change-password-policy` | a change to existing behavior, with the current code as a cited source |
| `order-status-lifecycle` | state transitions with a queue event and an e-mail |
| `report-export-pairwise` | pairwise combinations with the bundled generator |
| `english-plan-team-format` | an English plan in the team's own `test-case-writing.md` format |
| `story-contract-conflict` | story × OpenAPI conflicts become open questions; no side is picked |
| `spanish-role-permissions` | a Spanish plan for role permissions |

Trigger cases for the description are in [triggers.json](triggers.json).

## Running

```bash
claude plugin eval skills/test-design --no-publish --scaffold --allow-tools Bash Write Edit --runs 1
```

`--no-publish` keeps the HTML report on your machine. Without it, `claude plugin eval` publishes the report to claude.ai when your account supports it, and the report includes the files the run worked on.

A run takes from under a minute (the blocking case) to about 10 minutes per case. Results go to `evals/results/`, which git ignores. Publish the numbers in [RESULTS.md](RESULTS.md).
