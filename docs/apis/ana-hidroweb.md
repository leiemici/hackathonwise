# ANA/SNIRH — Hidroweb e Hidro Webservice

## Contexto

A ANA oferece dados de estações pluviométricas e fluviométricas por duas superfícies distintas:

1. **Hidro Webservice**: contrato documentado em OpenAPI 3.0.1, com OAuth;
2. **Hidroweb interno**: endpoints usados pelo portal SNIRH, observados com autorização e sem garantia pública de estabilidade.

Quando houver equivalência funcional, prefira o Hidro Webservice documentado.

## Viabilidade de uso

**Status:** `VIÁVEL COM CREDENCIAL` pelo Hidro Webservice; `BAIXA PRIORIDADE` pelo Hidroweb interno.

O contrato OpenAPI/OAuth possui possibilidade real de produção. O Hidroweb interno e o `ArcGIS export` ficam como superfícies auxiliares: são mais frágeis ou menos eficientes que o serviço documentado e o `MapServer query`.

## Hidro Webservice documentado

- especificação: `https://www.ana.gov.br/hidrowebservice/api-docs`;
- versão observada: OpenAPI 3.0.1;
- operações publicadas: 24;
- autenticação: fluxo OAuth em `/EstacoesTelemetricas/OAUth/v1`;
- uso: chuva, nível e vazão de estações.

O cadastro/credencial resolve acesso; capturar token de uma sessão alheia não é uma alternativa válida.

## Hidroweb interno

Base observada: `https://www.snirh.gov.br/hidroweb/rest/api`.

### Catálogos dependentes

| Método e rota | Dependência |
|---|---|
| `GET /subbacia/bacia/{codigoBacia}` | bacia selecionada |
| `GET /rio` | `idBacia` e, quando aplicável, `idSubbacia` |
| `GET /municipio/estado/{estadoCodigo}` | Estado selecionado |

### Estações e históricos

| Método e rota | Parâmetros comprovados | Resposta |
|---|---|---|
| `GET /dadosHistoricos` | `codigoBacia`, `codigoSubbacia`, `estadoCodigo`, `operando`, `tipoEstacao`, `page`, `size` | JSON paginado |
| `GET /estacaotelemetrica` | `codigoBacia`, `estadoCodigo`, `tipoEstacao`, `page`, `size` | JSON paginado |
| `GET /documento` | `page`, `size` e ordenação | metadados de documentos |
| `GET /documento/download/files` | estação/tipo e opções de arquivo | download binário |

A paginação segue o formato Spring, com `content`, `totalElements` e `totalPages`. Na sessão observada, históricos somaram 648 itens/130 páginas de cinco; estações telemétricas, 92 itens/19 páginas.

Os nomes HTTP de filtros para código/nome da estação, rio selecionado, município selecionado, responsável e operadora não foram comprovados. A existência do campo na interface não autoriza inventar seu query parameter.

## ArcGIS REST

Mapas institucionais também usaram `MapServer/{layer}/query`. Para integração estruturada, prefira:

- `where` para filtro;
- `returnIdsOnly` ou `returnCountOnly` na descoberta;
- `returnGeometry` conforme a necessidade;
- `outFields` e `orderByFields`;
- `resultOffset` e `resultRecordCount` para paginação;
- `f=json` ou `f=pbf`.

`export` e tiles são renderizações; não substituem feições/vetores de `query`.

## Desempenho observado

Medições de 19/08/2026; não representam SLA.

| Família | Amostra | Latência |
|---|---:|---:|
| chamadas JSON reconfirmadas | 7 × `200` | p50 181 ms; máximo 606 ms |
| históricos paginados | sessão anterior | mediana 235 ms; p95 277 ms |
| telemetria paginada | sessão anterior | mediana 314 ms; p95 342 ms |
| ArcGIS `query` | 6 | mediana 419 ms; p95 1.896 ms |
| ArcGIS `export` | amostra da sessão | mediana 4.211 ms; p95 4.462 ms |

## Regras de integração

1. Preferir o contrato OpenAPI/OAuth quando cobrir o caso de uso.
2. Tratar o Hidroweb interno como superfície frágil e autenticada.
3. Paginar explicitamente; não presumir que a primeira página é o catálogo completo.
4. Distinguir metadado de documento, download binário e dado analítico.
5. Confirmar estabilidade e licença do serviço específico antes de prometer integração permanente.
