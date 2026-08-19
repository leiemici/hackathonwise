# APIs de preços — índice técnico

Última revisão: 19/08/2026.

Este repositório documenta três contratos HTTP diferentes. Eles não devem ser tratados como uma única API.

| Fonte | Contexto | Granularidade | Resposta | Acesso direto sem sessão |
|---|---|---|---|---|
| [Conab SIAGRO](apis/conab-siagro.md) | Preços agropecuários por nível de comercialização | mensal/semanal; região, UF e município | JSON CDA | Não: `401` |
| [Conab PROHORT](apis/conab-prohort.md) | Preços diários de hortigranjeiros no atacado das Ceasas | produto × central × dia | JSON CDA | Não: `401` |
| [Ceagesp `/cotacoes`](apis/ceagesp-cotacoes.md) | Pesquisa da capital/ETSP, com menor, comum e maior | categoria × data × classificação | HTML | Sim: `200` |

Consulte também [Qualidade, proveniência e interpretação](data-quality.md) antes de comparar ou agregar valores entre fontes.

A camada de clima e risco — geada, seca, chuva intensa — está em [Fontes de clima e risco climático](meteorologia/fontes-clima-risco.md), com a mesma classificação de abertura aplicada aqui. As validações que ainda justificam tráfego controlado estão no [Plano pós-HAR](meteorologia/plano-har.md).

## A ponte necessária

Os dois painéis Conab são públicos para uso humano, mas o endpoint CDA não é uma API anônima aberta: uma chamada isolada a `doQuery` responde `401`. É necessário criar previamente uma sessão válida carregando o recurso Pentaho correspondente e reutilizar os cookies. Essa ponte de sessão é parte obrigatória de qualquer coletor.

Já `POST https://ceagesp.gov.br/cotacoes` aceitou uma requisição direta sem cookies e respondeu `200`, porém retorna uma página HTML, não JSON. O consumidor precisa validar se existe a tabela de resultados; `200` também é retornado para combinações sem dados.

## Regras comuns para integração

- Não reutilizar `JSESSIONID` de HAR; inicializar uma sessão nova.
- Preservar parâmetros repetidos (`paramproduto` e `paramceasaTodos`) como arrays no formulário.
- Tratar `metadata` como schema dinâmico e `resultset` como linhas posicionais.
- Diferenciar ausência (`null`) de preço zero.
- Registrar data da cotação, data da coleta e fonte separadamente.
- Aplicar timeout mínimo de 15 segundos, cache e backoff. Uma consulta SIAGRO observada levou 10,1 s; a maior consulta PROHORT levou 2,3 s.
- Não inferir atualidade pela data do sistema: no PROHORT, cada central possui sua própria última data disponível.

## Evidências sanitizadas

- [Catálogo SIAGRO](../data/conab-options.json): 106 produtos e 145 combinações produto × nível.
- [Catálogo PROHORT](../data/prohort-options.json): 48 produtos, 43 centrais e datas mais recentes observadas.
- Os HARs brutos permanecem ignorados pelo Git por conterem cookies, cabeçalhos e telemetria.

## Classificação de abertura

“Painel público” e “API pública documentada” não são sinônimos:

- SIAGRO e PROHORT disponibilizam dados oficiais ao público, mas o CDA observado é um endpoint interno do painel, dependente de sessão e sem contrato público/versionado localizado.
- `/cotacoes` da Ceagesp aceita POST anônimo, mas é uma rota HTML de formulário, sem schema JSON ou garantia formal de estabilidade.
- Nenhuma das três superfícies deve ser apresentada como API aberta oficial. Este repositório documenta contratos de rede observados e a ponte necessária para consumo responsável.
