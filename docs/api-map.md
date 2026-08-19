# Mapeamento das APIs de cotação

Auditoria realizada em 19/08/2026 a partir dos HARs fornecidos e de navegação headless com Playwright no [painel Preço Agropecuário](https://portaldeinformacoes.conab.gov.br/home/preco-agropecuario).

## Resultado executivo

O painel da Conab não expõe uma API REST convencional. Ele usa a API CDA do Pentaho, com um único endpoint e seleciona a consulta por `dataAccessId`. A auditoria ao vivo enumerou **106 produtos**, **145 combinações produto × nível** e **nenhuma combinação sem classificação**. O catálogo completo está em [`data/conab-options.json`](../data/conab-options.json).

O HAR da Ceagesp registra outra integração, independente da Conab: `POST https://ceagesp.gov.br/cotacoes`, parametrizada por grupo e data.

> “A opção existe no filtro” não garante cotação no mês corrente. Algumas séries são históricas e o próprio painel informa que, a partir de 2026, não há preços municipais. O catálogo comprova cobertura dos filtros; disponibilidade temporal deve ser consultada por combinação.

## Conab / Pentaho CDA

### Endpoint

```http
POST https://pentahoportaldeinformacoes.conab.gov.br/pentaho/plugin/cda/api/doQuery
Content-Type: application/x-www-form-urlencoded;charset=UTF-8
X-Requested-With: XMLHttpRequest
```

Campos comuns:

| Campo | Valor/função |
|---|---|
| `path` | `/home/SIAGRO/PrecoMedio.cda` |
| `dataAccessId` | Identifica a consulta lógica |
| `outputIndexId` | `1` nos exemplos observados |
| `pageSize`, `pageStart` | Paginação; o painel usa `0` |
| `sortBy`, `paramsearchBox` | Ordenação e busca, geralmente vazios |

A resposta CDA tem o formato:

```json
{
  "metadata": [{"colName": "...", "colType": "String", "colIndex": 0}],
  "resultset": [["valor", 1.23]],
  "queryInfo": {"totalRows": "1"}
}
```

No HAR, o conteúdo aparece com `encoding: base64`; depois de decodificado é JSON UTF-8. Os valores mojibake como `GRÃƒÆ’OS` são artefato de codificação do HAR e não devem ser enviados. Use `EM GRÃOS`, em UTF-8.

### Descoberta dos filtros

| `dataAccessId` | Parâmetros específicos | Finalidade |
|---|---|---|
| `PRODUTO2` | nenhum | Lista todos os produtos (observado ao vivo; ausente do HAR fornecido) |
| `nivelComercializacao` | `paramproduto` | Níveis válidos para o produto |
| `Classificacao` | `paramproduto`, `paramnivelComercializacao` | Classificações válidas |
| `Agrupamento` | `paramproduto` | Grupo do produto |
| `Grandeza` | produto, nível, classificação | Unidade/grandeza (`kg`, `l`, etc.) |
| `dataInicialCalendario` | produto/classificação/nível formatados | Limite inicial da série |
| `dataFinalCalendario` | produto/classificação/nível formatados | Limite final da série |
| `semana_data_inicial` | `paramdata_semana` | Limite inicial semanal |
| `semana_data_final` | `paramdata_semana` | Limite final semanal |

Os níveis encontrados ao vivo foram:

| Nível | Produtos com essa opção |
|---|---:|
| `PREÇO RECEBIDO P/ PRODUTOR` | 89 |
| `ATACADO` | 29 |
| `VAREJO` | 26 |
| `PREÇO PAGO PELO PRODUTOR` | 1 (CEBOLA) |

O quarto nível é uma lacuna importante em relação ao exemplo de milho do HAR.

### Consultas de números, gráficos, mapa e tabela

| `dataAccessId` | Saída observada | Principais parâmetros |
|---|---|---|
| `MediaPrecoRegiao` | Série por região e média nacional | produto, nível, classificação, região, visão, linhas/colunas MDX |
| `MediaPrecoUF` | Série por UF da região | produto, nível, classificação, região, mês-ano, visão |
| `RankingPrecoMedioUF` | Ranking por UF | produto, nível, classificação, mês-ano, visão |
| `MediaPrecoMapaUF` | Valores usados no mapa do Brasil | produto, nível, classificação, mês-ano, visão |
| `RankingPrecoMedioMunicipio` | Ranking municipal | anteriores + `paramufMunicipio` |
| `MediaPrecoMapaMunicipio` | Camada municipal do mapa | anteriores + `paramufMunicipio` |
| `PrecoMunicipio` | Tabela mensal municipal | anteriores + `paramufMunicipio` |
| `PrecoMunicipioSemanal` | Tabela semanal municipal | anteriores + tipo de tabela e intervalo semanal |

Valores estruturais observados:

- `paramtipoVisao`: `MENSAL` ou `SEMANAL`.
- `parammesAnoUF`: membro MDX, por exemplo `[Ano Mes].[Mes-Ano].[JUL-2026]`.
- `paramufMunicipio`: membro MDX, por exemplo `[UF].[Regiao].[CENTRO-OESTE]`.
- `paramlinhaRegiao`: `[Ano Mes].[Mes-Ano].Members` na visão mensal.
- `paramtipoTabelaMunicipioSemanal`: `Preco Medio Comercializado` ou `Preco Medio KG`.

### Exemplo reproduzível

Use [`scripts/audit_conab.py`](../scripts/audit_conab.py). Ele abre primeiro o painel público com Playwright e executa as consultas dentro da sessão do iframe.

Uma chamada `curl` isolada ao `doQuery`, sem inicializar a sessão Pentaho, retornou **HTTP 401** na validação. Portanto cookies/sessão, CORS e as credenciais públicas embutidas pelo próprio portal são detalhes de implementação, não um contrato estável. Não copie um `JSESSIONID` do HAR: ele expira. Para produção, inicialize uma sessão nova, use cache, limite de taxa, timeout e detecção de mudança de schema.

## Ceagesp

### Endpoint observado

```http
POST https://ceagesp.gov.br/cotacoes
Content-Type: application/x-www-form-urlencoded

cot_grupo=LEGUMES&cot_data=10%2F08%2F2026
```

Exemplos presentes no HAR:

| Grupo | Data |
|---|---|
| `DIVERSOS` | 05/08/2026 |
| `LEGUMES` | 10/08/2026 |
| `VERDURAS` | 12/08/2026 |
| `PESCADOS` | 07/08/2026 |

A resposta é HTML comprimido no tráfego capturado, não JSON. O HAR contém bytes de conteúdo comprimido sem representação textual reutilizável; portanto ele comprova o contrato de requisição, mas não permite documentar com segurança o schema das linhas retornadas. Uma captura com “preserve log” e conteúdo descomprimido, ou a exportação da resposta, completaria essa parte.

## Cobertura e limites da validação

- Confirmado via Playwright: iframe correto, modos mensal/semanal, todos os produtos, níveis e classificações dependentes.
- Confirmado por teste negativo: `doQuery` sem a sessão criada pelo painel responde 401.
- Confirmado pelos HARs: 16 `dataAccessId` da Conab para filtros e visualizações, e quatro exemplos de grupos Ceagesp.
- Descoberto apenas ao vivo: `PRODUTO2`, 106 produtos e o nível `PREÇO PAGO PELO PRODUTOR` para cebola.
- Não certificado como dado atual: cada combinação em cada período/região/município. Isso exigiria uma varredura histórica custosa e o painel já declara ausência municipal a partir de 2026.
- Não tratado como API: Google Analytics, Sentry, Datadog, Facebook, Cloudflare RUM, Split e sockets do ambiente de captura.

## Próximos passos recomendados

1. Criar um adaptador próprio que esconda MDX/Pentaho atrás de rotas estáveis.
2. Persistir catálogo e cotações com timestamp de coleta e provenance.
3. Validar `metadata` antes de converter `resultset` posicional em objetos.
4. Implementar cache e backoff para não sobrecarregar os portais públicos.
5. Obter uma resposta Ceagesp descomprimida para fechar o parser e o schema de itens.
