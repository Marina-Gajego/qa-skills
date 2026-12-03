<!-- qa-skills:test-stack-stack v2 -->
# Stack and execution
Index: `../test-stack.md`

## Suite: e2e
Type: e2e UI · path: `tests/` (specs), `pages/` (page objects), `support/` (fixtures, dados, banco)

### Stack
| Item | Value | Evidence |
|---|---|---|
| Language | TypeScript, transpilado pelo próprio Playwright — não há `tsconfig.json` nem dependência `typescript`; versão da linguagem ⚠️ UNCERTAIN | `package.json:5-24`, `git ls-files` (sem tsconfig) |
| Runtime / toolchain | Node.js 20.12+ (só no README; nenhum `.nvmrc`, `engines` ou `.tool-versions`). O `process.loadEnvFile()` do config exige Node com essa API | `README.md:71`, `playwright.config.ts:5` |
| Package manager / build tool | Yarn classic (v1) — `yarn.lock` v1; os comandos do README usam `yarn` | `yarn.lock`, `README.md:74-81` |
| Test framework(s) | `@playwright/test` ^1.62.1 (locked 1.62.1; `playwright`/`playwright-core` 1.62.1) | `package.json:7`, `yarn.lock:75`, `yarn.lock:199-204` |
| Test runner | `playwright test` | `package.json:13` |
| Assertion library | `expect` do `@playwright/test`, reexportado por `support/fixtures.ts` | `support/fixtures.ts:48` |
| Other test libraries | `@faker-js/faker` ^10.6.0 (locked 10.6.0) — fábricas de dados; `kysely` ^0.29.5 (locked 0.29.5, declarado em `dependencies`, não em `devDependencies`) + `pg` ^8.23.0 (locked 8.23.0) + `@types/pg` ^8.23.1 — acesso ao Postgres para setup, limpeza e asserts no banco; `@types/node` ^26.2.0 | `package.json:6-10`, `package.json:23`, `support/db.ts:1-2` |
| Reporting | `html` (padrão `playwright-report/`, ignorado no git); trace `on-first-retry` | `playwright.config.ts:22`, `playwright.config.ts:33`, `.gitignore:5` |
| Lint / format | none found (sem eslint, prettier ou editorconfig) | `git ls-files` |
| Browsers / devices | só projeto `chromium` (`Desktop Chrome`), dependente do projeto `setup`; Firefox, WebKit, mobile e branded estão comentados | `playwright.config.ts:37-82` |
| Timeouts / paralelismo | `timeout: 60_000`, `expect.timeout: 10_000`, `fullyParallel: true`; em CI: `retries: 2`, `workers: 1`, `forbidOnly` | `playwright.config.ts:14-26` |
| Non-test dependencies | `@anthropic-ai/claude-code` ^2.1.228 e `9router` 0.5.50 (ferramentas de IA, scripts `go` e `router`); servidor MCP `@playwright/mcp@latest` em `.mcp.json` — não fazem parte da execução dos testes | `package.json:17-22`, `.mcp.json:3-6` |

### How to run
Commands come from the repo (scripts, README, CI, build files); they were **not executed**.

Pré-requisito: o app LunarPass rodando em `http://localhost:3000` (não há `webServer` ativo no config — ver `environment-and-data.md`) e `DATABASE_URL` preenchida no `.env`.

| Goal | Command | Evidence |
|---|---|---|
| Install | `yarn install` e depois `npx playwright install chromium`; `cp .env.example .env` e preencher `DATABASE_URL` | `README.md:74-77` |
| Run all | `yarn test` (= `playwright test`; roda `setup` antes do `chromium`) | `package.json:13`, `README.md:79` |
| Run one file / test | `yarn test tests/MissionControlNew.spec.ts` · `yarn test -g "Login com sucesso"` (standard Playwright CLI, not documented in repo) | `package.json:13` |
| Run by tag / group | n/a — nenhuma tag (`@...`) nem `describe` nos testes; filtrar por título com `-g` (standard Playwright CLI, not documented in repo) | `tests/*.ts` |
| Debug / headed / UI mode | `yarn test:ui` (`--ui`) · `yarn test:headed` (`--headed`) · `yarn test --debug` (standard Playwright CLI, not documented in repo) | `package.json:14-15`, `README.md:80` |
| Open report | `yarn report` (= `playwright show-report`) | `package.json:16`, `README.md:81` |

### Structure
```
LunarPassTests/
├── tests/                    # specs *.spec.ts + auth.setup.ts (3 arquivos) — novas specs vão aqui, nome <Área><Tela>.spec.ts
├── pages/                    # page objects *.page.ts (3) — novas páginas vão aqui
│   └── componentes/          # componentes compartilhados (navbar, toast) (2) — sem sufixo .page
├── support/                  # fixtures.ts (registro de fixtures), db.ts (Kysely), fábricas *Data.ts (4)
├── docs/                     # artefatos de QA: RFs, Gherkin do Storefront, casos de teste, sessões exploratórias — não são testes executáveis
├── playwright/.auth/         # storage state gerado pelo setup (gitignored)
├── playwright.config.ts      # config única (testDir ./tests, projetos setup + chromium)
└── .env / .env.example       # DATABASE_URL (.env é gitignored)
```
`.claude/` (agentes e skills de IA, 22 arquivos) e `node_modules` (symlink) ficaram fora das contagens. `docs/sessoes-exploratorias/2026-10-20-storefront-checkout/` existe no disco mas não está versionado (`git status`).
