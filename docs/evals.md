# Running evals

Evals check how a skill behaves ("did it reuse the step?", "did it block without a requirement?"), so they need an agent and an LLM. **They never run in CI.** The pipeline only runs static checks (see [CONTRIBUTING](../CONTRIBUTING.md)). You run the evals on your machine and commit the results, so anyone reading the README can check the numbers.

| What | Where it runs | Needs an agent? | Time |
|---|---|---|---|
| Static checks + script tests | GitHub Actions, every pull request and push to `main` | no | under a minute |
| Trigger evals (`evals/triggers.json`) | your machine, when a `description` changes | yes | a few minutes per skill |
| Behavior evals (`evals/<case>/`) | your machine, when a skill changes and before a release | yes | under a minute to ~30 min per case |

Evals that need an agent use the tokens of your own Claude account or API key.

## When to run

- **A change to `SKILL.md` or `references/` that can change behavior** (a new rule, a reworded step, a template change): run the behavior evals of that skill. Typos and wording that doesn't change instructions don't need a run.
- **A change to the `description`:** run that skill's trigger evals. The description decides when agents load the skill.
- **Before tagging a release:** run the behavior evals of every skill that changed since the last tag.

## What to run

Only the skill you changed. Each skill's `evals/README.md` lists its cases, their prerequisites and the command.

```bash
# behavior evals of one skill (add --case <name> to run one case)
claude plugin eval skills/<skill> --no-publish --scaffold --allow-tools Bash Write Edit --runs 1
```

- `--no-publish` keeps the HTML report on your machine. Without it, `claude plugin eval` publishes the report to claude.ai when your account supports it, and the report includes the files the run worked on. Some eval inputs can't be redistributed (the LunarPass app is a course package).
- `--scaffold` runs each case's `place-files.sh`. Those scripts copy fixtures or clone public repos at a fixed commit, so read them before the first run.
- Results go to `skills/<skill>/evals/results/`, which git ignores.
- When the target resolves as a plugin, `claude plugin eval` also runs a baseline without it (`--ablation with-without`). The with/without difference is the most convincing number to publish.

**Trigger evals** use the [skill-creator](https://github.com/anthropics/skills/tree/main/skills/skill-creator) format: a list of `{"query", "should_trigger"}`. Ask the skill-creator skill to run the trigger eval for `skills/<skill>` with `evals/triggers.json`, then record how many queries triggered correctly.

## Recording the result

Add a section at the top of `skills/<skill>/evals/RESULTS.md` with:
- date, exact model (e.g. `claude-opus-5-5`) and the skill's commit;
- a table of criteria passed per case, with a without-skill column when you have one;
- the failed criteria, word for word;
- for trigger evals: true positives, false positives and false negatives.

Commit `RESULTS.md` together with the skill change, and tick "Evals run locally and `evals/RESULTS.md` updated" in the pull request template. If the README quotes a number, update it to match.
