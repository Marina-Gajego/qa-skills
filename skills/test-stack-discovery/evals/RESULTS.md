# test-stack-discovery — eval results

Results of this skill's evals. The behavior cases (see [README.md](README.md)) haven't been run with a judge yet; the README's note on tokens (Opus vs Sonnet) comes from earlier manual runs whose numbers weren't saved.

## Trigger eval — 2026-12-14 (skill 1.1.0)

Same setup as the 2026-12-10 trigger eval below, with the 1.1.0 description, which adds Portuguese requests to analyze a test repository ("analisa meu repositório de testes") and to check whether it follows POM/OOP. Claude Code 2.1.341. Skill: the commit that adds this section.

| Correct | Should trigger and did | Should trigger, didn't | Shouldn't, did | Shouldn't, didn't |
|---|---|---|---|---|
| **20/20** | 10/10 | 0 | 0 | 10/10 |

Both requests that failed before now trigger the skill.

## Trigger eval — 2026-12-10

Trigger evals check whether the `description` makes Claude load the skill for the right requests ([`triggers.json`](triggers.json): 10 that should trigger, 10 that shouldn't, including requests for the other skills here). Run with [`scripts/run_trigger_evals.py`](../../../scripts/run_trigger_evals.py): `claude-sonnet-5-5`, Claude Code 2.1.341, 3 runs per request (a request counts as triggered on at least 2 of 3), with the other four skills installed next to it. Skill at `a840550`.

| Correct | Should trigger and did | Should trigger, didn't | Shouldn't, did | Shouldn't, didn't |
|---|---|---|---|---|
| **18/20** | 8/10 | 2 | 0 | 10/10 |

Missed (0 of 3 runs):
- "analisa meu repositório de testes em ~/projetos/loja-tests e me explica a arquitetura, como organizam page objects, steps e fixtures"
- "quero saber se a nossa automação segue mesmo POM e OOP ou se tá tudo misturado, com exemplos de arquivo e linha"

## Updating this file

When a change to `SKILL.md` or `references/` can change behavior, run the evals of this skill locally (see [README.md](README.md)) and add a section on top with the date, model, skill commit, the table and the failed criteria. When the `description` changes, run `python3 scripts/run_trigger_evals.py test-stack-discovery`.
