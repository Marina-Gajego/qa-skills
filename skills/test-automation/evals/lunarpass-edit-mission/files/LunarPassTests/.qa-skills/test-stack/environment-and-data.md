<!-- qa-skills:test-stack-environment-and-data v2 -->
# Environment, data and CI
Index: `../test-stack.md`

## Shared
### App under test
- Os testes acessam o app em `baseURL: 'http://localhost:3000'`, fixa no config (sem variável de ambiente) (`playwright.config.ts:30`). O bloco `webServer` está comentado — o Playwright **não** sobe o app; ele precisa estar rodando antes (`playwright.config.ts:84-89`; `README.md:71`).
- O produto (`product:`) é um **pacote acadêmico com a aplicação já compilada** (TanStack Start/Nitro em `app/server/`, assets em `app/public/`), sem código-fonte (`product:README.md:3-7`). Banco, autenticação e a função de pagamento ficam num projeto **Supabase remoto** do próprio aluno/QA (`product:README.md:20-27`).
- Como subir, do produto (comandos documentados, **not executed**):
  1. Primeira vez: `corepack enable` e `yarn install --immutable` (`product:README.md:33-36`; Yarn 4.18.0 via `packageManager`, `product:package.json:6`; Node `>=20.6.0`, `product:package.json:8`).
  2. `yarn setup` — wizard que vincula ao projeto Supabase, aplica as migrations e seeds (`supabase/migrations/`, `supabase/seeds/users.sql`, `supabase/seeds/missions.sql`), implanta a edge function `stripe-payment` e gera `app/config/supabase.json` (`product:README.md:40-53`, `product:package.json:11`).
  3. Dia a dia: `yarn start` (= `node start.mjs`) → `http://localhost:3000`; `PORT` muda a porta (`product:README.md:58-64`, `product:start.mjs:42-45`). Se mudar a porta, a `baseURL` dos testes não acompanha (é literal).
  4. Restaurar o banco ao estado inicial: `yarn setup --reset` (apaga reservas, usuários e alterações) (`product:README.md:84-94`).
- O banco que os testes acessam por `DATABASE_URL` é o Postgres desse mesmo projeto Supabase — inferido pelas tabelas usadas (`missions`, `reservations`, `tickets`, `support/db.ts:5-9`), que existem nas migrations do produto (`product:supabase/migrations/20260808130000_rename_domain_to_missions.sql:21-27`), e pelo `ssl: { rejectUnauthorized: false }` (`support/db.ts:19`). Qual host/porta exata ⚠️ UNCERTAIN (só o placeholder em `.env.example:2`).
- Restrições do banco que os testes exercitam: `price numeric(12, 2)` (`product:supabase/migrations/20260810120000_standardize_reservations_and_usd_prices.sql:30`), `check (price > 0)`, `check (return_date = departure_date + 7)` (`product:supabase/migrations/20260808120000_admin_portal_and_security.sql:35-37`), FK de `reservations` para `missions` com `on delete restrict` (`:71-73`) — por isso a limpeza apaga reservas/tickets antes da missão.

### Configuration and environments
- Um único `playwright.config.ts`, sem seleção de ambiente: não há perfis, `--project` por ambiente nem `BASE_URL`. Variáveis lidas de `.env` via `process.loadEnvFile()` (silencioso se o arquivo não existir) (`playwright.config.ts:4-6`).
- Comportamento em CI controlado só por `CI` (retries, workers, forbidOnly) (`playwright.config.ts:16-20`).

| Variable | Used in | Purpose | Required? |
|---|---|---|---|
| `DATABASE_URL` | `support/db.ts:11`, `.env.example:2` | conexão Postgres para preparar, limpar e consultar massa | sim — `support/db.ts:12-14` lança erro no import, e `support/fixtures.ts:8` importa `db.ts`, então **todos** os testes dependem dela |
| `CI` | `playwright.config.ts:16-20` | liga retries 2, workers 1 e `forbidOnly` | não |

Arquivos com segredo (só nomes): `.env` (existe localmente, gitignored, `.gitignore:11`); `playwright/.auth/user.json` (storage state gerado pelo setup, gitignored, `.gitignore:8`). `.env.example` é versionado com um placeholder. No produto, `app/config/supabase.json` guarda URL e publishable key do Supabase (`product:start.mjs:8`, `product:README.md:122-125`).

### CI
none found — sem `.github/workflows`, GitLab CI, Jenkinsfile ou similar; "Pipeline de CI com GitHub Actions" aparece como próximo passo (`README.md:87`). O config já tem ajustes para `CI` (`playwright.config.ts:16-20`).

## Suite: e2e
### Test data
- **Missões:** fábrica `validMission(overrides)` com ID aleatório `LP-XXXX` (Faker, 4 alfanuméricos maiúsculos) e valores fixos — base `aurora`, foguete `Startship`, partida `2028-01-20`, retorno `2028-01-27`, preço `5000.00` (`support/missionData.ts:20-30`). Nos testes ela é usada **pela fixture** `createMission(overrides)`, que registra cada missão gerada e, no teardown, chama `cleanMission(id)` para todas — inclusive quando o teste falha (`support/fixtures.ts:20-30`; `README.md:38`).
- **Pré-condição no banco:** `db.cleanAndInsertMission(mission)` apaga e insere a missão direto no Postgres (`support/db.ts:73-76`), usado para cenários de duplicidade (`tests/MissionControlNew.spec.ts:37-41`, `:223-227`). Como a missão veio de `createMission`, o teardown também a remove.
- **Limpeza:** `cleanMission(id)` apaga `reservations` e `tickets` por `missionId` em paralelo e depois `missions` (`support/db.ts:65-71`). ⚠️ UNCERTAIN se o paralelo funciona quando houver tickets ligados a reservas (FK `tickets.reservation_id`, `product:supabase/migrations/20260808130000_rename_domain_to_missions.sql:26`); hoje nenhum teste cria reservas.
- **Missões criadas pela UI com ID alterado** (minúsculas → o app grava em maiúsculas) são limpas porque o ID da fábrica já é maiúsculo (`tests/MissionControlNew.spec.ts:199-219`). Missões com ID inválido (`'MG-12345'`) não são gravadas, logo não precisam de limpeza (`tests/MissionControlNew.spec.ts:87`, `:99`).
- **Usuários:** `support/usersData.ts` — `validUser()` (conta de demonstração do Mission Control, credencial literal no arquivo), `invalidEmail()`, `invalidPassword()`, `invalidUser()` com Faker (`support/usersData.ts:8-36`). Não há criação/limpeza de usuários; a conta vem do seed do produto (`product:supabase/seeds/users.sql`).
- **Dados do produto:** seeds com missões e usuários aplicados pelo wizard (`product:supabase/seeds/missions.sql`, `product:supabase/seeds/users.sql`); os testes do Mission Control não dependem das missões do seed. Os casos de teste do Storefront registram a massa observada no ambiente (`docs/casos-de-teste/RF01-busca-missoes-por-base-lunar.md:31-35`).
- Sem fixtures JSON, builders ou chamadas de API para setup.

### Authentication
- Login pela UI **uma vez** no projeto `setup`: `tests/auth.setup.ts:5-9` chama `loginPage.loginAsDefaultUser()`, espera o botão `Sair` (até 30 s) e grava o storage state em `playwright/.auth/user.json`; o projeto `chromium` o carrega e depende de `setup` (`playwright.config.ts:39-51`).
- Credenciais: a conta de demonstração do Mission Control está **hardcoded em dois lugares** — `pages/missionControlLogin.page.ts:30` e `support/usersData.ts:10-11`; não vêm de variável de ambiente. O próprio produto documenta essa conta como pública do material da disciplina (`product:README.md:70-76`). Valores não copiados aqui.
- Para rodar deslogado (testes de login): `test.use({ storageState: { cookies: [], origins: [] } })` (`tests/MissionControlLogin.spec.ts:4`).
- O storefront (`/`, `/missions`, `/booking/$missionId`) não exige login de viajante — ⚠️ UNCERTAIN, inferido de não haver tela de login de viajante entre as rotas (`product:app/server/_ssr/router-Dy8lhkPw.mjs`); ainda não há testes de storefront.
