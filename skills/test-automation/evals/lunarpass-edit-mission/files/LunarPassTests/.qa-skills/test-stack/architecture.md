<!-- qa-skills:test-stack-architecture v2 -->
# Architecture
Index: `../test-stack.md`

## Suite: e2e

### Pattern
Page Object Model sem classe base, com componentes compostos (`Navbar`, `Toast`) e page objects entregues aos testes por **fixtures customizadas** do Playwright (`support/fixtures.ts:19-46`). Dados vêm de fábricas Faker em módulos funcionais (`support/missionData.ts`, `support/usersData.ts`) e o banco é acessado por um módulo de funções Kysely (`support/db.ts`), usado tanto para setup/limpeza quanto para asserts no banco. A arquitetura está descrita como decisão do projeto em `README.md:37-41`.

### Layers
| Layer | Files | Responsibility | Depends on | Evidence |
|---|---|---|---|---|
| Specs | 2 specs + 1 setup | cenários com `test.step`; asserts de UI (`expect` em locators expostos) e de banco (`db.selectMission`) | fixtures, `support/db`, `support/usersData` | `tests/` |
| Fixtures | 1 (`support/fixtures.ts`) | estende `test` com 5 page objects/componentes + `createMission` (fábrica com limpeza automática no teardown); reexporta `expect` | page objects, `missionData`, `db.cleanMission` | `support/fixtures.ts:10-48` |
| Page objects | 3 (`*.page.ts`) | locators `readonly` criados no construtor + métodos de ação/navegação | componentes, `@playwright/test` | `pages/` |
| Components | 2 (`navbar.ts`, `toast.ts`) | widgets compartilhados (botão `Sair`, mensagem do toast) | `@playwright/test` | `pages/componentes/` |
| Support: dados | 2 (`missionData.ts`, `usersData.ts`) | interfaces (`Mission`, `Reservation`, `Ticket`, `User`) + funções fábrica com `overrides: Partial<T>` | `@faker-js/faker` | `support/missionData.ts:3-30`, `support/usersData.ts:3-36` |
| Support: banco | 1 (`db.ts`) | instância única `db` (Kysely + `CamelCasePlugin`) e funções `insert/delete/select/clean*` | `pg`, `kysely`, interfaces de `missionData` | `support/db.ts:5-76` |

```
spec ──importa test/expect──▶ support/fixtures ──new──▶ PageObject ──compõe──▶ Navbar
  │                                  │                     (NewMissionPage.gotoNewMission ──new──▶ MissionControlPage)
  │                                  ├── createMission ──▶ missionData.validMission
  │                                  └── teardown ───────▶ db.cleanMission
  ├──importa * as db──────────────▶ support/db (selectMission, cleanAndInsertMission)
  └──importa * as usersData───────▶ support/usersData (só a spec de login)
auth.setup.ts ──▶ loginPage.loginAsDefaultUser ──▶ playwright/.auth/user.json ──▶ projeto chromium (storageState)
```

### How a test flows
Teste: `Cadastrar uma missão com sucesso` (`tests/MissionControlNew.spec.ts:9-34`).
1. Antes do projeto `chromium`, o projeto `setup` roda `tests/auth.setup.ts:5-9`: `loginPage.loginAsDefaultUser()` (`pages/missionControlLogin.page.ts:28-31`) faz login e grava o storage state em `playwright/.auth/user.json`; o `chromium` o reutiliza (`playwright.config.ts:39-51`).
2. A spec importa `test`/`expect` de `../support/fixtures` (`tests/MissionControlNew.spec.ts:1`) e o módulo de banco como `db` (`:2`).
3. `beforeEach` recebe a fixture `newMissionPage` (`support/fixtures.ts:37-39`, `new NewMissionPage(page)`) e chama `gotoNewMission()` → `page.goto('/mission-control')` + `new MissionControlPage(this.page).newMissionLink.click()` (`pages/missionControlNew.page.ts:62-66`); confere o título com `expect(page).toHaveTitle(...)` (`tests/MissionControlNew.spec.ts:4-7`).
4. Passo "Gerar massa de dados": `createMission()` (`support/fixtures.ts:20-26`) chama `validMission(overrides)` (`support/missionData.ts:20-30`) e guarda a missão para limpeza.
5. Passo "Preencher o formulário": `newMissionPage.fillMissionData(id, baseId, rocket, departureDate, price)` (`pages/missionControlNew.page.ts:38-44`) → `fill`/`selectOption` nos locators.
6. Assert de UI no locator exposto: `expect(newMissionPage.returnDateValue).toHaveText('27 de jan. de 2028')` (`tests/MissionControlNew.spec.ts:19`; locator `getByTestId('mission-form-return-date')` em `pages/missionControlNew.page.ts:25`).
7. Ação direta no locator: `newMissionPage.saveButton.click()` (`tests/MissionControlNew.spec.ts:23`) — o método `saveMission()` existe mas não é usado.
8. Assert do toast: `expect(toast.message).toContainText(...)` (`tests/MissionControlNew.spec.ts:27`; `getByRole('listitem')` em `pages/componentes/toast.ts:9`).
9. Assert no banco: `db.selectMission(mission.id)` (`support/db.ts:57-63`) + `expect(missions).toHaveLength(1)` (`tests/MissionControlNew.spec.ts:31-32`).
10. Teardown da fixture: `cleanMission(mission.id)` para cada missão criada (`support/fixtures.ts:27-29`) → apaga `reservations` e `tickets` em paralelo e depois `missions` (`support/db.ts:65-71`), mesmo se o teste falhar.

### Object creation and state
- Page objects e componentes: **sempre por fixture** nas specs (observed 3/3 test files; 0 `new` em `tests/`). Escopo por teste (fixtures de teste padrão, sem `{ scope: 'worker' }`) — `support/fixtures.ts:31-45`.
- Dentro dos page objects, composição com `new`: `this.navbar = new Navbar(page)` (`pages/missionControl.page.ts:12`, `pages/missionControlNew.page.ts:21`) e `new MissionControlPage(this.page)` dentro de um método (`pages/missionControlNew.page.ts:64`).
- Banco: singleton de módulo `export const db = new Kysely<Database>(...)` criado ao importar `support/db.ts`, que lança erro se `DATABASE_URL` faltar (`support/db.ts:11-27`). Como `support/fixtures.ts:8` importa `db.ts`, **todo teste** (inclusive login) precisa de `DATABASE_URL`.
- Estado compartilhado: só a lista `created` dentro da fixture `createMission` (`support/fixtures.ts:21`) e o storage state em arquivo. Sem World/contexto global.
- Era anterior: a primeira spec de login criava os page objects com `new` em `beforeEach` e variáveis `let` de módulo (commit `fc8e9da`); a migração para fixtures veio em `996e113` "add E2E suite for new mission registration". A fixture `createMission` substituiu chamadas diretas a `validMission` em `89ca5ed` (antes: 4 usos de `validMission` na spec).

### OOP assessment
| Principle | How it shows up | Consistency | Evidence |
|---|---|---|---|
| Encapsulation | locators são campos `public readonly` criados no construtor; specs não usam locator cru (`page.getBy*`/`page.locator` em specs: 0) mas acessam locators dos page objects para asserts (aceito como estilo) e também para **ações** (`saveButton.click()` 15 vezes) | 5/5 classes com o mesmo formato; 0/3 test files com locator cru | `pages/*.ts`, `tests/MissionControlNew.spec.ts:23` |
| Inheritance | nenhuma: não há `BasePage`, nenhuma classe usa `extends`; cada classe repete `readonly page: Page` + `constructor(page: Page)` | 0/5 classes com base | `pages/` |
| Composition | `Navbar` composto em 2 páginas; `Navbar` e `Toast` também expostos como fixtures próprias; `NewMissionPage` instancia `MissionControlPage` para navegar | observed 2/3 páginas compõem `Navbar` | `pages/missionControl.page.ts:12`, `pages/missionControlNew.page.ts:21`, `pages/missionControlNew.page.ts:64` |
| Abstraction | métodos de negócio (`login`, `fillMissionData`, `gotoNewMission`, `loginAsDefaultUser`) usados pelas specs; mas há métodos que as specs ignoram: `saveMission()` 0 usos (specs clicam `saveButton` 15/16 vezes), `goBack()` 0, `selectLunarBase()` 0, `Navbar.logout()` 0; fixture `missionControlPage` 0 usos | métodos chamados: 7/11 | `pages/missionControlNew.page.ts:34-60`, `pages/componentes/navbar.ts:12` |
| Responsibility split | asserts só nas specs (0 `expect` em `pages/`; `missionControlNew.page.ts:1` importa `expect` sem usar); dados em fábricas, banco em `support/db.ts`; credencial padrão duplicada no page object (`missionControlLogin.page.ts:30`) e na fábrica (`usersData.ts:10-11`) | asserts em specs 3/3 arquivos | `pages/`, `support/` |

**Verdict:** mostly consistent with deviations — 5/5 classes com o mesmo formato (construtor com `page`, locators `readonly`), 3/3 test files recebem page objects por fixture, 0 locators crus em specs e `test.step` em 26/26 testes das 2 specs; os desvios são localizados (métodos não usados, ações direto no locator, credencial duplicada, estilo de código variável).

### Deviations
- `tests/MissionControlNew.spec.ts:23` (e mais 14 linhas) — `newMissionPage.saveButton.click()` em vez de `saveMission()` (`pages/missionControlNew.page.ts:50-52`, 0 usos em toda a história). É o padrão **dominante** nas specs, não um caso isolado ❓.
- `pages/missionControlLogin.page.ts:28-31` — `loginAsDefaultUser()` traz a credencial literal, duplicando `support/usersData.ts:10-11`; usado só pelo setup (`tests/auth.setup.ts:6`).
- `pages/missionControlNew.page.ts:62-66` — `gotoNewMission()` navega via outra página criada com `new` dentro do método, em vez de `goto('/mission-control/new')`.
- `pages/missionControlNew.page.ts:34-36`, `:58-60`, `pages/componentes/navbar.ts:12-14` — métodos sem uso (`selectLunarBase`, `goBack`, `logout`); `support/fixtures.ts:34-36` — fixture `missionControlPage` sem uso em specs.
- `pages/missionControlLogin.page.ts:15` e `pages/missionControlNew.page.ts:31` — mesmo locator `getByRole('alert')` declarado em 2 classes (não há componente de alerta).
- `pages/componentes/navbar.ts` (2 espaços) e `pages/componentes/toast.ts` (aspas duplas, sem `;`) — estilo diferente dos demais arquivos (ver `conventions.md`).
- `tests/MissionControlLogin.spec.ts:79` — variável `user` criada e não usada.

### Assessment notes (opinion, not rules)
- A falta de classe base é razoável para 5 classes; o custo aparece na repetição de `readonly page` e do locator `alert`.
- Métodos não usados (`saveMission`) contra ações diretas nos locators deixam duas formas de fazer a mesma coisa — um gerador pode escolher qualquer uma; por isso as regras seguem o que as specs fazem hoje e a dúvida virou pergunta.
- `cleanMission` apaga `reservations` e `tickets` em paralelo (`support/db.ts:66-69`), mas `tickets.reservation_id` referencia `reservations` (`product:supabase/migrations/20260808130000_rename_domain_to_missions.sql:26`); hoje nenhum teste cria reservas, então o risco não aparece.
- Como `db.ts` falha no import sem `DATABASE_URL`, nem os testes de login rodam sem banco.
