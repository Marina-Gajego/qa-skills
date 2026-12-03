<!-- qa-skills:test-stack-architecture v2 -->
# Architecture
Index: `../test-stack.md`

## Suite: api

### Pattern
BDD com camada de steps sobre **service objects** de API: `.feature` (Gherkin) → classes de step definitions por operação → um *Service* por operação HTTP (REST Assured) → API ServeRest. Payloads são DTOs Lombok (`model/`) montados por *Factories* estáticas (`factory/`); o estado entre steps fica num `ScenarioContext` injetado por PicoContainer. Contrato validado por JSON Schema no classpath (`schemas/`). Evidência: `project-context.md:42-49` (written), `src/test/java/br/com/marina/qa/stepsDefinitions/Users/CreateUsersSteps.java:16-26`, `src/test/java/br/com/marina/qa/services/Login/LoginService.java:8-23`.

Não há herança: nenhuma classe base (`BaseService`, `BaseSteps`) — `grep extends` em `src/test/java`: 0.

### Layers
| Layer | Files | Responsibility | Depends on | Evidence |
|---|---|---|---|---|
| Features | 16 `.feature` em 4 pastas de domínio | Cenários em inglês, um arquivo por endpoint+verbo, tags de domínio e ID | step definitions (por texto) | `src/test/resources/features/` |
| Runner | 1 | Suíte JUnit Platform: engine `cucumber`, glue, plugins de relatório, filtro `@regression` | — | `src/test/java/br/com/marina/qa/runner/RunnerTest.java:10-29` |
| Step definitions | 17 classes (16 por operação + `CommonsSteps`), 95 bindings (`@When` 47, `@And` 24, `@Given` 20, `@Then` 4) | Traduzem a condição do Gherkin em chamada de factory, chamam o service, guardam `Response` e dados no contexto, assertam com AssertJ | Services, Factories, ScenarioContext, outras classes de steps (3 casos) | `src/test/java/br/com/marina/qa/stepsDefinitions/` |
| Common steps | 1 | Steps genéricos: status code, mensagem no body, lista de mensagens (DataTable), JSON malformado, contrato por schema | ScenarioContext | `src/test/java/br/com/marina/qa/stepsDefinitions/Commons/CommonsSteps.java:25-72` |
| Services | 16 classes, uma por operação | Uma chamada REST Assured `given().baseUri(BASE_URL).basePath(...)...when().log().all().<verb>()`, retornam `io.restassured.response.Response`; sem asserts | `Paths` | `src/test/java/br/com/marina/qa/services/` |
| Factories | 9 classes `final` com métodos `static` | Payload válido via JavaFaker (`Locale("pt-BR")`) + variações inválidas (missing/null/empty/integer/formato) via `toBuilder()` ou `Map` | Models, JavaFaker | `src/test/java/br/com/marina/qa/factory/` |
| Models | 9 DTOs Lombok | Corpo de request ou query params; `@Data @Builder(toBuilder = true) @NoArgsConstructor @AllArgsConstructor @JsonInclude(NON_NULL)` | Jackson, Lombok | `src/test/java/br/com/marina/qa/model/` |
| Paths | 1 | `BASE_URL` (system property `base.url` → env `BASE_URL` → `http://localhost:3000`) e constantes de endpoint | — | `src/test/java/br/com/marina/qa/paths/Paths.java:5-11` |
| ScenarioContext | 1 | Estado do cenário: `response`, `payload`, `authToken` + campos por domínio (usuário, produto, carrinho) | `Response` | `src/test/java/br/com/marina/qa/context/ScenarioContext.java:11-44` |
| Schemas | 19 JSON Schema (5 Common, 14 por domínio) | Contrato de respostas de sucesso e erro | — | `src/test/resources/schemas/` |

```
Feature (.feature)
  └─texto──▶ <Operacao>Steps ──static──▶ <Operacao>Factory ──builds──▶ <Operacao>Model
                 │  └──ctor DI──▶ <Operacao>Service ──REST Assured──▶ ServeRest (Paths.BASE_URL)
                 │  └──ctor DI──▶ outra <...>Steps (pré-condições encadeadas)
                 └──ctor DI──▶ ScenarioContext ◀──ctor DI── CommonsSteps (status, mensagem, schema)
```
Cadeia de pré-condições por composição de steps: `CreateCartsSteps` → `CreateProductsSteps` → `CreateUsersSteps` → `LoginSteps` (`src/test/java/br/com/marina/qa/stepsDefinitions/Carts/CreateCartsSteps.java:23-28`, `src/test/java/br/com/marina/qa/stepsDefinitions/Produts/CreateProductsSteps.java:21-26`, `src/test/java/br/com/marina/qa/stepsDefinitions/Users/CreateUsersSteps.java:20-25`).

### How a test flows
Cenário `@CARTS-021` "Retrieve existing cart by ID - (GET /carrinhos/{_id})" (`src/test/resources/features/Carts/SR05_GetCartsById.feature:4-10`):
1. `Given I have a registered cart` → `CreateCartsSteps.iHaveARegisteredCart()` (`src/test/java/br/com/marina/qa/stepsDefinitions/Carts/CreateCartsSteps.java:85-104`): como não há produto/token no contexto, chama `createProductsSteps.iHaveARegisteredProduct()` (linha 88).
2. → `CreateProductsSteps.iHaveARegisteredProduct()` (`src/test/java/br/com/marina/qa/stepsDefinitions/Produts/CreateProductsSteps.java:34-52`) chama `createUsersSteps.iHaveAnAuthenticatedUser()` (linha 36).
3. → `CreateUsersSteps.iHaveAnAuthenticatedUser()` (`src/test/java/br/com/marina/qa/stepsDefinitions/Users/CreateUsersSteps.java:45-50`): cria usuário admin com `CreateUsersFactory.validCreateUser("true")` + `CreateUsersService.createUser()` (linhas 28-43, assert 201), guarda `userId/email/password/nome/administrador` no contexto; depois `loginSteps.iSendAPostRequestToAuthenticationEndpoint()` monta `LoginFactory.validCredentials(email, password)` e chama `LoginService.login()` (`src/test/java/br/com/marina/qa/stepsDefinitions/Login/LoginSteps.java:64-77`); `theResponseShouldContainAToken()` lê `authorization` e faz `context.setAuthToken(token)` (linhas 79-85).
4. De volta ao passo 2: `CreateProductsFactory.validProduct()` + `CreateProductsService.createProduct(payload, token)` (header `Authorization`, `src/test/java/br/com/marina/qa/services/Products/CreateProductsService.java:13-26`), assert 201, guarda `productId/nome/preco/descricao/quantidade`.
5. De volta ao passo 1: `CreateCartsFactory.validCreateCarts(productId, 1)` + `CreateCartsService.createCart(payload, token)`, assert 201, guarda `cartId`, `cartPrecoTotal`, `cartQuantidadeTotal`, `cartIdUsuario` (`CreateCartsSteps.java:91-103`).
6. `When I send a GET request to the carts endpoint with the created cart id` → `GetCartsByIdSteps.sendGetCartRequestWithCreatedCartId()` → `GetCartsByIdService.getCartById(cartId)` → `given().baseUri(BASE_URL).basePath(CARTS_ENDPOINT + "/{id}").pathParam("id", id)...get()` (`src/test/java/br/com/marina/qa/services/Carts/GetCartsByIdService.java:13-25`); `context.setResponse(response)`.
7. `Then The response status code should be 200` → `CommonsSteps.theResponseStatusCodeShouldBe` (`assertThat(...).as("Status code validation").isEqualTo(...)`, `CommonsSteps.java:38-47`).
8. `And The response should contain the correct cart details` → asserts AssertJ campo a campo com `.as(...)` contra o contexto (`src/test/java/br/com/marina/qa/stepsDefinitions/Carts/GetCartsByIdSteps.java:42-68`).
9. `And The response contract should match "schemas/Carts/get_cart_by_id_success.schema.json"` → `matchesJsonSchemaInClasspath(schemaPath)` (`CommonsSteps.java:30-36`).

### Object creation and state
- **Services e outras classes de steps**: injetados pelo construtor via PicoContainer (`cucumber-picocontainer`, `pom.xml:46-51`) — 16/16 classes de steps por operação recebem seu(s) service(s) no construtor; nenhum `new <X>Service()` no código (`grep 'new [A-Z]\w*Service'`: 0). Contradiz o exemplo `new GetNewDomainService().get()` de `project-context.md:444` — o código é o que vale.
- **Factories**: só métodos `static`, chamados como `CreateUsersFactory.validCreateUser("true")`; nunca instanciadas (`grep 'new \w*Factory'`: 0). Contradiz o exemplo de instância de `project-context.md:220-234`.
- **ScenarioContext**: um por cenário (PicoContainer cria um container novo por cenário), compartilhado por todas as classes de steps do cenário. Campos tipados por domínio + `payload`/`response`/`authToken` genéricos.
- **Ciclo de vida**: não há hooks (`@Before`/`@After`: 0); `ScenarioContext.clearAll()` existe mas nunca é chamado (`src/test/java/br/com/marina/qa/context/ScenarioContext.java:45`, 0 chamadas) — o reset vem do container novo por cenário. Não há limpeza de massa na API (ver `environment-and-data.md`).

### OOP assessment
| Principle | How it shows up | Consistency | Evidence |
|---|---|---|---|
| Encapsulation | Endpoints e montagem do request ficam nos services; steps não chamam REST Assured direto (`grep 'given()' stepsDefinitions`: 0). Estado exposto via getters/setters Lombok do contexto | (observed 17/17 step classes sem REST Assured direto) | `src/test/java/br/com/marina/qa/services/`, `ScenarioContext.java:11-12` |
| Inheritance | Nenhuma: sem classe base para services, steps ou factories; o boilerplate (`given().baseUri(BASE_URL)...log().all()`) é repetido em cada service | n/a — não usada | `grep extends`: 0 |
| Composition | Steps compõem services e outras classes de steps por DI; pré-condições encadeadas (Carts→Products→Users→Login) | (observed 3/17 step classes dependem de outra classe de steps) | `CreateCartsSteps.java:25`, `CreateProductsSteps.java:23`, `CreateUsersSteps.java:22` |
| Abstraction | Services com métodos de negócio por operação (`createUser`, `getCartById`, `deleteCompletePurchase`); factories com nomes de intenção (`missingField`, `productWithExtraUnknownFields`); Gherkin declarativo com "condition" | (observed 16/16 services, uma operação HTTP por classe) | `src/test/java/br/com/marina/qa/factory/Users/CreateUsersFactory.java:34-91` |
| Responsibility split | Asserts só nos steps (services e factories sem assert); massa nas factories; mas há literais de massa/IDs/tokens inválidos e `Map` montado dentro de steps | (observed 0/16 services com assert; 8/17 step classes com literais de ID/token inválido; 2/17 montam `Map` de query) | `GetUsersSteps.java:39`, `GetProductsSteps.java:39`, `GetCartsByIdSteps.java:33-35` |

**Verdict:** mostly consistent with deviations — a estrutura de camadas (feature → steps por operação → service por operação → model/factory, com DI do contexto) vale em 16/16 operações e 16/16 services; os desvios são de detalhe: 4/16 services sem `@Slf4j`/log de status, 5/9 factories com construtor privado, 2 nomes de variável do contexto (`context` 13 / `scenarioContext` 4), literais dentro de steps e uma pasta com grafia diferente (`Produts`).

### Deviations
- `src/test/java/br/com/marina/qa/services/Carts/DeleteCancelPurchaseService.java:14` e `:27` — usa `COMPLETE_PURCHASE_ENDPOINT` em vez de `CANCEL_PURCHASE_ENDPOINT` (`Paths.java:11`, constante sem uso). Recente (2026-08-04, `debbf09`). Provável bug: os cenários de cancelar compra chamam `/carrinhos/concluir-compra` (ver Uncertainties).
- Services sem `@Slf4j` e sem log de status (retornam a chain direto): `services/Users/DeleteUsersService.java:11-20`, `services/Users/PutUsersByIdService.java:11-21`, `services/Products/DeleteProductsService.java:11-21`, `services/Products/PutProductsByIdService.java:11-22` — 4/16; contraria `project-context.md:153-175` (written). Os services de Carts (mais recentes) seguem o padrão com log.
- `src/test/java/br/com/marina/qa/stepsDefinitions/Produts/` — nome da pasta/pacote com grafia `Produts` (as demais camadas usam `Products`); desde `c569c75` (2026-06-14).
- `src/test/java/br/com/marina/qa/stepsDefinitions/Users/DeleteUsersSteps.java:26` — `System.out.println` (proibido em `project-context.md:358`).
- `src/test/java/br/com/marina/qa/stepsDefinitions/Users/DeleteUsersSteps.java:50-55` — step de carrinho (`The response should contain the cart id`) dentro da classe de usuários.
- `src/test/java/br/com/marina/qa/stepsDefinitions/Users/GetUsersSteps.java:39` e `src/test/java/br/com/marina/qa/stepsDefinitions/Produts/GetProductsSteps.java:39` — `new HashMap<>()` montado no step para query param não suportado (proibido em `_bmad/custom/bmad-testarch-automate.toml:35`).
- Literais de ID/token inválido nos steps (`"abcdef1234567890"`, `"invalid@id#chars"`, `"123456abcde123yhgdri"`, `"invalid-token-12345"`, `"invalidtoken123456"`) em 8/17 classes, ex.: `GetUsersByIdSteps.java:32-34`, `DeleteProductsSteps.java:32,39`, `PutProductsByIdSteps.java:79-82`, `CreateCartsSteps.java:54`. Só `CreateCartsFactory.productNotFound` (`factory/Carts/CreateCartsFactory.java:32-34`) coloca o ID inexistente na factory.
- Factories sem construtor privado: `factory/Users/CreateUsersFactory.java:11`, `factory/Users/GetUsersFactory.java:5`, `factory/Users/PutUsersByIdFactory.java:11` (também não é `final`), `factory/Products/CreateProductsFactory.java:12` — 4/9, todas da fase inicial (até 2026-06-14). As recentes (`GetProductsFactory`, `PutProductsByIdFactory`, `CreateCartsFactory`, `GetCartsFactory`) têm `private <Nome>() {}`; `LoginFactory` usa `@NoArgsConstructor(access = AccessLevel.PRIVATE)`.
- `src/test/java/br/com/marina/qa/context/ScenarioContext.java:18` (`testData`, 0 usos), `:43` (`loginSteps`, 0 usos), `:45` (`clearAll()`, 0 chamadas) — código morto.
- `src/test/java/br/com/marina/qa/factory/Carts/CreateCartsFactory.java:36-42` — `withoutProducts()` e `emptyBody()` idênticos; `factory/Products/CreateProductsFactory.java:141` — `productWithInvalidEmailFormat` gera nome/descrição inválidos (nome não corresponde).
- `src/test/java/br/com/marina/qa/model/Users/PutUsersByIdModel.java:15-18` — campos sem `private` (8/9 models usam `private`).
- `src/test/java/br/com/marina/qa/model/Carts/CreateCartsModel.java:19-26` — classe aninhada `Produtos` sem `@Builder` (criada com `new CreateCartsModel.Produtos(id, qtd)`).

### Assessment notes (opinion, not rules)
- A repetição do boilerplate REST Assured em 16 services (sem `RequestSpecification` compartilhada) torna mudanças globais (header, timeout, log) caras; é uma escolha atual do time, não um padrão a "corrigir" ao gerar código.
- O encadeamento de pré-condições por injeção de outras classes de steps (Carts→Products→Users→Login) é prático, mas faz cada cenário de carrinho criar usuário+login+produto via API; qualquer falha em Users quebra Carts.
- `ScenarioContext` cresce com campos por domínio; um novo domínio vai exigir novos campos ali.
- Os `Thread.sleep(500)` antes de todo GET de listagem (`services/Users/GetUsersService.java:17,66-73` e equivalentes em Products e Carts) somam tempo fixo por cenário; estão centralizados no service, como pede `_bmad/custom/bmad-testarch-automate.toml:29`.
