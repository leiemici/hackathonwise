# APIs agropecuárias — índice técnico

Última revisão: 19/08/2026.

Este repositório documenta contratos HTTP de fontes agropecuárias. Uma interface pública, um endpoint interno, uma API documentada e um download estático são superfícies diferentes; cada integração precisa respeitar a classificação indicada.

## Preços e comercialização

| Fonte | Contexto | Granularidade | Resposta | Acesso direto sem sessão |
|---|---|---|---|---|
| [Conab SIAGRO](apis/conab-siagro.md) | Preços agropecuários por nível de comercialização | mensal/semanal; região, UF e município | JSON CDA | Não: `401` |
| [Conab PROHORT](apis/conab-prohort.md) | Preços diários de hortigranjeiros no atacado das Ceasas | produto × central × dia | JSON CDA | Não: `401` |
| [Ceagesp `/cotacoes`](apis/ceagesp-cotacoes.md) | Pesquisa da capital/ETSP, com menor, comum e maior | categoria × data × classificação | HTML | Sim: `200` |
| [IEA-SP](apis/iea-sp.md) | Preços recebidos, preços médios e levantamento subjetivo | produto × região × período | HTML/POSTback | Stateful: token/`VIEWSTATE` |

Consulte também [Qualidade, proveniência e interpretação](data-quality.md) antes de comparar ou agregar valores entre fontes.

## Clima, hidrologia e risco

| Fonte | Contexto | Resposta principal | Acesso observado | Uso recomendado |
|---|---|---|---|---|
| [Agritempo](apis/agritempo.md) | mapas e séries agroclimáticas | PNG/JPEG/GIF e JSON | endpoint interno autenticado | experimental; validar termos e legenda |
| [INMET](apis/inmet.md) | previsão, avisos, estações, radar e mapas | JSON e imagens | avisos anônimos; demais superfícies internas | consulta municipal e observações |
| [ANA/SNIRH](apis/ana-hidroweb.md) | estações, históricos e telemetria | JSON paginado e arquivos | Hidro Webservice documentado com OAuth; Hidroweb interno | séries de chuva, nível e vazão |
| [CEMADEN PED](apis/cemaden-ped.md) | PCDs e chuva acumulada | JSON | API documentada com token | observações e acumulados por município |
| [NASA POWER](apis/nasa-power.md) | dados científicos históricos | NetCDF | download oficial observado | processamento assíncrono em lote |
| [CPTEC/INPE Geada](apis/cptec-geada.md) | prognóstico e mínima observada | GIF | download público | conferência visual, não dado numérico |
| [MAPA/CKAN ZARC](apis/zarc-ckan.md) | descoberta de datasets de zoneamento | JSON CKAN | anônimo | localizar recursos oficiais |
| [INPE Queimadas](apis/inpe-queimadas.md) | focos de incêndio | CSV/KML | download público | ingestão periódica de arquivos |

## Pontes de sessão nas fontes de preço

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
- Separar observação, previsão/modelo, alerta, climatologia e ausência de dados.
- Preservar unidade, área, data de referência, rodada/validade e instante da coleta.
- Processar payloads nacionais, imagens e NetCDF fora do caminho síncrono quando puderem bloquear a interface.
- Não transformar cor, ícone ou categoria em probabilidade sem campo e metodologia explícitos.

## Evidências publicáveis

- [Catálogo SIAGRO](../data/conab-options.json): 106 produtos e 145 combinações produto × nível.
- [Catálogo PROHORT](../data/prohort-options.json): 48 produtos, 43 centrais e datas mais recentes observadas.
- Métricas de latência e tamanho ficam no documento da respectiva fonte e descrevem a sessão observada, não um SLA.
- Os HARs brutos permanecem ignorados pelo Git por conterem cookies, cabeçalhos, parâmetros transitórios e telemetria.

## Classificação de abertura

“Painel público” e “API pública documentada” não são sinônimos:

- SIAGRO e PROHORT disponibilizam dados oficiais ao público, mas o CDA observado é um endpoint interno do painel, dependente de sessão e sem contrato público/versionado localizado.
- `/cotacoes` da Ceagesp aceita POST anônimo, mas é uma rota HTML de formulário, sem schema JSON ou garantia formal de estabilidade.
- Nenhuma dessas três superfícies de preço deve ser apresentada como API aberta oficial. Nos contratos ambientais, a classificação varia por provedor e está registrada em cada documento.
- Responder `200` comprova apenas a combinação observada; não comprova licença, estabilidade, precisão ou acesso anônimo permanente.
