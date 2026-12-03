# REL-55 — Exportar relatório de vendas

Como usuário do painel, quero exportar o relatório de vendas para analisar fora do sistema.

## Opções da exportação
- Formato: CSV, XLSX ou PDF.
- Período: Hoje, Últimos 7 dias, Últimos 30 dias ou Personalizado (data inicial e final).
- Agrupar por: Dia, Semana ou Mês.
- Perfis com acesso: Admin, Gestor e Analista.

## Regras
- R1 — PDF só pode ser gerado para períodos de até 31 dias. Acima disso o botão "Exportar" fica desabilitado e aparece "PDF disponível para até 31 dias".
- R2 — O período Personalizado não pode ter data final anterior à inicial ("A data final deve ser posterior à inicial") nem passar de 365 dias ("Período máximo de 365 dias").
- R3 — Analista não pode usar o período Personalizado (a opção não aparece para ele).
- R4 — Agrupar por Mês só fica disponível para períodos de 30 dias ou mais.
- R5 — O arquivo tem uma linha por grupo, com as colunas: período, pedidos, faturamento, ticket médio.
- R6 — Exportações com até 100 mil linhas de origem devem terminar em até 60 segundos.

## Tela
Painel > Relatórios > Vendas > botão "Exportar", que abre o modal com as opções acima.
