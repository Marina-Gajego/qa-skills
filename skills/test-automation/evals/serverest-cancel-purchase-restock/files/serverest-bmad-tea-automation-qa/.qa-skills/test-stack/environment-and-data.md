<!-- qa-skills:test-stack-environment-and-data v2 -->
# Environment, data and CI
Index: `../test-stack.md`

## Shared
### App under test
- **Como os testes chegam à API**: `Paths.BASE_URL` = system property `base.url` → env `BASE_URL` → `http://localhost:3000` (`src/test/java/br/com/marina/qa/paths/Paths.java:5`); todos os services usam `baseUri(BASE_URL)`.
- **Como subir localmente** (documentado no repo de testes; o código do produto não está disponível — layout C): `npx serverest@latest` ou `docker run -p 3000:3000 paulogoncalvesbh/serverest:latest` (`README.md:119-137`); variante com nome de container `docker run -d --name serverest -p 3000:3000 paulogoncalvesbh/serverest:latest` e parada com `docker stop serverest && docker rm serverest` (`docs/wiki/setup-local-ambiente-de-teste.md:21-25`, `:47-53`). Pré-requisitos: Java 17, Maven, Docker (`docs/wiki/setup-local-ambiente-de-teste.md:7`).
- **Produto**: ServeRest, API pública de estudos — repositório https://github.com/ServeRest/ServeRest, documentação https://serverest.dev (`README.md:109-117`). Contrato OpenAPI 3.0.0 versionado em `src/test/resources/swagger.json` (versão `2.X.X`, 9 paths / 16 operações), não lido por nenhum código.
- ⚠️ UNCERTAIN se os testes alguma vez rodam contra outro ambiente além de `localhost:3000` (ex.: `https://serverest.dev`): três cenários assertam mensagens que contêm `http://localhost:3000` literalmente (`src/test/resources/features/Products/SR05_PutProductsById.feature:130`, `src/test/resources/features/Users/SR03_DeleteUsersById.feature:27`, `src/test/resources/features/Users/SR05_UpdateUsersById.feature:86`) e falhariam em outro host. ❓ ver Uncertainties.
- A imagem é sempre `:latest` (README e CI) — sem versão fixa do produto (`.github/workflows/test.yml:63`).

### Configuration and environments
Sem arquivos de configuração por ambiente (sem `.properties`, `junit-platform.properties`, `.env`, profiles Maven: none found). O ambiente é escolhido só pela URL:
- `mvn test -Dbase.url=<url>` ou `BASE_URL=<url> mvn test` (prioridade nessa ordem, `src/test/java/br/com/marina/qa/paths/Paths.java:5`; `project-context.md:277-286` (written)).

| Variable | Used in | Purpose | Required? |
|---|---|---|---|
| `base.url` (system property) | `src/test/java/br/com/marina/qa/paths/Paths.java:5` | URL base da API; tem precedência sobre `BASE_URL` | não (default `http://localhost:3000`) |
| `BASE_URL` (env) | `src/test/java/br/com/marina/qa/paths/Paths.java:5`, `.github/workflows/test.yml:20` | URL base da API; no CI = `http://localhost:3000` | não (default `http://localhost:3000`) |
| `cucumber.filter.tags` (system property) | `README.md:150`, `.github/workflows/test.yml:96` | Filtro de tags na linha de comando (ver ⚠️ em `stack.md` sobre o override do `@regression` do runner) | não |
| `JAVA_VERSION` (env, só CI) | `.github/workflows/test.yml:19` | Versão do JDK no `setup-java` (`17`) | só no CI |
| `CUCUMBER_TAGS` (env, só CI) | `.github/workflows/test.yml:95` | Tag da matriz de domínio repassada ao Maven | só no CI |

Arquivos com segredo: none found — a suíte não usa credenciais pré-existentes (cada cenário cria seu usuário). `_bmad/custom/config.user.toml` existe localmente e é gitignored (`_bmad/custom/.gitignore:1`, `.gitignore:58`) — configuração pessoal do BMad, não usada pelos testes.

### CI
GitHub Actions, `.github/workflows/test.yml`:
- **Triggers**: push e pull_request em `main`/`develop`; agendado `0 2 * * 0` (domingo 02:00 UTC); `concurrency` cancela execuções anteriores da mesma ref (`.github/workflows/test.yml:3-16`).
- **Jobs**: `lint` ("Lint / Compile": `mvn -B clean test-compile`, `:23-40`) → `test` (matriz `fail-fast: false` por domínio `@Login`, `@Users`, `@Products`, `@Carts`; service container `paulogoncalvesbh/serverest:latest` na porta 3000; espera `curl $BASE_URL/usuarios` até 30×2s; `mvn -B clean test -Dcucumber.filter.tags="$CUCUMBER_TAGS"`, `:42-96`) → `burn-in` (só em PR e schedule: `@regression` 3 vezes seguidas, `:110-154`) → `report` (sempre; escreve resumo em `$GITHUB_STEP_SUMMARY`, `:168-190`).
- **Toolchain**: Temurin JDK 17 com cache Maven (`actions/setup-java@v4`, `:32-37`); `ubuntu-latest`.
- **Artefatos**: `test-reports-<Dominio>` e `burn-in-reports` com `target/cucumber-report.html`, `target/cucumber-report.json`, `target/timeline/`, `target/surefire-reports/`, retenção 30 dias (`:98-108`, `:156-166`).
- Sem sharding além da matriz por domínio; sem publicação de relatório HTML (listado como melhoria futura, `README.md:219`).

## Suite: api
### Test data
- **Criação**: toda massa principal é criada via API no próprio cenário, por steps `Given` que usam factories + services e assertam `201`: usuário (`src/test/java/br/com/marina/qa/stepsDefinitions/Users/CreateUsersSteps.java:28-43`), usuário não admin (`:52-67`), produto (exige usuário admin autenticado, `src/test/java/br/com/marina/qa/stepsDefinitions/Produts/CreateProductsSteps.java:34-52`), carrinho (exige produto, `src/test/java/br/com/marina/qa/stepsDefinitions/Carts/CreateCartsSteps.java:85-104`).
- **Geração**: JavaFaker `Locale("pt-BR")` para nome, email, senha, produto, preço, quantidade; unicidade com UUID curto (email `<primeironome>.<uuid8>@qa.com`, `src/test/java/br/com/marina/qa/factory/Users/CreateUsersFactory.java:24-32`; nome de produto `<productName> <uuid8>`, `src/test/java/br/com/marina/qa/factory/Products/CreateProductsFactory.java:21`).
- **Valores inválidos fixos**: IDs `"abcdef1234567890"` (inexistente, 16 chars), `"invalid@id#chars"`, `"123456abcde123yhgdri"` (longo demais), `"ABC123DEF456GHI7"` (produto inexistente, `src/test/java/br/com/marina/qa/factory/Carts/CreateCartsFactory.java:33`); tokens inválidos `"invalid-token-12345"` / `"invalidtoken123456"`; token vazio `""` para "sem token" — na maioria como literais dentro dos steps (ver `architecture.md` → Deviations).
- **Dados guardados para os asserts**: campos tipados no `ScenarioContext` (`userId`, `email`, `password`, `userNome`, `administrador`, `productId`, `productName`, `productPreco`…, `cartId`, `cartPrecoTotal`…) (`src/test/java/br/com/marina/qa/context/ScenarioContext.java:20-40`).
- **Arquivos de massa**: none found (sem JSON/CSV de dados; `schemas/` são contratos, não massa).
- **Limpeza**: none found — nenhum cenário apaga o que criou (sem `@After`); usuários, produtos e carrinhos se acumulam na instância do ServeRest. No CI cada job sobe um container novo; localmente a massa fica até o container ser removido. ⚠️ UNCERTAIN se isso é intencional — note que a própria API recusa excluir usuário com carrinho e produto em carrinho (`src/test/resources/features/Users/SR03_DeleteUsersById.feature:51`, `src/test/resources/features/Products/SR03_DeleteProducts.feature:44`), o que dificultaria uma limpeza simples.

### Authentication
- `POST /login` com email/senha do usuário criado no cenário (`LoginFactory.validCredentials(context.getEmail(), context.getPassword())`, `src/test/java/br/com/marina/qa/stepsDefinitions/Login/LoginSteps.java:64-77`); o token vem do campo `authorization` da resposta e é guardado com `context.setAuthToken(token)` (`:79-85`).
- Step de entrada: `Given I have an authenticated user` = criar usuário admin (`administrador: "true"`) + login + guardar token (`src/test/java/br/com/marina/qa/stepsDefinitions/Users/CreateUsersSteps.java:45-50`). Produtos e carrinhos dependem dele.
- Endpoints protegidos recebem o token como parâmetro do service e enviam `.header("Authorization", token)` (7 services: Create/Put/Delete de produtos, Create e Delete de carrinhos).
- Sem credenciais fixas, env vars ou arquivos de credencial; nenhum segredo no repo. Para testar sem auth: `context.setAuthToken("")` (`src/test/java/br/com/marina/qa/stepsDefinitions/Produts/CreateProductsSteps.java:77-80`) ou método de service `…WithoutAuthentication()` (`src/test/java/br/com/marina/qa/services/Carts/DeleteCompletePurchaseService.java:25-35`).
- Observação: os logs de `CreateUsersSteps` imprimem email e senha gerados (`src/test/java/br/com/marina/qa/stepsDefinitions/Users/CreateUsersSteps.java:42`) — são dados Faker descartáveis, não segredos.
