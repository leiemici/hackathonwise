# Conab PROHORT — Preços Diários no Atacado

## Contexto

Comparação de preços diários de hortigranjeiros no atacado entre centrais de abastecimento. A tabela principal apresenta o preço mais recente disponível de cada central e a série histórica apresenta médias diárias.

O catálogo observado contém 48 produtos e 43 centrais. Consulte [o catálogo sanitizado](../../data/prohort-options.json).

## Contrato-base

```http
POST https://pentahoportaldeinformacoes.conab.gov.br/pentaho/plugin/cda/api/doQuery
Content-Type: application/x-www-form-urlencoded;charset=UTF-8
X-Requested-With: XMLHttpRequest
```

| Campo | Valor |
|---|---|
| `path` | `/home/PROHORT/precoDia.cda` |
| `outputIndexId` | `1` |
| `pageSize`, `pageStart` | `0` |

Assim como no SIAGRO, `doQuery` sem sessão respondeu `401`. O coletor precisa abrir uma sessão no recurso Pentaho `:home:PROHORT:precoDia.wcdf` e reutilizar os cookies antes das consultas CDA.

## Endpoints lógicos (`dataAccessId`)

| ID | Parâmetros | Retorno observado |
|---|---|---|
| `MDXproduto` | — | membro MDX e rótulo de 48 produtos |
| `MDXceasa` | — | membro MDX e rótulo de 43 centrais |
| `SQLceasasComDados` | `paramproduto[]` | relação produto/central/preço; retornou zero linhas na captura inicial |
| `MDXceasaCol` | `paramceasaTodos[]` | cabeçalhos de centrais com sua última data disponível |
| `MDXprecoProduto` | produtos e centrais | matriz produto/unidade × último preço por central |
| `MDXprecoProdutoUnico` | `paramprodutoUnico[]`, centrais | série diária por central |

Os parâmetros de seleção são repetidos no formulário, não uma string separada por vírgulas:

```text
paramproduto=[Produto].[ABACATE]
paramproduto=[Produto].[ABACAXI]
paramceasaTodos=[Ceasa].[CEAGESP - SAO PAULO]
```

## Semântica das datas

Não existe um único `data=` no contrato observado.

- `MDXceasaCol` devolve a última data disponível individualmente por central dentro do nome da coluna.
- `MDXprecoProduto` associa cada preço à data específica daquela central.
- `MDXprecoProdutoUnico` retorna uma dimensão `Dia` e valores por central; foram observadas 1.410 datas de `01/06/2022` a `19/08/2026`.
- Datas ausentes em uma central aparecem como `null`; elas não devem ser preenchidas com o último preço sem uma regra explícita do consumidor.

Na coleta de 19/08/2026, 41 das 43 centrais tinham última data em 2026, uma em 2025 e uma em 2023. Logo, “preço mais recente” significa mais recente **por central**, não cotação nacional do dia.

## Desempenho e carregamento

Tempos observados no HAR:

| Consulta | Tempo aproximado | Tamanho decodificado/registrado |
|---|---:|---:|
| catálogos `MDXproduto`/`MDXceasa` | 117–152 ms | 1,9–2,7 KB |
| `MDXceasaCol` | 122–126 ms | 1,6–1,8 KB |
| `MDXprecoProduto` | 51–241 ms | 11–13 KB |
| `MDXprecoProdutoUnico` | 2,24–2,30 s | 535–545 KB |

O carregamento integral do painel levou cerca de 6,6 s na validação. Para integração, aguarde a conclusão de cada resposta CDA; não use um `sleep` fixo como garantia. Recomenda-se timeout de pelo menos 15 s e cache da série histórica.

## Schema dinâmico

`MDXprecoProduto` e `MDXprecoProdutoUnico` criam uma coluna por central. O consumidor deve ler `metadata[].colName` e mapear cada posição de `resultset`; não deve codificar previamente 43 colunas fixas.
