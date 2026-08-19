# Conab PROHORT — Preços Diários no Atacado

## Contexto

Comparação de preços diários de hortigranjeiros no atacado entre centrais de abastecimento. A tabela principal apresenta o preço mais recente disponível de cada central e a série histórica apresenta médias diárias.

O catálogo observado contém 48 produtos e 43 centrais. Consulte [o catálogo sanitizado](../../data/prohort-options.json).

## Viabilidade de uso

**Status:** `VIÁVEL COM SESSÃO GERENCIADA`.

O contrato e os catálogos permitem uso real, mas o CDA é interno e responde `401` isoladamente. Produção exige criar uma sessão nova no painel, validar `metadata` em cada resposta e aceitar custo de manutenção se o frontend mudar.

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

## O que o preço representa

Segundo a [Norma Conab 30.305](https://www.gov.br/conab/pt-br/acesso-a-informacao/institucional/atos-normativos/normas-da-organizacao/operacoes/30-305_norma_captacao_divulgacao_dados_comercializacao_20_9_23.pdf), o preço diário do SISPRD é o **preço modal**: o preço mais frequente observado para o produto naquele entreposto e dia. A pesquisa deve ocorrer diariamente ou nos dias de maior movimento, preferencialmente em três períodos de pico, abrangendo mercado do produtor e boxes. Cada Ceasa revisa os dados contra série histórica, sazonalidade e margens de variação antes do envio.

As unidades são normalizadas para R$/kg, R$/unidade ou R$/dúzia conforme o produto. Não é probabilidade, preço nacional, preço ao produtor nem média aritmética de todas as negociações.

Ao consultar `MDXprecoProdutoUnico`, envie um único `paramprodutoUnico`. Com vários produtos selecionados, o cubo pode agregar produtos e unidades diferentes, e a semântica do valor resultante não foi documentada oficialmente.

A norma prevê divulgação em até seis horas após o lançamento pela central e permite inserções retroativas. Portanto a data do registro e o momento de disponibilização podem diferir.

## Desempenho e carregamento

Tempos observados no HAR:

| Consulta | Tempo aproximado | Tamanho decodificado/registrado |
|---|---:|---:|
| catálogos `MDXproduto`/`MDXceasa` | 117–152 ms | 1,9–2,7 KB |
| `MDXceasaCol` | 122–126 ms | 1,6–1,8 KB |
| `MDXprecoProduto` | 51–241 ms | 11–13 KB |
| `MDXprecoProdutoUnico` | 2,24–2,30 s | 535–545 KB |

O carregamento integral do painel levou cerca de 6,6 s na validação. Para integração, aguarde a conclusão de cada resposta CDA; não use um `sleep` fixo como garantia. Recomenda-se timeout de pelo menos 15 s e cache da série histórica.

Na captura `penta.har` havia nove consultas CDA relevantes. A mediana global foi 148 ms e o p95 descritivo foi aproximadamente 2,28 s. A série histórica concentrou a espera no servidor: 2,24–2,30 s, contra 51–241 ms para as matrizes recentes. A amostra por consulta é de apenas duas repetições; esses números descrevem a sessão de 19/08/2026 e não constituem SLA.

## Completude e comportamento inesperado

Na matriz recente, `null` representou 4,31–4,50% das células. Na série histórica, 62,19–62,70% das células estavam ausentes. Essa esparsidade combina calendários diferentes, produtos não comercializados e defasagem entre centrais; não autoriza converter ausência em zero nem carregar o último preço adiante.

Uma interação removeu somente `CEAGESP-FRANCA` da seleção enviada (43 para 42 centrais), mas a resposta caiu de 43 para 37 colunas. Portanto, seleção enviada e colunas retornadas não têm correspondência 1:1 garantida. Leia `metadata` em toda resposta, compare-a ao catálogo solicitado e registre divergências.

O HAR também enviou os 48 produtos simultaneamente em `paramprodutoUnico`. O cubo devolveu números, mas não revelou a fórmula de uma eventual agregação entre produtos e unidades diferentes. Para preservar a semântica oficial de preço modal, consulte exatamente um produto por chamada histórica.

## Schema dinâmico

`MDXprecoProduto` e `MDXprecoProdutoUnico` criam uma coluna por central. O consumidor deve ler `metadata[].colName` e mapear cada posição de `resultset`; não deve codificar previamente 43 colunas fixas.

## Proveniência

Os dados são coletados pelas áreas técnico-operacionais das próprias Ceasas, corresponsáveis por integridade e fidedignidade. A Conab executa controles de admissibilidade e consistência, incluindo formato, duplicidade, códigos inválidos e valores destoantes frente à série e sazonalidade. Isso oferece governança oficial, mas não elimina atraso, ausência ou diferenças metodológicas locais.
