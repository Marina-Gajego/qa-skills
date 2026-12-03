<!-- qa-skills:test-stack-test-case-writing v2 -->
# Test case writing
Index: `../test-stack.md`

## Shared
### Test-case documents
none found no repositório versionado — os casos de teste são os próprios `.feature`. `docs/wiki/` traz relatórios de resultado e propostas de melhoria da API (`docs/wiki/relatorio-final-de-qualidade.md`, `docs/wiki/resultados-e-propostas-melhoria-qualidade.md`), não casos de teste. Artefatos do BMad TEA (test design, reviews) ficam em `_bmad-output/`, que é gitignored (`.gitignore:55`) e gerado por agente — não usado como fonte de convenção.

### Traceability
- Cada cenário tem uma tag de ID `@<DOMINIO>-<NNN>` com 3 dígitos, numerada em sequência por domínio, continuando entre arquivos: `@LOGIN-001…004`, `@USERS-001…038`, `@PRODUCTS-001…047`, `@CARTS-001…024` (observed 113/113 scenarios, 0 IDs duplicados). Ex.: `src/test/resources/features/Users/SR01_CreateUsers.feature:4`, `src/test/resources/features/Products/SR05_PutProductsById.feature:4` (começa em `@PRODUCTS-032` porque SR01–SR04 vão até 031).
- A regra escrita fala em `@id=scenario_id` (`project-context.md:294`, `project-context.md:304`; `_bmad/custom/bmad-testarch-automate.toml:16`), mas nenhum arquivo usa `@id=` (`grep '@id'`: 0) — o código usa `@USERS-001`. O relatório descreve os IDs como `LOGIN-001`, `USERS-001`… (`docs/wiki/relatorio-final-de-qualidade.md:50`).
- Os IDs não apontam para Jira/Xray/TestRail: none found (sem reporter de sincronização, sem chave externa no README).
- Arquivos `.feature` levam prefixo `SR01_`…`SR05_` por pasta de domínio; branches/PRs usam `SR-01`…`SR-14` (`git log`: "Merge pull request #17 from Marina-Gajego/SR-14"). ⚠️ UNCERTAIN o que "SR" significa e se há relação entre o prefixo do arquivo e a branch/tarefa.

## Suite: api
### Format
| Item | Value | Evidence |
|---|---|---|
| Format | Gherkin `.feature` (Cucumber), um arquivo por endpoint+verbo | `src/test/resources/features/` |
| Language | Inglês nos títulos e steps, sem header `# language` (16/16); valores de dados, mensagens esperadas e nomes de campos em português, exatamente como a API retorna (`"Cadastro realizado com sucesso"`, `nome é obrigatório`) | `src/test/resources/features/Users/SR01_CreateUsers.feature:5-10`, `_bmad/custom/bmad-testarch-automate.toml:15` (written) |
| Title / scenario pattern | `Feature: Validate <operação> API in different scenarios` (observed 16/16 features). `Scenario: <Verbo/intenção em inglês> - (<METODO> /<rota>)` (observed 113/113 scenarios). Primeiras palavras mais comuns: `Attempt to…` (29), `Get…` (10), `Create…` (10), `Update…` (9), `Retrieve…` (8), `Delete…` (8), `Reject…` (3), `Ensure…` | `src/test/resources/features/Products/SR05_PutProductsById.feature:2-5`, `project-context.md:302` (written) |
| Step titles | Given = pré-condição/massa (`I have a registered user`, `I have a <recurso> payload with the "<field>" as "<condition>"`); When = chamada HTTP (`I send a <METODO> request to the <recurso> endpoint …`); Then/And = verificação começando com `The response …` (T maiúsculo) | `src/test/resources/features/Login/SR01_Login.feature:5-11`, `_bmad/custom/bmad-testarch-automate.toml:15` (written) |
| Parametrized cases | `Scenario Outline` + `Examples` (32/113); colunas mais usadas: `condition` + `expected_message` (6 tabelas), `field` + `condition` + `expected_message` (4), `param` + `value` (4); `<status_code>` como coluna quando o status varia; DataTable vertical para listas de mensagens (`The response should contain the error messages`) e para `I have a valid cart payload` (`| quantidade | 1 |`) | `src/test/resources/features/Users/SR01_CreateUsers.feature:13-38`, `src/test/resources/features/Products/SR05_PutProductsById.feature:28-43`, `src/test/resources/features/Carts/SR01_CreateCarts.feature:8-10` |

Exemplos literais:
- `Scenario: Create user with success - (POST /usuarios)` (`src/test/resources/features/Users/SR01_CreateUsers.feature:5`)
- `Scenario Outline: Ensure update product API validates mandatory fields - (PUT /produtos/{_id})` (`src/test/resources/features/Products/SR05_PutProductsById.feature:13`)
- `Scenario: Attempt to get cart with non-existent ID - (GET /carrinhos/{_id})` (`src/test/resources/features/Carts/SR05_GetCartsById.feature:13`)
- `Scenario Outline: Get user by <param> query parameter - (GET /usuarios)` (`src/test/resources/features/Users/SR02_GetUsers.feature:5`)

### Gherkin structure
- **Arquivos e tags**: 4 pastas de domínio (`Login` 1 feature, `Users` 5, `Products` 5, `Carts` 5). Linha 1 de cada feature: `@regression @<Dominio>` (observed 16/16; `@teste` extra em `src/test/resources/features/Carts/SR04_GetCarts.feature:1`). Tag de domínio em PascalCase em inglês: `@Login`, `@Users`, `@Products`, `@Carts` (a regra escrita cita `@products` minúsculo em `_bmad/custom/bmad-testarch-automate.toml:16`, mas o código e o CI usam `@Products` — `.github/workflows/test.yml:57`). Uma tag de ID na linha imediatamente acima de cada cenário.
- **Background**: 1/16 features (`src/test/resources/features/Carts/SR01_CreateCarts.feature:4-5`, `Given I have a registered product`); nas demais a pré-condição se repete em cada cenário.
- **Scenario vs Outline**: 81 `Scenario` + 32 `Scenario Outline` = 113; de 4 (`Login`, `GetUsersById`, `GetCartsById`…) a 16 cenários por feature (`SR05_PutProductsById`).
- **Estrutura do cenário**: `Given` (0–2 pré-condições) → um `When` (observed 113/113 com exatamente um `When`) → `Then The response status code should be <N>` (113/113) → `And The response contract should match "schemas/<Dominio|Common>/<arquivo>.schema.json"` (113/113) → `And The response should contain the message "<texto>"` quando a API retorna `message` (81 ocorrências) → asserts específicos (`The response should contain a user id`, `The response should contain the correct cart details`). Ordem: contrato antes da mensagem em 76 cenários, mensagem antes do contrato em 13 (concentrado em `GetProductsById`, `GetUsersById`, `GetCartsById`), só contrato em 24.
- **Estilo dos steps**: declarativo no nível de API (fala de recurso e verbo HTTP, não de detalhes de REST Assured); variações negativas passam por uma "condition" em linguagem natural (`"missing nome"`, `"invalid token"`, `"empty body"`, `"nonexistent"`) que o step traduz para uma factory — regra escrita em `_bmad/custom/bmad-testarch-automate.toml:38-39`.
- **Steps genéricos** (de `CommonsSteps`): `The response status code should be {int}`, `The response contract should match {string}`, `The response should contain the message {string}`, `The response should contain the error messages` (DataTable), `I have a malformed JSON payload`. Pré-condições reutilizadas entre domínios: `I have a registered user` (35 usos), `I have a registered product` (29), `I have an authenticated user` (14), `I have a registered cart` (12). 100 textos de step distintos.
- **Desvios de texto**: `src/test/resources/features/Users/SR01_CreateUsers.feature:14` — título com `(POST /login)` num cenário de `POST /usuarios`; notação do path param varia: `{_id}` em Users/Carts/PUT produtos vs `{id}` em `src/test/resources/features/Products/SR03_DeleteProducts.feature` e `SR04_GetProductsById.feature`; títulos de feature misturam `api`/`API` e `delete/cancel` vs `delete/complete purchase`.

### From scenario to code
- Cada step é um método público anotado com `@Given/@When/@Then/@And` de `io.cucumber.java.en` usando **cucumber expressions** (`{string}`, `{int}`; 0 regex — `grep '@\w*("\^'`: 0; regra escrita em `_bmad/custom/bmad-testarch-automate.toml:14`). DataTables chegam como `io.cucumber.datatable.DataTable` (`dataTable.asList()` / `asMap(String.class, String.class)`).
- Uma classe de steps por operação (endpoint+verbo), no pacote do domínio: `stepsDefinitions/<Dominio>/<Operacao>Steps.java`, espelhando o `.feature` (`SR01_CreateUsers.feature` ↔ `CreateUsersSteps`), mais `stepsDefinitions/Commons/CommonsSteps.java` para o que é comum. Glue = pacote inteiro `br.com.marina.qa.stepsDefinitions` (`src/test/java/br/com/marina/qa/runner/RunnerTest.java:13-16`), então qualquer classe vê qualquer step.
- Estado compartilhado: o mesmo `ScenarioContext` injetado no construtor de todas as classes (`private final ScenarioContext context;` em 13/17, `scenarioContext` em 4/17).
- Exemplo real — `Given I have a create user payload with the "<field>" as "<condition>"` (`src/test/resources/features/Users/SR01_CreateUsers.feature:15`) →
  ```java
  @Given("I have a create user payload with the {string} as {string}")
  public void iHaveACreateUserPayloadWithTheAs(String field, String condition){
      switch (condition.toLowerCase()){
          case "missing":    context.setPayload(CreateUsersFactory.missingField(field)); break;
          case "an integer": context.setPayload(CreateUsersFactory.fieldAsInteger(field)); break;
          ...
  ```
  (`src/test/java/br/com/marina/qa/stepsDefinitions/Users/CreateUsersSteps.java:81-99`) → o `When I send a POST request to the users endpoint` lê `context.getPayload()` e chama `createUsersService.createUser(...)`, guardando a resposta com `context.setResponse(response)` (`CreateUsersSteps.java:101-107`) → `CommonsSteps` asserta status/contrato/mensagem.
- Nomes de métodos: dois estilos — `i<Frase>` derivado do texto do step (`iHaveARegisteredUser`, `iSendAPOSTRequestToCreateACart`; Login, Create*, Carts de compra) e `send<Verbo><Recurso>Request…` / `the<Frase>` (`sendGetUsersRequestWithQueryParameter`, `theResponseShouldContainTheCorrectUser`; Get*/Put*/Delete*). Ver `conventions.md`.
