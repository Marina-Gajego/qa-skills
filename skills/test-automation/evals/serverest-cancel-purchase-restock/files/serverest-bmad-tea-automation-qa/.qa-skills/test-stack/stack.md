<!-- qa-skills:test-stack-stack v2 -->
# Stack and execution
Index: `../test-stack.md`

## Suite: api
Type: API · path: `src/test/java/br/com/marina/qa/` (código) + `src/test/resources/features/` (Gherkin) + `src/test/resources/schemas/` (contratos)

### Stack
| Item | Value | Evidence |
|---|---|---|
| Language | Java 17 (source/target) | `pom.xml:12-13`, `pom.xml:118` |
| Runtime / toolchain | JDK 17 — Temurin no CI; localmente sem arquivo de toolchain (`.sdkmanrc`, `.tool-versions`, `.java-version`: none found) | `.github/workflows/test.yml:19`, `.github/workflows/test.yml:35`, `docs/wiki/setup-local-ambiente-de-teste.md:7` |
| Package manager / build tool | Maven, sem Maven Wrapper (`mvnw`: none found). Versão do Maven ⚠️ UNCERTAIN — não declarada (o "Maven 3.11.0+" de `project-context.md:20` é na verdade a versão do `maven-compiler-plugin`, `pom.xml:116`) | `pom.xml` |
| Test framework(s) | Cucumber 7.15.0 (`cucumber-java`, `cucumber-junit-platform-engine`, `cucumber-picocontainer`) sobre JUnit Platform Suite 1.10.1; `junit-jupiter` 5.10.2 declarado mas sem nenhum `@Test` no código (`grep '@Test'`: 0) | `pom.xml:32-58`, `pom.xml:25-30` |
| Test runner | Maven Surefire (versão padrão do Maven — plugin não declarado no pom, ⚠️ UNCERTAIN qual versão) executando a classe `@Suite` `RunnerTest` com engine `cucumber` | `src/test/java/br/com/marina/qa/runner/RunnerTest.java:10-12`, `pom.xml:111-129` |
| Assertion library | AssertJ 3.25.1 (`assertThat`) + `matchesJsonSchemaInClasspath` do REST Assured para contrato | `pom.xml:73-77`, `pom.xml:103-108` |
| Other test libraries | HTTP: REST Assured 5.4.0 · Contrato: `json-schema-validator` 5.4.0 · DI: PicoContainer (cucumber-picocontainer 7.15.0) · Dados: JavaFaker 1.0.2, commons-lang3 3.14.0 · Serialização: jackson-databind 2.17.0 · Boilerplate: Lombok 1.18.30 (annotation processor) · Log: slf4j-api 2.0.7 + logback-classic 1.4.14 | `pom.xml:18-108`, `pom.xml:119-125` |
| Reporting | Plugins Cucumber: `pretty`, `html:target/cucumber-report.html`, `json:target/cucumber-report.json`, `timeline:target/timeline`; Surefire em `target/surefire-reports/` | `src/test/java/br/com/marina/qa/runner/RunnerTest.java:17-23`, `README.md:168-175` |
| Lint / format | none found (sem checkstyle, spotless, `.editorconfig` ou formatter configurado); CI tem job "Lint / Compile" que só roda `mvn -B clean test-compile` | `.github/workflows/test.yml:23-40` |
| BDD | Gherkin em inglês (sem header `# language`), 16 `.feature`, glue `br.com.marina.qa.stepsDefinitions`, features em `classpath:features` | `src/test/java/br/com/marina/qa/runner/RunnerTest.java:12-16` |
| Default tag filter | `@regression` fixado no runner via `FILTER_TAGS_PROPERTY_NAME` | `src/test/java/br/com/marina/qa/runner/RunnerTest.java:25-28` |
| Non-test dependencies | `jackson-databind`, `assertj-core`, `slf4j`, `logback`, `commons-lang3` e `javafaker` estão sem `<scope>test</scope>` (escopo compile), ao contrário do que diz `project-context.md:36` | `pom.xml:60-101` |

### How to run
Commands come from the repo (scripts, README, CI, build files); they were **not executed**. Todos exigem a API ServeRest acessível em `BASE_URL` (padrão `http://localhost:3000`, ver `environment-and-data.md`).

| Goal | Command | Evidence |
|---|---|---|
| Install | `mvn -B clean test-compile` (baixa dependências e compila; não há passo de install separado) | `.github/workflows/test.yml:40` |
| Run all | `mvn test` (roda `RunnerTest`, que já filtra `@regression` — 16/16 features têm `@regression`) · ou `mvn test -Dcucumber.filter.tags="@regression"` · ou `mvn -Dtest=br.com.marina.qa.runner.RunnerTest test` | `README.md:143-151`, `docs/wiki/setup-local-ambiente-de-teste.md:38` |
| Run one file / test | Por ID de cenário: `mvn test -Dcucumber.filter.tags="@USERS-001"` (montado a partir das tags de ID existentes, mesma sintaxe do README; mesma ⚠️ UNCERTAIN da linha abaixo sobre o override do filtro). Por arquivo: `mvn test -Dcucumber.features=src/test/resources/features/Login/SR01_Login.feature` (standard Cucumber JUnit Platform CLI, not documented in repo). No IDE: executar o cenário pelo plugin Cucumber | `src/test/resources/features/Users/SR01_CreateUsers.feature:5` |
| Run by tag / group | `mvn test -Dcucumber.filter.tags="@Login"` (também `@Users`, `@Products`, `@Carts`, `@teste`); combinação `"@regression and @Login"`. ⚠️ UNCERTAIN se `-Dcucumber.filter.tags` realmente substitui o `@regression` fixado em `@ConfigurationParameter` no `RunnerTest` (no JUnit Platform Suite parâmetros explícitos da anotação podem ter precedência sobre system properties) — o CI depende disso para a matriz por domínio | `README.md:153-166`, `project-context.md:338-339`, `.github/workflows/test.yml:96`, `src/test/java/br/com/marina/qa/runner/RunnerTest.java:25-28` |
| Debug / headed / UI mode | Executar `br.com.marina.qa.runner.RunnerTest` no IntelliJ (modo debug do IDE); logs de request saem no console via `.log().all()` dos services | `docs/wiki/setup-local-ambiente-de-teste.md:27-33` |
| Open report | Abrir `target/cucumber-report.html` (ou `target/timeline/index.html`) no navegador após a execução | `README.md:168-175` |

### Structure
```
./
├── pom.xml                                   # build Maven único, todas as dependências
├── src/test/java/br/com/marina/qa/
│   ├── context/          # ScenarioContext — estado compartilhado do cenário (1)
│   ├── factory/<Dominio>/        # builders de massa de dados (9) — nova factory vai aqui
│   ├── model/<Dominio>/          # DTOs Lombok de request/response (9) — novo model vai aqui
│   ├── paths/            # Paths.java — BASE_URL e constantes de endpoint (1) — novo endpoint vira constante aqui
│   ├── runner/           # RunnerTest.java — suíte JUnit Platform + Cucumber (1)
│   ├── services/<Dominio>/       # uma classe por operação HTTP (16) — novo service vai aqui
│   └── stepsDefinitions/<Dominio>/  # step definitions por operação + Commons (17) — novos steps vão aqui
│       └── Commons/      # CommonsSteps: status code, mensagens, contrato, JSON malformado
└── src/test/resources/
    ├── features/<Dominio>/   # Login, Users, Products, Carts (16) — nova feature vai aqui
    ├── schemas/<Dominio>/    # JSON Schemas por domínio + Common (19) — novo schema vai aqui
    └── swagger.json          # OpenAPI 3.0.0 da ServeRest (referência; não é lido por nenhum código)
```
Domínios usados como pasta: `Carts`, `Login`, `Products`, `Users` — exceto `stepsDefinitions/Produts/` (grafia diferente, ver `conventions.md`). Fora da suíte e ignorados nas contagens: `_bmad/`, `_bmad-output/` (gitignored), `.claude/`, `.agents/`, `.github/agents/`, `.idea/`.
