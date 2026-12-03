<!-- qa-skills:test-stack-recipes v2 -->
# Recipes
Index: `../test-stack.md` · only artifacts this repo actually has.

Antes de qualquer receita: o time confirma seletores e mensagens literais navegando no app real via Playwright MCP (skill `navegacao-playwright-mcp` / agente `navegador-playwright-mcp`) em vez de supor (written: `.claude/skills/navegacao-playwright-mcp/SKILL.md:15-24`). Os textos `<placeholders>` abaixo devem vir dessa observação.

## Suite: e2e

### Recipe: new test in an existing file
**When:** um novo cenário para uma tela que já tem spec (hoje: login ou nova missão do Mission Control).
**Copy from:** `tests/MissionControlNew.spec.ts:104-125` (negativo) e `tests/MissionControlNew.spec.ts:267-288` (positivo)

1. Abra a spec da tela (`tests/MissionControlNew.spec.ts` ou `tests/MissionControlLogin.spec.ts`); acrescente o `test(...)` no nível do arquivo, depois dos existentes — não há `describe`. O `beforeEach` já navega e confere o título.
2. Peça as fixtures no parâmetro: `newMissionPage`, `toast` (só se validar sucesso), `createMission`.
3. Se o cenário precisar de um método/locator que não existe, acrescente-o ao page object (Recipe: new page object, passo 2).
4. Se o cenário for um defeito conhecido, siga "Recipe: test for a known defect".

```ts
test('Não deve cadastrar uma missão <condição>', async ({ newMissionPage, createMission }) => {
    const mission = await test.step('Gerar massa de dados <descrição da massa>', async () => {
        return createMission({ <campo>: <valor> });
    })

    await test.step('Preencher o formulário da missão', async () => {
        await newMissionPage.fillMissionData(mission.id, mission.baseId, mission.rocket, mission.departureDate, mission.price);
    })

    await test.step('Salvar missão', async () => {
        await newMissionPage.saveButton.click();
    })

    await test.step('Validar a mensagem de erro', async () => {
        await expect(newMissionPage.alert).toHaveText('<mensagem literal observada>');
    })

    await test.step('Validar que a missão não foi inserida no banco de dados', async () => {
        const missions = await db.selectMission(mission.id);
        expect(missions).toHaveLength(0);
    })
})
```
Derived from: `tests/MissionControlNew.spec.ts:104-125`, `:290-311`. Variante positiva: troque os dois últimos steps por `expect(toast.message).toContainText('A nova missão foi adicionada ao catálogo e já está disponível para reservas.')` e `toHaveLength(1)`, e adicione `toast` às fixtures (`tests/MissionControlNew.spec.ts:267-288`). Variante "já existe no banco": no step de massa, `const existingMission = createMission(); await db.cleanAndInsertMission(existingMission); return existingMission;` (`tests/MissionControlNew.spec.ts:36-56`).

Variante parametrizada (vários valores, mesmo fluxo):
```ts
for (const <campo> of [<valor1>, <valor2>]) {
    test(`Não deve cadastrar uma missão com o <campo> ${<campo>}`, async ({ newMissionPage, createMission }) => {
        const mission = await test.step(`Gerar massa de dados com o <campo> ${<campo>}`, async () => {
            return createMission({ <campo> });
        })
        // … mesmos steps do esqueleto acima
    })
}
```
Derived from: `tests/MissionControlNew.spec.ts:313-336` (ou array de objetos com `scenario` no título, `:361-376`).

**Checklist:** título pt-BR `Deve …`/`Não deve …` · toda etapa em `test.step` com verbo no infinitivo · massa via `createMission` (limpeza automática) · mensagem esperada literal · validação no banco com `db.selectMission` · nenhum locator criado na spec.

### Recipe: new test file
**When:** uma tela/fluxo sem spec (ex.: lista ou edição do Mission Control, Storefront).
**Copy from:** `tests/MissionControlNew.spec.ts:1-34`; para tela deslogada, `tests/MissionControlLogin.spec.ts:1-20`

1. Se a tela não tem page object, faça antes "Recipe: new page object" e "Recipe: new fixture".
2. Crie `tests/<Área><Tela>.spec.ts` em PascalCase (observed 2/2: `MissionControlLogin.spec.ts`, `MissionControlNew.spec.ts`). Ele cai em `testDir: './tests'` e roda no projeto `chromium`, já autenticado pelo `setup` (`playwright.config.ts:12`, `:44-51`).
3. Importe `test`/`expect` de `../support/fixtures`; importe `* as db from '../support/db'` se validar no banco, `* as usersData from '../support/usersData'` se usar usuários.
4. Escreva o `test.beforeEach` que navega pelo método `goto…` do page object e confere `toHaveTitle`.
5. Tela que exige estar deslogado: `test.use({ storageState: { cookies: [], origins: [] } })` logo após os imports.

```ts
import { test, expect } from '../support/fixtures';
import * as db from '../support/db';

test.beforeEach(async ({ <telaPage>, page }) => {
    await <telaPage>.goto<Tela>();
    await expect(page).toHaveTitle('<título da página>');
})

test('Deve <resultado> <condição>', async ({ <telaPage>, toast, createMission }) => {
    const mission = await test.step('Gerar massa de dados válida para <contexto>', async () => {
        return createMission();
    })

    await test.step('<Ação no infinitivo>', async () => {
        await <telaPage>.<metodoDeAcao>(<args>);
    })

    await test.step('Validar <resultado na interface>', async () => {
        await expect(toast.message).toContainText('<mensagem literal>');
    })

    await test.step('Validar no banco de dados <resultado no banco>', async () => {
        const missions = await db.selectMission(mission.id);
        expect(missions).toHaveLength(1);
    })
})
```
Derived from: `tests/MissionControlNew.spec.ts:1-34`, `tests/MissionControlLogin.spec.ts:1-9`.

**Checklist:** nome `<Área><Tela>.spec.ts` · imports de `../support/fixtures` · `beforeEach` com `goto…` + `toHaveTitle` · sem `describe` nem tags · dados criados pela fixture.

### Recipe: new page object
**When:** uma tela nova do app (ex.: `/mission-control` lista, `/mission-control/$missionId/edit`, `/missions`, `/booking/$missionId`).
**Copy from:** `pages/missionControlNew.page.ts:1-67` (página com formulário) ou `pages/missionControlLogin.page.ts:1-32` (página com `goto` próprio)

1. Crie `pages/<área><Tela>.page.ts` (camelCase + `.page.ts`, observed 3/3) com a classe `<Nome>Page` (sufixo `Page`, observed 3/3).
2. Declare cada elemento como `readonly <nome><Tipo>: Locator` (`…Input`, `…Button`, `…Link`, `…Select`) e atribua no construtor com `getByRole(role, { name: '<nome acessível>' })`; `getByLabel` para `select`; `getByTestId` só quando não houver nome acessível. Mensagem de erro: `alert = page.getByRole('alert')`.
3. Componha componentes compartilhados com `new` no construtor (`this.navbar = new Navbar(page)`).
4. Crie métodos de ação em inglês, camelCase, com verbo (`goto<Tela>`, `fill<Coisa>`, `save<Coisa>`); sem `expect` dentro do page object.
5. Registre a página como fixture (Recipe: new fixture).

```ts
import { Page, Locator } from '@playwright/test';
import { Navbar } from './componentes/navbar';

export class <Nome>Page {
    readonly page: Page;
    readonly navbar: Navbar;
    readonly <campo>Input: Locator;
    readonly <acao>Button: Locator;
    readonly alert: Locator;

    constructor(page: Page){
        this.page = page;
        this.navbar = new Navbar(page);
        this.<campo>Input = page.getByRole('textbox', { name: '<rótulo>' });
        this.<acao>Button = page.getByRole('button', { name: '<texto do botão>' });
        this.alert = page.getByRole('alert');
    }

    async goto<Tela>(){
        await this.page.goto('<rota relativa>');
    }

    async fill<Coisa>(<campo>: string){
        await this.<campo>Input.fill(<campo>);
    }
}
```
Derived from: `pages/missionControlNew.page.ts:1-32`, `pages/missionControlLogin.page.ts:18-26`.

**Checklist:** arquivo `.page.ts` em `pages/` · locators `readonly` só no construtor · `getByRole` primeiro, sem CSS · métodos sem `expect` · fixture registrada · nomes acessíveis conferidos no app.

### Recipe: new component
**When:** um widget repetido em várias telas (como `Navbar`, `Toast`).
**Copy from:** `pages/componentes/navbar.ts:1-15`

1. Crie `pages/componentes/<nome>.ts` (minúsculas, sem `.page`) com a classe `<Nome>`.
2. Mesmo formato de page object: `readonly page`, locators `readonly` no construtor, métodos de ação.
3. Componha nas páginas que o exibem (`this.<nome> = new <Nome>(page)`) e, se a spec usar direto, registre como fixture (como `navbar` e `toast`, `support/fixtures.ts:40-45`).

```ts
import { Page, Locator } from '@playwright/test';

export class <Nome> {
    readonly page: Page;
    readonly <elemento><Tipo>: Locator;

    constructor(page: Page) {
        this.page = page;
        this.<elemento><Tipo> = page.getByRole('<role>', { name: '<nome acessível>' });
    }

    async <acao>() {
        await this.<elemento><Tipo>.click();
    }
}
```
Derived from: `pages/componentes/navbar.ts:1-15` (indentação ajustada para 4 espaços, padrão de 12/13 arquivos).

**Checklist:** pasta `pages/componentes/` · sem sufixo `.page` · composto nas páginas, não duplicado.

### Recipe: new fixture
**When:** toda página/componente nova que a spec usa, ou uma fábrica que precisa de limpeza automática.
**Copy from:** `support/fixtures.ts:1-48`

1. Importe a classe em `support/fixtures.ts`.
2. Acrescente a entrada no tipo `Fixtures` (nome camelCase da instância, ex.: `loginPage`, `newMissionPage`).
3. Acrescente a fixture no `base.extend<Fixtures>({ … })`.
4. Para dados com limpeza: siga o formato de `createMission` — guarde o que foi criado num array, `await use(<fábrica>)`, e limpe depois do `use`.

```ts
import { <Nome>Page } from '../pages/<área><Tela>.page';

type Fixtures = {
    // … entradas existentes
    <nome>Page: <Nome>Page;
};

export const test = base.extend<Fixtures>({
    // … fixtures existentes
    <nome>Page: async ({ page }, use) => {
        await use(new <Nome>Page(page));
    },
});
```
Fixture de dados com limpeza:
```ts
    create<Entidade>: async ({}, use) => {
        const created: <Entidade>[] = [];
        await use((overrides = {}) => {
            const <entidade> = valid<Entidade>(overrides);
            created.push(<entidade>);
            return <entidade>;
        });
        for (const <entidade> of created) {
            await clean<Entidade>(<entidade>.id);
        }
    },
```
Derived from: `support/fixtures.ts:10-39`, `support/fixtures.ts:20-30`.

**Checklist:** tipo `Fixtures` e `extend` atualizados juntos · escopo por teste (padrão) · limpeza depois do `use` · `expect` continua reexportado no fim do arquivo.

### Recipe: new data factory
**When:** uma nova entidade de massa (ex.: reserva, passageiro) ou uma variação inválida de uma existente.
**Copy from:** `support/missionData.ts:1-30`, `support/usersData.ts:1-36`

1. Entidade nova: crie `support/<entidade>Data.ts` com a `interface <Entidade>` (campos camelCase iguais às colunas, que o `CamelCasePlugin` converte) e `export function valid<Entidade>(overrides: Partial<<Entidade>> = {})` retornando valores válidos com `...overrides` no fim; use Faker só no que precisa ser único/aleatório.
2. Variação inválida: `export function invalid<Campo>(overrides)` que chama `valid<Entidade>({ <campo>: faker.<…>(), ...overrides })` (padrão de `usersData.ts:16-36`).
3. Se a entidade vai para o banco, inclua a interface no `Database` de `support/db.ts` (Recipe: new DB helper) e, se o teste cria pela UI, exponha por fixture com limpeza (Recipe: new fixture).

```ts
import { faker } from '@faker-js/faker';

export interface <Entidade> {
    id: string;
    <campo>: <tipo>;
}

export function valid<Entidade>(overrides: Partial<<Entidade>> = {}): <Entidade> {
    return {
        id: '<prefixo>' + faker.string.alphanumeric({ length: <n>, casing: 'upper' }),
        <campo>: <valor válido fixo>,
        ...overrides,
    };
}
```
Derived from: `support/missionData.ts:1-30`, `support/usersData.ts:16-21`.

**Checklist:** `overrides` sempre por último · ID único via Faker · sem senhas novas literais (a conta padrão já existe em `usersData.ts`).

### Recipe: new DB helper
**When:** o teste precisa preparar, limpar ou conferir dados de uma tabela.
**Copy from:** `support/db.ts:29-76`

1. Se a tabela ainda não está no `interface Database`, acrescente `<tabela>: <Interface>` (interface vinda do `*Data.ts`) (`support/db.ts:5-9`). Nomes de tabela/colunas conforme as migrations do produto (`product:supabase/migrations/`).
2. Acrescente uma função `export async function <verbo><Entidade>(…)` usando o `db` exportado; colunas em camelCase.
3. Nas specs, use via `import * as db from '../support/db'` → `db.<funcao>(…)`.

```ts
export async function select<Entidade>(<campo>: string) {
    return await db
        .selectFrom('<tabela>')
        .selectAll()
        .where('<colunaCamelCase>', '=', <campo>)
        .execute()
}

export async function delete<Entidade>(<campo>: string){
    await db
        .deleteFrom('<tabela>')
        .where('<colunaCamelCase>', '=', <campo>)
        .execute()
}
```
Derived from: `support/db.ts:43-63`.

**Checklist:** tabela no `Database` · limpeza respeita FKs (filhos antes de `missions`, ver `cleanMission`) · nenhuma credencial no código (só `DATABASE_URL`).

### Recipe: test for a known defect
**When:** o comportamento correto é conhecido, mas o app tem um defeito registrado (normalmente numa sessão exploratória em `docs/sessoes-exploratorias/`).
**Copy from:** `tests/MissionControlNew.spec.ts:401-414`

1. Escreva o comentário de bloco acima do teste: `// DEFEITO (sessão exploratória DD/MM/AAAA): <o que acontece>, contrariando <regra/RF>.` + linha sobre o `test.fail`.
2. Primeira linha do teste: `test.fail(true, 'Defeito conhecido: <origem> — <descrição curta> (<RF>)')`.
3. Os steps afirmam o comportamento **correto**; quando o defeito for corrigido, o teste passa a falhar e o `test.fail` sai.
4. Alternativa usada uma vez: assertar o comportamento atual com comentário "ajustar a mensagem esperada quando o defeito for corrigido" (`tests/MissionControlNew.spec.ts:173-197`) — qual usar ❓.

```ts
// DEFEITO (sessão exploratória <DD/MM/AAAA>): <descrição do defeito>, contrariando o <RF>.
// Marcado com test.fail: quando o defeito for corrigido, o teste passará a falhar e o test.fail deve ser removido.
test('Não deve <comportamento incorreto>', async ({ newMissionPage }) => {
    test.fail(true, 'Defeito conhecido: sessão exploratória de <DD/MM/AAAA> — <descrição> (<RF>)');

    await test.step('<Ação no infinitivo>', async () => {
        await newMissionPage.<metodo>(<args>);
    })

    await test.step('Validar <comportamento correto>', async () => {
        await expect(newMissionPage.<locator>).<assert>;
    })
})
```
Derived from: `tests/MissionControlNew.spec.ts:401-414`.

**Checklist:** comentário `// DEFEITO (...)` com data e origem · `test.fail` com motivo · steps afirmam o correto.

### Reference tests
| Test | Why imitate it | Shows |
|---|---|---|
| `tests/MissionControlNew.spec.ts:9-34 — "Cadastrar uma missão com sucesso"` | do commit mais recente de testes (`89ca5ed`), usa todas as camadas atuais, não está marcado | `beforeEach` com `goto` + título, `createMission` retornado do step, `fillMissionData`, assert de UI (data de retorno + toast) e de banco |
| `tests/MissionControlNew.spec.ts:36-56 — "Não deve cadastrar uma missão já existente"` | cenário negativo com pré-condição no banco | `db.cleanAndInsertMission` no step de massa, `alert` com `toHaveText`, banco com `toHaveLength(1)` |
| `tests/MissionControlNew.spec.ts:313-336 — "Não deve cadastrar uma missão com o preço ${price}"` | forma do time de parametrizar | `for … of` + título e step em template string |
| `tests/MissionControlLogin.spec.ts:44-53 — "Login com senha inválida não deve logar"` | modelo para tela deslogada | `test.use` com storage state vazio, fábricas `usersData.invalid…` |

### Don't imitate
- `pages/missionControlLogin.page.ts:28-31` — `loginAsDefaultUser()` com credencial literal duplicada de `support/usersData.ts:10-11`; para credenciais use `usersData.validUser()`.
- `pages/missionControlNew.page.ts:62-66` — navegar criando outra página com `new` dentro do método; para página nova, `goto('<rota>')` direto (`pages/missionControlLogin.page.ts:18-20`).
- `pages/missionControlNew.page.ts:1` — `expect` importado e não usado no page object.
- `tests/MissionControlLogin.spec.ts:79` — `const user` criado e não usado; `:18` timeout `15000` sem separador.
- `pages/componentes/toast.ts` — aspas duplas e sem `;`; `pages/componentes/navbar.ts` — 2 espaços (os demais usam 4 e aspas simples).
- Versão antiga da spec de login (commit `fc8e9da`) — `new` de page objects no `beforeEach` com `let` de módulo; substituído pelas fixtures.
- `pages/missionControlLogin.page.ts:15` e `pages/missionControlNew.page.ts:31` — `alert` redeclarado em cada página; seguir assim é o padrão atual, mas não crie um terceiro locator diferente para o mesmo alerta.
- `docs/casos-de-teste/RF01-busca-missoes-por-base-lunar.md:5` — cita `docs/storefront-rfs.md`, que foi movido para `docs/backup/` (`89ca5ed`).
