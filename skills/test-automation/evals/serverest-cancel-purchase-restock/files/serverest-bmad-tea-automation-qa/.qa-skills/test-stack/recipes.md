<!-- qa-skills:test-stack-recipes v2 -->
# Recipes
Index: `../test-stack.md` · only artifacts this repo actually has.

Os esqueletos usam só imports, classes e steps que existem no repo. `<Dominio>` = pasta de domínio (`Users`, `Products`, `Carts`, `Login`); para produtos, o pacote de steps é `stepsDefinitions.Produts` (grafia existente — não crie `stepsDefinitions.Products`).

## Suite: api

### Recipe: new scenario in an existing feature file
**When:** um caso novo (positivo ou negativo) para um endpoint que já tem `.feature`, steps e service.
**Copy from:** `src/test/resources/features/Carts/SR05_GetCartsById.feature:4-17`

1. Abra `src/test/resources/features/<Dominio>/SR<NN>_<Operacao>.feature` do endpoint.
2. Descubra o próximo ID livre do domínio em **todos** os arquivos da pasta (`grep -rhoE '@<DOMINIO>-[0-9]+' src/test/resources/features/<Dominio> | sort | tail -1`) — os IDs continuam entre arquivos (`@PRODUCTS-032` começa `SR05_PutProductsById.feature:4`). Se o cenário entrar no meio do arquivo, ⚠️ UNCERTAIN se o time renumera ou só usa o próximo número (ver Uncertainties).
3. Monte o cenário reutilizando steps existentes: pré-condição (`I have a registered user|product|cart`, `I have an authenticated user`), o `When` do endpoint, e os `Then` de `CommonsSteps`.
4. Se faltar uma variação, prefira adicionar um `case` no step parametrizado existente (Recipe: new step definition) a criar uma frase nova.
5. Se a resposta tiver formato novo, crie o schema (Recipe: new JSON schema); para erro/mensagem genérica reutilize `schemas/Common/error_response.schema.json` ou `schemas/Common/message.schema.json`.

```gherkin
  @<DOMINIO>-<NNN>
  Scenario: <Attempt to ... / Get ... / Create ...> - (<METODO> /<rota>/{_id})
    Given I have a registered <user|product|cart>
    When <step When existente do endpoint, ex.: I send a GET request to the carts with "<condition>">
    Then The response status code should be <status>
    And The response contract should match "schemas/<Dominio|Common>/<arquivo>.schema.json"
    And The response should contain the message "<mensagem exata da API>"
```
Derived from: `src/test/resources/features/Carts/SR05_GetCartsById.feature:12-17`, `src/test/resources/features/Products/SR05_PutProductsById.feature:4-10` (ordem contrato → mensagem, a dominante).

**Checklist:** ID `@<DOMINIO>-<NNN>` único na linha acima · título termina com ` - (<METODO> /<rota>)` usando `{_id}` · status + contrato em todo cenário · mensagem copiada exatamente como a API retorna (português) · nenhum step novo com frase quase igual a uma existente.

### Recipe: new Scenario Outline for payload variations
**When:** matriz de campos obrigatórios, null, vazio, tipo errado, formato inválido para um endpoint com body.
**Copy from:** `src/test/resources/features/Products/SR05_PutProductsById.feature:12-25` + `src/test/java/br/com/marina/qa/stepsDefinitions/Produts/PutProductsByIdSteps.java:67-108`

1. No `.feature`, crie o `Scenario Outline` com coluna `condition` (ou `field` + `condition`) e `expected_message`.
2. Mapeie cada valor de `condition` num único step parametrizado (`I send a <METODO> request to the <recurso> with "<condition>"` ou `I have a <recurso> payload with the "<field>" as "<condition>"`) que faz `switch` e chama um método específico da factory.
3. Se a factory não tiver o método da variação, crie-o (Recipe: new data factory).

```gherkin
  @<DOMINIO>-<NNN>
  Scenario Outline: Ensure <operação> API validates mandatory fields - (<METODO> /<rota>)
    Given I have a registered <recurso>
    When I send a <METODO> request to the <recurso> with "<condition>"
    Then The response status code should be 400
    And The response contract should match "schemas/Common/error_response.schema.json"
    And The response should contain the message "<expected_message>"

    Examples:
      | condition        | expected_message        |
      | missing <campo>  | <campo> é obrigatório   |
      | empty <campo>    | <campo> não pode ficar em branco |
```
Derived from: `src/test/resources/features/Products/SR05_PutProductsById.feature:12-25`, `:72-85`.

**Checklist:** valores de `condition` expressivos em inglês (`missing nome`, `empty body`, `invalid token`) · um step só para a matriz · factory sabe montar o payload, o step não · contrato de erro comum.

### Recipe: new step definition
**When:** nenhum step existente cobre a ação/verificação (procure antes em `src/test/java/br/com/marina/qa/stepsDefinitions/`).
**Copy from:** `src/test/java/br/com/marina/qa/stepsDefinitions/Carts/GetCartsByIdSteps.java:14-40`

1. Adicione o método na classe de steps da **operação** (`<Operacao><Dominio>Steps`); verificações genéricas vão em `CommonsSteps`.
2. Use `@Given/@When/@Then/@And` de `io.cucumber.java.en` com cucumber expressions (`{string}`, `{int}`); nada de regex.
3. O corpo: pega dados do `context`, pede o payload à factory, chama o service, faz `context.setResponse(response)`. Asserts com AssertJ e `.as("<intenção>")`.
4. Não precisa registrar: o glue é o pacote inteiro `br.com.marina.qa.stepsDefinitions` (`src/test/java/br/com/marina/qa/runner/RunnerTest.java:13-16`).

```java
    @When("I send a <METODO> request to the <recursos> with {string}")
    public void send<Metodo><Recurso>RequestWithCondition(String condition) {
        Response response = switch (condition.toLowerCase()) {
            case "<condicao1>" -> <operacao>Service.<metodo>(<Dominio>Factory.<variacao1>());
            case "<condicao2>" -> <operacao>Service.<metodo>(<Dominio>Factory.<variacao2>());
            default -> throw new IllegalArgumentException("Condition not supported: " + condition);
        };
        context.setResponse(response);
    }

    @And("The response should contain the correct <recurso> details")
    public void theResponseShouldContainTheCorrect<Recurso>Details() {
        Response response = context.getResponse();
        assertThat(response.jsonPath().getString("_id"))
                .as("Response should contain the created <recurso> id")
                .isEqualTo(context.get<Recurso>Id());
    }
```
Derived from: `src/test/java/br/com/marina/qa/stepsDefinitions/Carts/GetCartsByIdSteps.java:30-49`, `src/test/java/br/com/marina/qa/stepsDefinitions/Produts/PutProductsByIdSteps.java:67-85`.

**Checklist:** frase começa com `I have…`/`I send…`/`The response…` · método `send…`/`i…`/`the…` coerente com a classe · sem `given()` nem `builder()`/`Map` no step · `context.setResponse` logo após a chamada · sem `System.out.println` · sem helper privado de uso único.

### Recipe: new feature file (new endpoint)
**When:** um endpoint/verbo ainda sem automação (hoje as 16 operações do `swagger.json` já têm feature).
**Copy from:** `src/test/resources/features/Carts/SR05_GetCartsById.feature` + `src/test/java/br/com/marina/qa/stepsDefinitions/Carts/GetCartsByIdSteps.java` + `src/test/java/br/com/marina/qa/services/Carts/GetCartsByIdService.java`

1. Se o path for novo, adicione a constante em `Paths` (Recipe: new endpoint constant).
2. Crie o service (Recipe: new API service).
3. Se houver body ou query params, crie model e factory (Recipes: new model, new data factory).
4. Crie `src/test/java/br/com/marina/qa/stepsDefinitions/<Dominio>/<Operacao><Dominio>Steps.java` (Recipe: new step definition class).
5. Crie `src/test/resources/features/<Dominio>/SR<NN+1>_<Operacao><Dominio>.feature` (próximo número da pasta), com `@regression @<Dominio>` na linha 1. Uma pasta de domínio nova também precisa entrar na matriz do CI (`.github/workflows/test.yml:51-59`) e no README (`README.md:153-160`).
6. Crie os schemas de sucesso/erro específicos em `src/test/resources/schemas/<Dominio>/`.

```gherkin
@regression @<Dominio>
Feature: Validate <METODO|operação> <recurso> API in different scenarios

  @<DOMINIO>-<NNN>
  Scenario: <Retrieve existing ... / Create ... with success> - (<METODO> /<rota>)
    Given I have a registered <recurso>
    When I send a <METODO> request to the <recursos> endpoint with the created <recurso> id
    Then The response status code should be 200
    And The response contract should match "schemas/<Dominio>/<metodo>_<recurso>_success.schema.json"

  @<DOMINIO>-<NNN+1>
  Scenario: Attempt to <ação> with non-existent ID - (<METODO> /<rota>/{_id})
    When I send a <METODO> request to the <recursos> with "nonexistent"
    Then The response status code should be 400
    And The response contract should match "schemas/<Dominio>/<metodo>_<recurso>_not_found.schema.json"
    And The response should contain the message "<mensagem da API>"
```
Derived from: `src/test/resources/features/Carts/SR05_GetCartsById.feature:1-17`.

**Checklist:** nome `SR<NN>_<Operacao><Dominio>.feature` · linha 1 `@regression @<Dominio>` · título de feature `Validate … API in different scenarios` · positivos e negativos (400/401/404 conforme a API, `project-context.md:306-311`) · contrato em todo cenário.

### Recipe: new step definition class
**When:** uma operação nova precisa de steps próprios.
**Copy from:** `src/test/java/br/com/marina/qa/stepsDefinitions/Carts/GetCartsByIdSteps.java:1-28`

1. Crie `src/test/java/br/com/marina/qa/stepsDefinitions/<Dominio>/<Operacao><Dominio>Steps.java`, pacote `br.com.marina.qa.stepsDefinitions.<Dominio>` (`Produts` para produtos).
2. Declare as dependências como `private final` e receba-as no construtor (PicoContainer injeta; sem `@Inject`). Se precisar de uma pré-condição de outro domínio, injete a classe de steps dele (ex.: `CreateProductsSteps`), como em `src/test/java/br/com/marina/qa/stepsDefinitions/Carts/CreateCartsSteps.java:21-29`.
3. Adicione `@Slf4j` se for logar.

```java
package br.com.marina.qa.stepsDefinitions.<Dominio>;

import br.com.marina.qa.context.ScenarioContext;
import br.com.marina.qa.services.<Dominio>.<Operacao><Dominio>Service;
import io.cucumber.java.en.And;
import io.cucumber.java.en.When;
import io.restassured.response.Response;

import static org.assertj.core.api.Assertions.assertThat;

public class <Operacao><Dominio>Steps {

    private final <Operacao><Dominio>Service <operacao><Dominio>Service;
    private final ScenarioContext context;

    public <Operacao><Dominio>Steps(<Operacao><Dominio>Service <operacao><Dominio>Service, ScenarioContext context) {
        this.<operacao><Dominio>Service = <operacao><Dominio>Service;
        this.context = context;
    }

    @When("I send a <METODO> request to the <recursos> endpoint with the created <recurso> id")
    public void send<Metodo><Recurso>RequestWithCreated<Recurso>Id() {
        Response response = <operacao><Dominio>Service.<metodo>(context.get<Recurso>Id());
        context.setResponse(response);
    }
}
```
Derived from: `src/test/java/br/com/marina/qa/stepsDefinitions/Carts/GetCartsByIdSteps.java:1-28`.

**Checklist:** campo `context` (dominante 13/17) · uma classe por operação · sem herança · sem estado estático · novos dados de domínio guardados em campos do `ScenarioContext` (adicione o campo lá e no `clearAll()` se criar um).

### Recipe: new API service
**When:** um endpoint/verbo novo, ou uma variante (sem id, sem auth) de um existente.
**Copy from:** `src/test/java/br/com/marina/qa/services/Carts/GetCartsByIdService.java:1-26` (GET por id) · `src/test/java/br/com/marina/qa/services/Carts/CreateCartsService.java:10-27` (POST com token)

1. Crie `src/test/java/br/com/marina/qa/services/<Dominio>/<Operacao><Dominio>Service.java`.
2. Uma operação HTTP por método público; variantes no mesmo service com sufixo `Without…` (`deleteCompletePurchaseWithoutAuthentication`).
3. Token, quando a rota é protegida, chega como parâmetro `String token`.
4. Não precisa registrar: PicoContainer cria a instância ao injetar no construtor dos steps.

```java
package br.com.marina.qa.services.<Dominio>;

import io.restassured.response.Response;
import lombok.extern.slf4j.Slf4j;

import static br.com.marina.qa.paths.Paths.BASE_URL;
import static br.com.marina.qa.paths.Paths.<RECURSO>_ENDPOINT;
import static io.restassured.RestAssured.given;

@Slf4j
public class <Operacao><Dominio>Service {

    public Response <metodo>(Object payload, String token) {
        Response response = given()
                .baseUri(BASE_URL)
                .basePath(<RECURSO>_ENDPOINT)
                .header("Authorization", token)
                .contentType("application/json")
                .body(payload)
                .when()
                .log().all()
                .<post|put|get|delete>();

        log.info("<Operação>. Status code: {}", response.getStatusCode());
        return response;
    }
}
```
Para rota com id: `.basePath(<RECURSO>_ENDPOINT + "/{id}")` + `.pathParam("id", id)` (`src/test/java/br/com/marina/qa/services/Carts/GetCartsByIdService.java:16-18`). Para listagem com query: `waitBeforeGet()` + `.queryParams(map)` (`src/test/java/br/com/marina/qa/services/Carts/GetCartsService.java:38-52`).
Derived from: `src/test/java/br/com/marina/qa/services/Carts/CreateCartsService.java:10-27`.

**Checklist:** `@Slf4j` + `log.info` do status (padrão escrito e dos services de Carts) · `.log().all()` antes do verbo · `baseUri(BASE_URL)` + constante de `Paths` · `contentType("application/json")` quando há body · sem asserts no service.

### Recipe: new data factory
**When:** um payload novo ou variações de payload (missing, null, empty, integer, formato, campo extra) para um endpoint.
**Copy from:** `src/test/java/br/com/marina/qa/factory/Products/PutProductsByIdFactory.java:12-148` (recente, completa)

1. Crie `src/test/java/br/com/marina/qa/factory/<Dominio>/<Operacao><Dominio>Factory.java`, ou adicione um método na factory existente da operação.
2. Classe `public final` com construtor privado vazio e métodos `public static`.
3. Caminho feliz com Faker pt-BR + UUID curto; variações a partir do válido com `toBuilder()`; tipo errado, `null` explícito e campo extra via `Map<String, Object>` (o `@JsonInclude(NON_NULL)` do model removeria `null`).

```java
package br.com.marina.qa.factory.<Dominio>;

import br.com.marina.qa.model.<Dominio>.<Operacao><Dominio>Model;
import com.github.javafaker.Faker;

import java.util.HashMap;
import java.util.Locale;
import java.util.Map;
import java.util.UUID;

public final class <Operacao><Dominio>Factory {

    private static final Faker FAKER = new Faker(new Locale("pt-BR"));

    private <Operacao><Dominio>Factory() {
    }

    public static <Operacao><Dominio>Model valid<Recurso>() {
        return <Operacao><Dominio>Model.builder()
                .<campo>(FAKER.<categoria>().<valor>() + " " + UUID.randomUUID().toString().substring(0, 8))
                .<campoNumerico>(FAKER.number().numberBetween(1, 1000))
                .build();
    }

    public static Object <recurso>WithEmptyField(String field) {
        <Operacao><Dominio>Model base = valid<Recurso>();
        return switch (field.toLowerCase()) {
            case "<campo>" -> base.toBuilder().<campo>("").build();
            default -> throw new IllegalArgumentException("Field not supported: " + field);
        };
    }

    public static Object <recurso>WithExtraUnknownFields() {
        Map<String, Object> payload = toMap(valid<Recurso>());
        payload.put("campo_desconhecido", "valor-extra");
        return payload;
    }

    private static Map<String, Object> toMap(<Operacao><Dominio>Model model) {
        Map<String, Object> map = new HashMap<>();
        map.put("<campo>", model.get<Campo>());
        return map;
    }
}
```
Derived from: `src/test/java/br/com/marina/qa/factory/Products/PutProductsByIdFactory.java:12-38`, `:89-99`, `:131-148`.

**Checklist:** nome do método diz a intenção (`missingField`, `updateWithNullField`) · dados únicos com UUID onde a API exige unicidade (email, nome de produto) · `IllegalArgumentException("Field not supported: " + field)` no `default` · nenhum literal de credencial.

### Recipe: new model
**When:** um body de request ou um conjunto de query params novo.
**Copy from:** `src/test/java/br/com/marina/qa/model/Products/PutProductsByIdModel.java:1-19` (body) · `src/test/java/br/com/marina/qa/model/Carts/GetCartsModel.java:1-19` (query)

1. Crie `src/test/java/br/com/marina/qa/model/<Dominio>/<Operacao><Dominio>Model.java`.
2. Campos `private`, nomes exatamente como a API (`nome`, `preco`, `idProduto`); em models de query, campos numéricos como `Object` para aceitar valores inválidos; o `_id` vira campo `id` e o service mapeia para `_id` (`src/test/java/br/com/marina/qa/services/Carts/GetCartsService.java:63-72`).

```java
package br.com.marina.qa.model.<Dominio>;

import com.fasterxml.jackson.annotation.JsonInclude;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

@Data
@Builder(toBuilder = true)
@NoArgsConstructor
@AllArgsConstructor
@JsonInclude(JsonInclude.Include.NON_NULL)
public class <Operacao><Dominio>Model {
    private String <campoTexto>;
    private Integer <campoNumerico>;
}
```
Derived from: `src/test/java/br/com/marina/qa/model/Products/PutProductsByIdModel.java:1-19`.

**Checklist:** as cinco anotações · campos `private` · nada de lógica no model.

### Recipe: new JSON schema
**When:** uma resposta com formato que nenhum schema existente cobre.
**Copy from:** `src/test/resources/schemas/Carts/get_cart_by_id_success.schema.json` (objeto) · `src/test/resources/schemas/Carts/get_cart_by_id_not_found.schema.json` (mensagem fixa)

1. Crie `src/test/resources/schemas/<Dominio>/<metodo>_<recurso>[_by_id]_<success|not_found|invalid>.schema.json` (snake_case).
2. Use draft-07, `title`, `required` e `additionalProperties: false`.
3. Referencie pelo caminho de classpath no step: `And The response contract should match "schemas/<Dominio>/<arquivo>.schema.json"` — sem código novo.

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "<Metodo> <recurso> <caso> response schema",
  "type": "object",
  "required": [
    "<campo>"
  ],
  "additionalProperties": false,
  "properties": {
    "<campo>": {
      "type": "string",
      "minLength": 1
    }
  }
}
```
Derived from: `src/test/resources/schemas/Common/message.schema.json:1-15`, `src/test/resources/schemas/Carts/get_cart_by_id_success.schema.json:1-12`.

**Checklist:** reutilize `Common/error_response`, `Common/message`, `Common/message_with_id` antes de criar · nome segue `<metodo>_<recurso>_<caso>` · `additionalProperties: false`.

### Recipe: new endpoint constant
**When:** um path que ainda não está em `Paths`.
**Copy from:** `src/test/java/br/com/marina/qa/paths/Paths.java:6-11`

1. Adicione `public static final String <NOME>_ENDPOINT = "/<rota>";` em `src/test/java/br/com/marina/qa/paths/Paths.java`.
2. Sub-rotas são concatenadas no service (`CARTS_ENDPOINT + COMPLETE_PURCHASE_ENDPOINT`, `src/test/java/br/com/marina/qa/services/Carts/DeleteCompletePurchaseService.java:15`); o `/{id}` é concatenado no service, não vira constante.

```java
    public static final String <NOME>_ENDPOINT = "/<rota-em-portugues>";
```
Derived from: `src/test/java/br/com/marina/qa/paths/Paths.java:9-11`.

**Checklist:** `UPPER_SNAKE_CASE` + `_ENDPOINT` · nunca host na constante · confira que o service usa a constante certa (ver Don't imitate: `DeleteCancelPurchaseService`).

### Reference tests
| Test | Why imitate it | Shows |
|---|---|---|
| `src/test/resources/features/Carts/SR05_GetCartsById.feature:4-31` — "Retrieve existing cart by ID - (GET /carrinhos/{_id})" + `src/test/java/br/com/marina/qa/stepsDefinitions/Carts/GetCartsByIdSteps.java` + `src/test/java/br/com/marina/qa/services/Carts/GetCartsByIdService.java` | O mais recente (2026-08-09, `e8d430f`), curto, todos os padrões dominantes: pré-condição encadeada, service com `@Slf4j` e log, step de condição com `switch ->`, asserts com `.as(...)`, schemas específicos de sucesso/not found/invalid | Pré-condição `I have a registered cart`, GET por id, asserts de detalhe, contrato |
| `src/test/resources/features/Products/SR05_PutProductsById.feature:12-25` — "Ensure update product API validates mandatory fields - (PUT /produtos/{_id})" + `src/test/java/br/com/marina/qa/stepsDefinitions/Produts/PutProductsByIdSteps.java:67-108` + `src/test/java/br/com/marina/qa/factory/Products/PutProductsByIdFactory.java` | Melhor exemplo da regra escrita de "um step parametrizado por condition" e de factory com todas as variações | Scenario Outline + `condition`, switch no step, factory com missing/null/empty/invalid/extra |

### Don't imitate
- `src/test/java/br/com/marina/qa/services/Carts/DeleteCancelPurchaseService.java:14,27` — usa `COMPLETE_PURCHASE_ENDPOINT` para cancelar compra; `CANCEL_PURCHASE_ENDPOINT` (`Paths.java:11`) nunca é usado.
- `src/test/java/br/com/marina/qa/services/Users/DeleteUsersService.java`, `PutUsersByIdService.java`, `services/Products/DeleteProductsService.java`, `PutProductsByIdService.java` — sem `@Slf4j` e sem log do status (contrariam a regra escrita).
- `src/test/java/br/com/marina/qa/stepsDefinitions/Users/DeleteUsersSteps.java:26` — `System.out.println`; `:50-55` — step de carrinho na classe de usuários.
- `src/test/java/br/com/marina/qa/stepsDefinitions/Users/GetUsersSteps.java:38-44` e `src/test/java/br/com/marina/qa/stepsDefinitions/Produts/GetProductsSteps.java:38-44` — `Map` montado no step.
- Literais de IDs/tokens inválidos em steps (`src/test/java/br/com/marina/qa/stepsDefinitions/Users/GetUsersByIdSteps.java:31-36`, `src/test/java/br/com/marina/qa/stepsDefinitions/Produts/DeleteProductsSteps.java:32,39`) — a regra escrita pede massa especial na factory (`_bmad/custom/bmad-testarch-automate.toml:40`); ⚠️ UNCERTAIN se o time quer migrar ou aceita (ver Uncertainties).
- Factories antigas sem construtor privado (`src/test/java/br/com/marina/qa/factory/Users/CreateUsersFactory.java`, `GetUsersFactory.java`, `PutUsersByIdFactory.java` — esta também sem `final`; `factory/Products/CreateProductsFactory.java`) e `switch` com `case "x":`/`break` — estilo da fase inicial.
- `src/test/java/br/com/marina/qa/factory/Products/CreateProductsFactory.java:141` — `productWithInvalidEmailFormat` (nome não corresponde ao que faz); `src/test/java/br/com/marina/qa/factory/Carts/CreateCartsFactory.java:36-42` — dois métodos idênticos.
- `src/test/java/br/com/marina/qa/context/ScenarioContext.java:18,43,45` — `testData`, `loginSteps` e `clearAll()` sem uso; não dependa deles.
- `src/test/java/br/com/marina/qa/model/Users/PutUsersByIdModel.java:15-18` — campos sem `private`.
- `src/test/resources/features/Users/SR01_CreateUsers.feature:14` — título com `(POST /login)` num cenário de `/usuarios`; `{id}` em vez de `{_id}` nos títulos de `Products/SR03` e `SR04`.
- `src/test/resources/features/Carts/SR04_GetCarts.feature:1` — tag de trabalho `@teste` na feature.
- `src/test/resources/schemas/Common/field_errors.schema.json` e `src/test/resources/schemas/Products/post_create_product_success.schema.json` — schemas sem uso em nenhum cenário (0 referências); o POST de produto valida contra `Common/message_with_id`.
- Exemplos de `project-context.md:217-239` (factory com instância e email/senha fixos) e `:440-447` (`new GetNewDomainService().get()` no step) — não refletem o código atual.
