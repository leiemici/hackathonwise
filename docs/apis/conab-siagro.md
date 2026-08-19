# Conab SIAGRO — Preço Agropecuário

## Contexto

Séries de preços agropecuários em diferentes níveis de comercialização. O contrato cobre visão mensal ou semanal, agregações nacional/regional/estadual, rankings, mapas e tabelas municipais.

Não confundir com o PROHORT: SIAGRO inclui produtos agropecuários amplos e a dimensão `nível de comercialização`; PROHORT compara hortigranjeiros no atacado entre Ceasas.

## Viabilidade de uso

**Status:** `VIÁVEL COM SESSÃO GERENCIADA`.

Há possibilidade real para consultas selecionadas, mas o CDA é interno, requer sessão própria e apresentou cauda de 10,1 s. Use cache, timeout adequado e validação de schema; não trate como API anônima estável.

## Contrato-base

```http
POST https://pentahoportaldeinformacoes.conab.gov.br/pentaho/plugin/cda/api/doQuery
Content-Type: application/x-www-form-urlencoded;charset=UTF-8
X-Requested-With: XMLHttpRequest
```

Campos comuns:

| Campo | Valor |
|---|---|
| `path` | `/home/SIAGRO/PrecoMedio.cda` |
| `dataAccessId` | consulta lógica descrita abaixo |
| `outputIndexId` | `1` |
| `pageSize`, `pageStart` | `0` no painel |
| `sortBy`, `paramsearchBox` | normalmente vazios |

O `doQuery` sem sessão retornou `401`. O cliente deve inicializar a sessão pelo recurso público do painel e manter os cookies; credenciais e cookies capturados não são contrato estável.

## Descoberta e filtros

| `dataAccessId` | Parâmetros | Retorno/contexto |
|---|---|---|
| `PRODUTO2` | — | 106 produtos |
| `nivelComercializacao` | `paramproduto` | níveis válidos do produto |
| `Classificacao` | produto, nível | classificações válidas |
| `Agrupamento` | produto | agrupamento do produto |
| `Grandeza` | produto, nível, classificação | unidade física |
| `dataInicialCalendario` | campos `*Formatado` | limite inicial disponível |
| `dataFinalCalendario` | campos `*Formatado` | limite final disponível |
| `semana_data_inicial` | `paramdata_semana` | limite semanal inicial |
| `semana_data_final` | `paramdata_semana` | limite semanal final |

Níveis observados: `PREÇO RECEBIDO P/ PRODUTOR`, `ATACADO`, `VAREJO` e `PREÇO PAGO PELO PRODUTOR` (somente cebola na captura).

## Dados e visualizações

| `dataAccessId` | Contexto |
|---|---|
| `MediaPrecoRegiao` | série por região e média nacional |
| `MediaPrecoUF` | série das UFs de uma região |
| `RankingPrecoMedioUF` | ranking estadual do período |
| `MediaPrecoMapaUF` | valores para mapa estadual |
| `RankingPrecoMedioMunicipio` | ranking municipal |
| `MediaPrecoMapaMunicipio` | valores para mapa municipal |
| `PrecoMunicipio` | tabela mensal municipal |
| `PrecoMunicipioSemanal` | tabela semanal municipal |

Parâmetros MDX relevantes:

- `parammesAnoUF`: `[Ano Mes].[Mes-Ano].[JUL-2026]`.
- `paramufMunicipio`: `[UF].[Regiao].[CENTRO-OESTE]`.
- `paramlinhaRegiao`: `[Ano Mes].[Mes-Ano].Members`.
- `paramtipoVisao`: `MENSAL` ou `SEMANAL`.
- `paramtipoTabelaMunicipioSemanal`: `Preco Medio Comercializado` ou `Preco Medio KG`.

## Limites conhecidos

- A própria interface informa ausência de preços municipais a partir de 2026.
- Combinação existente no catálogo não garante linha no período solicitado.
- Uma requisição observada demorou 10,1 s; não usar timeout agressivo.
- Resposta: `{metadata, resultset, queryInfo}`; no HAR o JSON está representado em base64.

## Proveniência e significado estatístico

A [página institucional de Preços Agropecuários da Conab](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/precos-agropecuarios/precos-agropecuarios) informa que a pesquisa é realizada sistematicamente há mais de 30 anos, com séries em todas as UFs e localidades, níveis de comercialização e produtos definidos por políticas públicas ou demandas técnicas.

O contrato observado nomeia a medida como `Preço Médio KG`, mas o HAR e a página institucional não especificam fórmula, ponderador, tamanho amostral ou intervalo de confiança. Assim:

- trate o valor como agregado oficial publicado pela Conab para o recorte selecionado;
- não o rotule como média simples ou ponderada sem obter a norma metodológica específica;
- não interprete como probabilidade, previsão, preço garantido ou cobertura censitária de todas as negociações;
- preserve produto, classificação, nível, unidade, localidade e período junto ao valor.
