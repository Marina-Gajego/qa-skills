<!-- qa-skills:test-stack-conventions v2 -->
# Conventions and rules
Index: `../test-stack.md`

## Shared
### Project rules
Fontes de regras escritas: `README.md` (seção "Arquitetura dos testes") e os arquivos de IA escritos para este repo (`.claude/skills/navegacao-playwright-mcp/SKILL.md`, `.claude/agents/navegador-playwright-mcp.md`). Não há CONTRIBUTING, PR template, lint ou formatter.

| Rule | Source | Followed by the code? |
|---|---|---|
| Page Object Model com locators acessíveis (`getByRole`, `getByLabel`) em vez de seletores CSS | (written: `README.md:37`) | yes (observed 16/17 locators `getByRole`/`getByLabel`, 1 `getByTestId`, 0 CSS/XPath) |
| Os testes recebem os Page Objects prontos por fixtures; `createMission` remove do banco o que o teste criou, mesmo se falhar | (written: `README.md:38`) | yes (observed 3/3 test files com fixtures; `createMission` em 16/18 testes de missão — os 2 restantes não salvam nada) |
| Login uma vez só: projeto `setup` salva o `storageState` reutilizado pelos demais | (written: `README.md:39`) | yes — `playwright.config.ts:39-51`; a spec de login zera o estado de propósito (`tests/MissionControlLogin.spec.ts:4`) |
| Validação em duas camadas: interface + banco | (written: `README.md:40`) | yes para cadastro (observed 16/16 testes de missão que acionam salvar têm passo "Validar no banco"); login não valida banco |
| `test.step` em cada etapa | (written: `README.md:41`; `.claude/skills/navegacao-playwright-mcp/SKILL.md:55`) | yes (observed 26/26 testes nas specs; o setup não usa) |
| Page Objects com "locators tipados no construtor, métodos de ação como `fillMissionData`, `saveMission`" — referência `pages/missionControlNew.page.ts` | (written: `.claude/skills/navegacao-playwright-mcp/SKILL.md:52-54`) | partly — locators no construtor 5/5; mas `saveMission()` tem 0 usos, as specs clicam `saveButton` 15/16 vezes |
| Specs em `tests/`, com fixtures de `support/fixtures.ts`, seguindo o padrão de `tests/MissionControlLogin.spec.ts` | (written: `.claude/skills/navegacao-playwright-mcp/SKILL.md:55-56`) | yes |
| Confirmar o comportamento real do app (seletores por `browser_snapshot`, mensagens literais) via Playwright MCP antes de criar Page Objects/specs; não supor | (written: `.claude/skills/navegacao-playwright-mcp/SKILL.md:15-24`, `.claude/agents/navegador-playwright-mcp.md:3`) | não verificável no código |
| Dados de teste no estilo de `support/missionData.ts` / `support/usersData.ts`; nunca dados reais | (written: `.claude/skills/navegacao-playwright-mcp/SKILL.md:64-66`) | yes |
| Não navegar fora do localhost/baseURL | (written: `.claude/agents/navegador-playwright-mcp.md:21`) | yes — todas as navegações são relativas (`pages/*.page.ts`) |

### Commit and branch conventions
none found como regra (sem commitlint/husky). Observado no `git log`: 3 commits antigos em Conventional Commits em inglês (`fc8e9da "test: add login test suite…"`, `2749712 "chore: …"`, `bca664f "merge: …"`), depois texto livre em inglês (`996e113`) e em português (`8b0016a`, `89ca5ed`, `e7b1702`). Trabalho chega por PR a partir de branches por funcionalidade (`LoginPage`, `MissionControlNew`, `adt-1`; merges `52d3045`, `9c173ca`, `4cc80a1`).

## Suite: e2e
### Naming
- **Specs:** `<Área><Tela>.spec.ts` em PascalCase (observed 2/2: `MissionControlLogin.spec.ts`, `MissionControlNew.spec.ts`); setup: `auth.setup.ts` (casa com `testMatch: /.*\.setup\.ts/`, `playwright.config.ts:41`).
- **Page objects:** arquivo camelCase `<área><Tela>.page.ts` (observed 3/3: `missionControl.page.ts`, `missionControlLogin.page.ts`, `missionControlNew.page.ts`); classe PascalCase com sufixo `Page` (3/3: `MissionControlPage`, `MissionControlLoginPage`, `NewMissionPage` — esta inverte a ordem em relação ao arquivo).
- **Componentes:** `pages/componentes/<nome>.ts` em minúsculas, sem `.page` (2/2: `navbar.ts`, `toast.ts`); classe `Navbar`, `Toast`. Pasta em português.
- **Locators:** camelCase em inglês com sufixo do tipo de elemento: `…Input` 6, `…Button` 4, `…Link` 1, `…Select` 1, `…Value` 1; nomes sem sufixo para `alert` (2), `title`, `message` (`pages/`).
- **Métodos:** camelCase, verbo em inglês: `goto<Tela>` (`gotoLoginMissionControl`, `gotoNewMission`), `login`, `fill<Coisa>`, `save<Coisa>`, `select<Coisa>`, `goBack`, `logout` (`pages/`).
- **Fixtures:** camelCase da instância — `loginPage` (não `missionControlLoginPage`), `missionControlPage`, `newMissionPage`, `navbar`, `toast`; fábrica `createMission` (`support/fixtures.ts:10-17`).
- **Dados:** `support/<entidade>Data.ts`; funções `valid<Entidade>(overrides)` e `invalid<Campo>(overrides)`; interfaces PascalCase (`Mission`, `User`) (`support/missionData.ts`, `support/usersData.ts`).
- **Banco:** `insert<Entidade>`, `delete<Entidade>`, `select<Entidade>`, `clean<Entidade>`, `cleanAndInsert<Entidade>` (`support/db.ts:29-76`).
- **Idioma:** identificadores em inglês; títulos, steps, comentários e mensagens de erro do código de suporte em pt-BR (`support/db.ts:13`).
- **IDs de missão nos dados:** `'LP-' + 4 alfanuméricos maiúsculos` via Faker (`support/missionData.ts:22`), compatível com a validação do produto `/^LP-[A-Z0-9]{4,}$/` (`product:app/server/_ssr/router-Dy8lhkPw.mjs`, código compilado).

### Selectors, requests and assertions
- **Locators:** só dentro de page objects/componentes, criados no construtor. Prioridade observada: `getByRole(role, { name: '<texto visível>' })` 15/17; `getByLabel('Base lunar')` para o `<select>` 1/17 (`pages/missionControlNew.page.ts:24`); `getByTestId('mission-form-return-date')` 1/17 para um valor sem nome acessível (`pages/missionControlNew.page.ts:25`). Atributo de test id: o padrão do Playwright (`data-testid`, sem `testIdAttribute` no config). 0 CSS, 0 XPath, 0 `page.locator`. Specs não criam locators (0 `page.getBy*` em `tests/`).
- **Uso de locators nas specs:** asserts direto em locators expostos (`loginPage.alert`, `newMissionPage.alert`, `toast.message`, `newMissionPage.returnDateValue`, `navbar.logoutButton`) e uma ação direta: `newMissionPage.saveButton.click()` (15 vezes).
- **Asserts:** `toHaveText` 20 (mensagens de erro exatas no `alert` e data de retorno), `toContainText` 5 (mensagem de sucesso do toast), `toHaveLength` 16 (linhas no banco: `1` cadastrou, `0` não cadastrou), `toBeVisible` 2 (botão `Sair` como prova de login), `toHaveTitle` 2 (título da página no `beforeEach`), `not.toHaveText` 1. Mensagens esperadas escritas literais no teste, sem constantes (`tests/MissionControlNew.spec.ts:27`, `:49`). Sem matchers customizados nem soft assertions.
- **Banco:** consulta via `db.selectMission(id)` (Kysely, nomes camelCase convertidos pelo `CamelCasePlugin`, `support/db.ts:26`) e assert do tamanho do array (`tests/MissionControlNew.spec.ts:31-32`).
- API: n/a — não há testes de API (`README.md:88` lista como próximo passo).

### Waits, timeouts and retries
- Nenhuma espera fixa (0 `waitForTimeout`), nenhum `waitFor*` explícito: só auto-wait de ações e `expect`.
- Timeouts globais: teste 60 s, `expect` 10 s, justificados no comentário "o ambiente de dev compila rotas sob demanda e fica lento" (`playwright.config.ts:23-26`).
- Timeouts pontuais no `expect`: `{ timeout: 15000 }` (`tests/MissionControlLogin.spec.ts:18`), `{ timeout: 30_000 }` (`tests/auth.setup.ts:7`), `{ timeout: 3_000 }` em asserção negativa (`tests/MissionControlNew.spec.ts:412`).
- Retries: 2 em CI, 0 local; trace na primeira repetição (`playwright.config.ts:18`, `:33`).

### Hooks and test structure
- Um arquivo por tela; testes no nível do arquivo, sem `describe` (observed 2/2 specs).
- `test.beforeEach` navega pela página do page object e confere `toHaveTitle` (observed 2/2 specs: `tests/MissionControlLogin.spec.ts:6-9`, `tests/MissionControlNew.spec.ts:4-7`).
- Sem `afterEach`/`afterAll`: a limpeza fica no teardown da fixture `createMission` (`support/fixtures.ts:27-29`).
- Estado deslogado: `test.use({ storageState: { cookies: [], origins: [] } })` no topo da spec (`tests/MissionControlLogin.spec.ts:4`).
- `test.step` em todo teste das specs; o primeiro step que gera dados **retorna** a massa: `const mission = await test.step('Gerar massa de dados …', async () => { return createMission(); })` (observed 16/16 testes que usam `createMission`).

### Tags and grouping
none found — sem tags `@…`, sem `describe`, sem `grep` no config. O agrupamento é por arquivo e por projeto (`setup`, `chromium`).

### Known defects, skips and flaky tests
Defeitos conhecidos vêm das sessões exploratórias e são marcados com um comentário em bloco acima do teste: `// DEFEITO (sessão exploratória DD/MM/AAAA): <descrição>` + uma linha dizendo o que fazer quando for corrigido. Duas variantes:
1. **`test.fail`** quando o teste afirma o comportamento correto: `test.fail(true, 'Defeito conhecido: sessão exploratória de 05/10/2026 — <descrição> (RF-04)')` na primeira linha do teste (`tests/MissionControlNew.spec.ts:401-405`).
2. **Assert do comportamento atual** (com o defeito), com o comentário "ajustar a mensagem esperada quando o defeito for corrigido" (`tests/MissionControlNew.spec.ts:173-190`, espera `'numeric field overflow'`).
Qual variante usar em novos casos ⚠️ UNCERTAIN ❓. Nenhum `test.skip`, `test.fixme`, `test.only` ou pasta de quarentena.

### Code style
Sem formatter; contagens nos 13 arquivos `.ts`:
- Indentação: 4 espaços em 12/13 arquivos; `pages/componentes/navbar.ts` usa 2 (o config também usa 2).
- Aspas simples em 12/13; `pages/componentes/toast.ts` usa duplas.
- Ponto e vírgula nos statements na maioria; faltam em `pages/missionControlLogin.page.ts:8`, `:14-15`, `pages/missionControlNew.page.ts:31`, `pages/componentes/toast.ts`, cadeias Kysely em `support/db.ts`. Fechamento de `test.step`/`test`: `})` sem `;` em `MissionControlNew.spec.ts` (102/102), misto em `MissionControlLogin.spec.ts` (`});` 16, `})` 9).
- Imports relativos (`'../support/fixtures'`), named imports (`{ Page, Locator }`) e namespace imports para módulos de suporte (`import * as db`, `import * as usersData`); sem aliases de caminho.
- `async`/`await` sempre; separador numérico misto (`60_000`, `30_000`, `3_000` vs `15000`).

### Rules for new tests
- Importe `test` e `expect` de `'../support/fixtures'`, nunca de `@playwright/test` (observed 3/3 test files, `tests/MissionControlNew.spec.ts:1`).
- Receba page objects e componentes como fixtures no parâmetro do teste; nunca use `new` na spec. Página nova → registre no tipo `Fixtures` e no `base.extend` de `support/fixtures.ts` (observed 3/3 test files, 0 `new` em `tests/`; written: `README.md:38`).
- Declare locators só no page object, como `readonly` atribuídos no construtor, com `getByRole(role, { name })` primeiro, `getByLabel` para `select`, `getByTestId` só sem nome acessível; nada de CSS/XPath (observed 15/17 `getByRole`; written: `README.md:37`).
- Escreva título e steps em pt-BR; em specs de cadastro use `Deve …` / `Não deve …` (observed 17/18 em `tests/MissionControlNew.spec.ts`); em specs de login siga `Login <condição> não deve logar` (observed 7/8) ❓.
- Envolva cada etapa em `test.step('<Verbo no infinitivo> …')` — Gerar massa → Preencher → Salvar → Validar mensagem → Validar no banco (observed 26/26 testes; written: `README.md:41`).
- Gere missões com a fixture `createMission(overrides)` dentro do primeiro step e retorne-a; não chame `validMission` direto nem escreva IDs fixos, exceto o ID inválido que é o objeto do teste (observed 16/16 testes que criam missão, `tests/MissionControlNew.spec.ts:10-12`).
- Para dado pré-existente, faça `db.cleanAndInsertMission(createMission())` dentro do step de massa (observed 2/2, `tests/MissionControlNew.spec.ts:37-41`).
- Após salvar (ou tentar salvar), valide também no banco: `db.selectMission(id)` + `toHaveLength(1)` ou `toHaveLength(0)` (observed 16/16; written: `README.md:40`).
- Valide mensagens com o texto literal: erro → `expect(<page>.alert).toHaveText('<msg>')`; sucesso → `expect(toast.message).toContainText('<msg>')` (observed 20 `toHaveText` / 5 `toContainText`).
- Para salvar o formulário de missão, siga as specs: `await newMissionPage.saveButton.click()` (observed 15/16; o método `saveMission()` existe e não é usado) ❓.
- Navegue no `test.beforeEach` com o método `goto…` do page object e confira `expect(page).toHaveTitle('<título>')` (observed 2/2 specs).
- Parametrize com `for (const … of [...])` em volta de `test()` e título em template string (observed 2/2, `tests/MissionControlNew.spec.ts:313-336`).
- Sem esperas fixas; se precisar, passe `{ timeout }` no `expect` (observed 0 `waitForTimeout`).
- Teste que precisa estar deslogado: `test.use({ storageState: { cookies: [], origins: [] } })` no topo da spec (observed 1/1, `tests/MissionControlLogin.spec.ts:4`).
- Defeito conhecido: comentário `// DEFEITO (sessão exploratória DD/MM/AAAA): …` acima do teste + `test.fail(true, 'Defeito conhecido: …')` (observed 1/2; a outra variante assere o comportamento atual) ❓.
- Estilo: 4 espaços, aspas simples, `;` nos statements (observed 12/13 arquivos).
