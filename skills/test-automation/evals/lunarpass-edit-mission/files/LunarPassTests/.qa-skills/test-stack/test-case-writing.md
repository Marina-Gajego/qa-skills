<!-- qa-skills:test-stack-test-case-writing v2 -->
# Test case writing
Index: `../test-stack.md`

## Shared
### Test-case documents
Todos em `docs/`, em pt-BR, gerados com apoio das skills de IA do repo (`README.md:63-67`). Nenhum é executável e **nenhum cobre o Mission Control**, que é a única área automatizada.
- `docs/backup/storefront-rfs.md` — documentação funcional do **Storefront**: por funcionalidade, "História de usuário", "Regras de negócio" e "Requisitos funcionais" numerados **por funcionalidade** (`RF-01`…`RF-05` em Busca, `RF-01`…`RF-03` em Mapa de Assentos etc. — o mesmo ID se repete entre funcionalidades) (`docs/backup/storefront-rfs.md:27-182`). Foi movido de `docs/` para `docs/backup/` em `89ca5ed`; `docs/casos-de-teste/RF01-busca-missoes-por-base-lunar.md:5` ainda cita `docs/storefront-rfs.md` (caminho antigo); as skills e o agente do repo já usam `docs/backup/` (`e7b1702`).
- `docs/storefront.md` — "Gherkin QA Design" do Storefront: análise com regras `R1`…`R10`, mapa de variantes, Gherkin declarativo em português escrito em Markdown (`**Dado**`, `**Quando**`, `**Então**`, `**E**`, `**Contexto:**`, `**Cenário:**`), cada cenário com `*Regra de origem: Rn*`, e perguntas para os Três Amigos (`docs/storefront.md:3-154`; grep: 10 linhas `**Cenário`). Não há arquivos `.feature`.
- `docs/casos-de-teste/RF01-busca-missoes-por-base-lunar.md` — casos de teste tradicionais: cabeçalho (Módulo, Funcionalidade, Requisito, Ambiente verificado, Data, origem), requisito citado, "Observações (comportamento real x documentação)" e um bloco por caso `## RF01-TC-NN — <título>` com tabela `Campo | Detalhe` (Requisito relacionado, Pré-condições, Dados de teste, Passos, Resultado esperado, Prioridade, Tipo) (`docs/casos-de-teste/RF01-busca-missoes-por-base-lunar.md:1-112`; 6 casos `RF01-TC-01`…`06`). Nome do arquivo: `{RF_ID sem hífen}-{slug}.md` (written: `.claude/skills/caso-de-teste-tradicional/SKILL.md:42`).
- `docs/sessoes-exploratorias/<AAAA-MM-DD>-<modulo>/` — relatórios de sessão exploratória (SBTM): `sessao.json` + `relatorio-sessao.docx` + evidências `.png` (written: `.claude/skills/teste-exploratorio/SKILL.md:129-130`). A sessão `2026-10-05-mission-control-cadastro` gerou os 2 defeitos que estão codificados na spec (ver `conventions.md` › Known defects). A sessão `2026-10-20-storefront-checkout/` (com `session.md`) não está versionada.

### Traceability
- none found para Jira/Xray/TestRail/Zephyr: nenhum título, tag ou anotação com chave externa; nenhum reporter de sincronização (`playwright.config.ts:22` usa só `html`).
- Única referência a requisito no código: o comentário e a mensagem de `test.fail` citam "RF-04" e a sessão exploratória de 05/10/2026 (`tests/MissionControlNew.spec.ts:401-405`). ⚠️ UNCERTAIN qual documento define esse RF-04 do Mission Control — o único RF-04 em `docs/` é do Storefront ("Apresentar as informações de cada missão", `docs/backup/storefront-rfs.md:41`).
- Os IDs `RF01-TC-NN` dos casos de teste não aparecem em nenhum teste automatizado.

## Suite: e2e
### Format
| Item | Value | Evidence |
|---|---|---|
| Format | code-only: títulos de `test()` são os casos de teste; sem `describe` | `tests/*.spec.ts` (0 `describe`) |
| Language | pt-BR em títulos, steps e mensagens esperadas | `tests/MissionControlLogin.spec.ts:11`, `tests/MissionControlNew.spec.ts:9` |
| Title / scenario pattern | Mission Control › Nova missão: `Não deve <ação> <condição>` (12/18) ou `Deve <ação/resultado> <condição>` (5/18), mais `Cadastrar uma missão com sucesso` (1/18). Login: `Login <condição> não deve logar` (7/8) + `Login com sucesso` (1/8). Setup: `Autenticar em Mission Control` | `tests/MissionControlNew.spec.ts`, `tests/MissionControlLogin.spec.ts`, `tests/auth.setup.ts:5` |
| Step titles | `test.step` com verbo no infinitivo + objeto, em todo teste (99 steps): `Validar …` 43, `Preencher …` 23, `Gerar massa de dados …` 16, `Salvar missão`/`Salvar a missão` 13, `Informar …` 2, `Clicar …` 1, `Não informar …` 1. Ordem típica: Gerar massa → Preencher → Salvar → Validar mensagem → Validar no banco | `tests/MissionControlNew.spec.ts:10-33` |
| Parametrized cases | `for … of` sobre array literal em volta de `test()`, com título em template string: `for (const price of [0, -5])` e array de objetos `{ scenario, departureDate, returnDate }` (2 laços, 4 testes gerados) | `tests/MissionControlNew.spec.ts:313-336`, `tests/MissionControlNew.spec.ts:361-376` |

Títulos típicos, como estão no código:
- `'Não deve cadastrar uma missão com o foguete acima de 80 caracteres'` (`tests/MissionControlNew.spec.ts:290`)
- `'Deve cadastrar a missão com o id em letras maiúsculas quando informado em minúsculas'` (`tests/MissionControlNew.spec.ts:199`)
- `` `Deve calcular a data de retorno 7 dias após a partida ${scenario}` `` (`tests/MissionControlNew.spec.ts:367`)
- `'Login com senha inválida não deve logar'` (`tests/MissionControlLogin.spec.ts:44`) — padrão diferente do arquivo de missões ❓

Contagem de testes: `MissionControlLogin.spec.ts` 8, `MissionControlNew.spec.ts` 18 declarações `test()` (20 testes em execução por causa dos 2 laços), `auth.setup.ts` 1 setup.

Técnicas de design declaradas e visíveis nos títulos: valores-limite (80/81 caracteres, preço 0,01, 0, -5), normalização de entrada (minúsculas, espaços nas pontas), duplo clique, datas extremas (virada do ano, ano bissexto, 9999-12-31) (`README.md:42`).

### Gherkin structure
n/a — no .feature files (o Gherkin de `docs/storefront.md` é documento para pessoas, não automação).

### From scenario to code
n/a — no .feature files.
