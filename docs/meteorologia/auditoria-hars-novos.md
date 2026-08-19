# Auditoria sanitizada dos HARs novos

Última revisão: 19/08/2026.

Esta auditoria consolida as capturas locais `todos.har` e `testes.har` e usa `diversas.har` apenas como referência histórica. Os HARs brutos não fazem parte do repositório: eles misturam fontes institucionais com cookies, tokens, dados pessoais, telemetria e sessões de outros aplicativos. Remover apenas cookies não produziria um arquivo seguro para publicação.

O resultado abaixo contém somente contratos lógicos e métricas agregadas. Não contém cabeçalhos, valores de query, corpos, URLs completas nem identificadores de sessão.

## Método e limites

- leitura offline do HAR 1.2 (`log.entries`);
- allowlist de Agritempo/Embrapa, ANA/SNIRH, NASA POWER, INMET e CPTEC;
- cálculo nearest-rank de p50/p95 sobre o tempo total registrado pelo HAR;
- tamanhos derivados de `response.content.size`;
- assets separados de chamadas de dados sempre que a distinção foi possível;
- latência e disponibilidade descrevem uma sessão de 19/08/2026, não SLA;
- `200` comprova somente a combinação observada, não licença, estabilidade ou acesso anônimo.

| Captura | Entradas | Uso nesta auditoria |
|---|---:|---|
| `todos.har` | 711 | Agritempo/Embrapa, NASA POWER e complemento ANA |
| `testes.har` | 250 | CPTEC e INMET |
| `diversas.har` | 1.481 | reconciliação com a auditoria anterior |

## Resultado executivo

| Fonte | Resultado novo | Qualidade do contrato | Desempenho observado | Decisão imediata |
|---|---|---|---|---|
| Agritempo mapas | 144 `GET`; 144 × `200` | endpoint interno oficial, autenticado | mapas nacionais p95 45 ms; estaduais p95 70 ms, máximo 1.052 ms | camada visual prioritária, após validar termos e legenda |
| Agritempo dados | 6 `GET`; cinco `200`, um `204` | JSON interno oficial, autenticado | p50 60 ms na família climática; máximo `GET` 166 ms | prioridade experimental; `204` vira `no_data` |
| ANA Hidroweb | 7 `GET 200` JSON | interno/institucional, autorização observada | p50 181 ms; máximo 606 ms | complemento; preferir Hidro Webservice documentado/OAuth |
| NASA POWER | Global/NetCDF `200`; visualização `500` | científico oficial; Point/Regional não comprovados | NetCDF 3,4 MB em 12.957 ms | somente batch/cache; fora do caminho síncrono |
| INMET | `/avisos/ativos` reconfirmado | endpoint interno oficial | 419–535 ms; 442 KB | contrato já coberto; não duplicar |
| CPTEC | nove GIFs + página de geada | download público visual | p50 77 ms; máximo 186 ms | conferência humana, sem OCR ou inferência numérica |

## Agritempo/Embrapa

A captura posterior resolve a lacuna de rede registrada em [`auditoria-diversas-har.md`](auditoria-diversas-har.md): o portal voltou a responder e revelou APIs funcionais de mapas e dados. O `503` anterior continua válido como evidência de indisponibilidade intermitente.

### Desempenho por contrato

| Família `GET` | n | Status/MIME | p50 | p95 | máximo | Tamanho mediano |
|---|---:|---|---:|---:|---:|---:|
| `/diario/nacional/{produto}` | 47 | `200` PNG | 41 ms | 45 ms | 49 ms | 108.680 B |
| `/diario/estadual/{uf}/{produto}` | 94 | `200` PNG | 51 ms | 70 ms | 1.052 ms | 138.488 B |
| `/estacao` | 2 | `200` JSON | 33 ms | 42 ms | 42 ms | 502 B |
| `/clima/{idEstacao}` | 2 | `200` JSON | 60 ms | 72 ms | 72 ms | 12.353 B |
| `/estatisticas-avancadas/{idEstacao}` | 1 | `200` JSON | 166 ms | 166 ms | 166 ms | 1.441 B |
| `/graficos/estacao/{id}/{inicio}/{fim}` | 1 | `204` | 36 ms | 36 ms | 36 ms | 0 B |
| altimetria estadual | 1 | `200` JPEG | 87 ms | 87 ms | 87 ms | 253.876 B |
| chuva histórica mensal | 2 | `200` GIF | 38 ms | 40 ms | 40 ms | 48.185 B |

O outlier de 5.668 ms pertenceu a uma preflight `OPTIONS`, não ao `GET` de dados. Uma preflight quinzenal respondeu `404` e outra foi interrompida sem status; isso não altera o fato de que os 144 `GET` cartográficos observados responderam `200`. Métricas de CORS e de carga útil devem ser separadas.

### Rotas e parâmetros comprovados

| Método e rota lógica | Parâmetros não sensíveis | Resultado |
|---|---|---|
| `GET /agritempo-mapas/v1/diario/nacional/{produto}` | produto no path | PNG |
| `GET /agritempo-mapas/v1/diario/estadual/{uf}/{produto}` | UF e produto no path | PNG |
| `GET /agritempo-mapas/v1/altimetria/estadual/{uf}` | `altaResolucao` | JPEG |
| `GET /agritempo-mapas/v1/chuva/historico/estadual/{uf}/media/mensal/{mes}` | UF e mês no path | GIF |
| `GET /agritempo-dados/v1/estacao` | `idMunicipio`, `uf` | array JSON |
| `GET /agritempo-dados/v1/clima/{idEstacao}` | `dataInicial`, `dataFinal` | array JSON |
| `GET /agritempo-dados/v1/estatisticas-avancadas/{idEstacao}` | agregador de temperatura mínima, operadores de ano/mês | array JSON |
| `GET /agritempo-dados/v1/graficos/estacao/{id}/{inicio}/{fim}` | agregadores de precipitação e temperatura | JSON ou `204` |

O JSON climático possui valores e flags `*_estimada`, mas a captura não comprova unidade nem metodologia. Campos `null` permanecem ausência; não podem virar zero. O `204` é `no_data`, preservando filtros e período.

Foram observados 47 códigos cartográficos nos âmbitos nacional e estadual, cobrindo geada, precipitação, temperatura, SPI, evapotranspiração, estiagem, irrigação, manejo e outras camadas. Exemplos: `GEAD48ABC`, `GEAD120DEF`, `PREC24`, `TMIN96`, `SPI01` e `SPI24`. Esses códigos não são unidade ou probabilidade. Legenda, data-base, rodada/validade, natureza e atribuição precisam ser confirmadas antes de uso decisório.

### Acesso e estabilidade

O portal obteve credencial transitória e as chamadas `GET` à API da Embrapa enviaram autorização. A captura não prova que esse fluxo seja destinado a integração de terceiros. Até teste isolado e revisão dos termos:

- classificar como endpoint interno oficial autenticado;
- nunca reutilizar credencial do HAR;
- manter segredo somente em memória;
- distinguir `401`/`403`, `204`, timeout, `5xx` e schema drift;
- não registrar cabeçalhos, URL completa ou corpo;
- impedir coleta persistente se o uso não for autorizado.

## ANA/SNIRH

A captura nova reconfirmou sub-bacia por bacia, rio com `idBacia`, município por estado e as rotas paginadas `/dadosHistoricos` e `/estacaotelemetrica` com `codigoBacia`, `estadoCodigo`, `tipoEstacao`, `page` e `size`.

Ainda não foram comprovados os nomes HTTP para código/nome da estação, município selecionado, rio selecionado, responsável e operadora. As sete chamadas novas usaram autorização. Para integração estável, prefira o Hidro Webservice documentado/OAuth quando houver equivalência; mantenha o Hidroweb interno como superfície frágil de descoberta.

## NASA POWER

`GET /api/application/zones/global` respondeu NetCDF com 3.407.872 B em 12.957 ms. Uma rota de visualização respondeu `500` depois de 11.891 ms. Assets dominam a contagem bruta de 66 requisições; não devem ser tratados como contratos de dados.

Point e Regional não foram capturados com sucesso. O Global é apropriado para job assíncrono com cache, checksum e validação de variável, unidade, dimensões e `cell_methods`. A falha da visualização não demonstra falha da API científica.

## INMET e CPTEC

O `testes.har` reconfirmou `/avisos/ativos` do INMET em duas chamadas `200`, de 441.917 B e 419–535 ms. Como o contrato já está descrito na auditoria anterior, a captura não justifica outro adaptador.

Os GIFs CPTEC incluem saídas de modelo e mínimas observadas. Servem para conferência visual com atribuição e data, não como fonte numérica primária. Não aplicar OCR nem converter cor/classe em percentual de confiança.

## Regras de qualidade e carregamento

1. Separar `observed`, `forecast`, `alert`, `climatology` e `no_data`.
2. Registrar fonte, produto, unidade confirmada, área, data de referência, rodada/validade e instante de coleta.
3. Preservar `null` e nunca preencher lacuna automaticamente.
4. Servir imagens, payloads nacionais e NetCDF por cache/fluxo assíncrono quando puderem bloquear a interface.
5. Definir timeout pela cauda e pelo perfil, não apenas pela mediana.
6. Retry somente para operação idempotente e falha transitória, com orçamento total e respeito a `Retry-After`.
7. Medir p50/p95/p99, tamanho, idade do dado, cache hit, `no_data`, autenticação e schema drift.
8. Nunca prometer SLA, precisão ou licença que o HAR não comprovou.

## Classificação final

| Item | Classificação |
|---|---|
| Agritempo mapas e JSON | funcional e prioritário, porém autenticado/interno; validar antes de integrar persistentemente |
| ANA catálogos/paginação observados | funcional, complementar e frágil; contrato documentado tem preferência |
| NASA Global/NetCDF | funcional para batch |
| NASA Point/Regional | incompleto/não comprovado |
| INMET avisos e CPTEC GIF | redundantes com documentação existente; úteis como confirmação |
| assets, páginas editoriais e tráfego privado | não razoável para integração e excluído do derivado |

As validações restantes estão em [`plano-har.md`](plano-har.md). O próximo passo é detalhar o contrato Agritempo e testar o acesso isolado sem reutilizar credencial capturada.
