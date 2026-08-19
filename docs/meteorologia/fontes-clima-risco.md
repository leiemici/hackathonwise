# Fontes de clima e risco climático — estado verificado

Última revisão: 19/08/2026. Todos os códigos HTTP desta página vieram de chamada real feita nesta data, não de documentação.

Objetivo desta camada: antecipar **geada, seca/estiagem, chuva intensa e vendaval** para reduzir perda na lavoura. Ela é complementar aos contratos de preço já documentados em [`../api-map.md`](../api-map.md).

> Nenhuma dessas fontes elimina risco agrícola. Alerta e modelo erram; a decisão de campo combina previsão, estação próxima, topografia, cultura e estágio fenológico.

## Classificação usada

O mesmo critério de [`../data-quality.md`](../data-quality.md) vale aqui. Quatro naturezas diferentes, que não devem ser tratadas como sinônimo:

| Classe | Significado |
|---|---|
| **API aberta anônima** | Contrato HTTP que responde sem credencial e devolve dado estruturado |
| **API documentada com credencial** | Especificação pública (Swagger/OpenAPI), mas exige token/cadastro |
| **Download público** | Arquivo estático (CSV, GIF, KML) servido direto, sem contrato de consulta |
| **Portal sem contrato** | Só interface; o contrato de rede precisa ser observado (HAR) e não tem garantia de estabilidade |

## Matriz verificada

| Fonte | Serve para | Classe | Verificação em 19/08/2026 |
|---|---|---|---|
| INMET — avisos meteorológicos | Geada, onda de frio, chuva intensa, vendaval, baixa umidade | API aberta anônima | `GET https://apiprevmet3.inmet.gov.br/avisos/ativos` → `200`, JSON, 441.917 bytes |
| INMET — avisos (RSS) | Mesma base, formato de feed | API aberta anônima | `GET .../avisos/rss` → `200 application/rss+xml` |
| CEMADEN — PED | Chuva acumulada e dados ambientais de PCDs | API documentada com credencial | Swagger 2.0 v2.0.2 em `https://sws.cemaden.gov.br/PED/api/ui/swagger.json` → `200`; 15 operações; `token` JWT obrigatório |
| ANA — Hidro Webservice | Chuva, nível e vazão de estações | API documentada com credencial | OpenAPI 3.0.1 em `https://www.ana.gov.br/hidrowebservice/api-docs` → `200`; 24 rotas; OAuth em `/EstacoesTelemetricas/OAUth/v1` |
| CPTEC/INPE — índice de geada | Prognóstico de geada e mínima observada | Download público | Página estática; imagens em `s1.cptec.inpe.br` → `200 image/gif` |
| Agritempo (Embrapa/Cepagri) | Geada, seca, chuva, temperatura, SPI, irrigação | Endpoint interno oficial autenticado | HAR posterior: 144 `GET 200` de mapas e seis `GET` de dados (cinco `200`, um `204`); contrato público/licença ainda não comprovados |
| ZARC — dados abertos MAPA | Janela de plantio por município e cultura | API aberta anônima | `GET https://dados.agricultura.gov.br/api/3/action/package_search?q=zarc` → `200` JSON (CKAN, sem chave) |
| INPE Queimadas | Focos de incêndio | Download público | `https://dataserver-coids.inpe.br/queimadas/queimadas/focos/csv/diario/Brasil/` → `200` (listagem de CSV) |
| CEMADEN — mapa interativo | Visualização | Portal sem contrato | `https://www.cemaden.gov.br/mapainterativo/` → `302` para gov.br → `403` |

O HAR unificado ampliou o mapeamento de INMET, ANA, NASA POWER e CPTEC. Consulte a [auditoria sanitizada do `diversas.har`](auditoria-diversas-har.md) para filtros, natureza das métricas e benchmark daquela sessão. Nela, Agritempo respondeu `503` após cerca de 21 s. Uma [captura posterior](auditoria-hars-novos.md) encontrou mapas e dados funcionais com autorização transitória. Em conjunto, as sessões demonstram disponibilidade intermitente e um contrato interno que ainda exige validação de acesso, termos, legenda e estabilidade.

## Correções a mapeamentos anteriores

Dois pontos do [levantamento de APIs do time](https://github.com/santanalc/lettuce/blob/main/docs/research/apis-publicas-auditoria.md) mudam com a verificação de hoje. Registrados aqui para não repetir o diagnóstico:

1. **CEMADEN tem, sim, API documentada.** A auditoria anterior registrou "portal responde, endpoints de dados não; sem API documentada". Existe Swagger publicado — *Plataforma de Entrega de Dados (PED)* 2.0.2, `basePath /PED/rest/`. O que falta não é documentação, é **credencial**: todo endpoint de dado exige `token` JWT obtido em `/controle-token/tokens`. A raiz `https://sws.cemaden.gov.br/` redireciona (`302`) para `/PED/api/ui/`, e o spec fica em `/PED/api/ui/swagger.json` — não em `/PED/api/swagger.json`, que responde `404`.
2. **O CKAN do MAPA continua anônimo.** A auditoria anterior anotou que "dados.gov.br passou a exigir chave". Isso vale para o portal federal; o CKAN do Ministério da Agricultura (`dados.agricultura.gov.br`) respondeu `200` a busca anônima. São instâncias distintas.

Uma fonte não coberta por aquele levantamento: **ANA/Hidro Webservice**, útil para chuva medida onde não há estação INMET próxima.

## INMET — avisos: contrato observado

Rota única e sem parâmetro: `GET https://apiprevmet3.inmet.gov.br/avisos/ativos`.

- Envie `User-Agent`. O INMET recusa **conexão** sem ele, e o erro não é HTTP — é de socket, o que confunde o diagnóstico.
- A resposta é um objeto com duas chaves: `hoje` e `futuro`. Não é uma lista.
- Campos por aviso: `id_aviso`, `codigo` (`urn:oid:`, padrão CAP), `descricao` (o tipo — ex. `Baixa Umidade`, `Chuvas Intensas`, `Tempestade`, `Vendaval`), `severidade` (`Perigo Potencial`, `Perigo`), `aviso_cor`, `data_inicio`/`hora_inicio`, `data_fim`/`hora_fim`, `poligono` (GeoJSON `Polygon` em string), `municipios`, `geocodes` (códigos IBGE separados por vírgula), `estados`, `riscos`, `instrucoes`, `alterado`, `encerrado`.
- **Filtre por `geocodes`, não por `municipios`.** O nome vem com UF concatenada e acento; o geocode IBGE é chave estável.
- `poligono`, `riscos` e `instrucoes` chegam como string, não como estrutura já desserializada.
- Payload é grande porque cada aviso carrega a lista inteira de municípios atingidos. Na amostra: 441.917 bytes, dos quais 16,7% são `geocodes` e 13,5% é o campo `icone` (PNG em base64). **Descarte `icone`.**
- Não existe rota por município: `/avisos/ativos/geocode/{id}`, `/avisos` e `/avisos/cap` respondem `404`. O filtro é do lado do cliente.
- Alertas de geada só aparecem quando emitidos; na amostra de 19/08/2026 os tipos ativos eram baixa umidade, chuva intensa, tempestade e vendaval. **Não trate ausência de aviso de geada como "sem risco"** — cruze com temperatura mínima medida.

## CEMADEN — como consumir

Fluxo obrigatório: autenticar em `/controle-token/tokens`, guardar o JWT e repassá-lo como parâmetro `token` em toda chamada.

Endpoints relevantes para risco agrícola (todos `GET`, sob `https://sws.cemaden.gov.br/PED/rest/`):

| Rota | Uso | Parâmetros obrigatórios |
|---|---|---|
| `/pcds-cadastro/cidades` | Municípios com estação na rede | `token` |
| `/pcds-cadastro/estacoes` | Estações do município | `token`, `codibge` |
| `/pcds-acum/acumulados-recentes` | Chuva acumulada recente | `token`, `codibge` |
| `/pcds-acum/acumulados-historicos` | Série de acumulados | `token`, `codibge` |
| `/pcds/dados_pcd` | Dado ambiental por estação e período | `token`, `codigo`, `rede`, `inicio`, `fim` |
| `/pcds/pcds-dados-pg` | Mesma leitura, paginada | `token` + paginação via `/controle-paginacao/pagina` |

Datas usam o formato `aaaaMMddHHmm`. Volume grande é servido por paginação ou por requisição agendada (`/controle-agendamento/*`), não por chamada única.

## CPTEC — índice de geada

A página `https://www.cptec.inpe.br/geada` é HTML estático: **não há API por trás**. O conteúdo é um conjunto de GIFs públicos, baixáveis direto:

- Prognóstico WRF: `https://s1.cptec.inpe.br/grafico/Modelos/WRF07/geada/press{H}.gif`, com `H` em `0, 12, 24, 36, 48, 60, 72`, mais `animado.gif`.
- Mínima observada por praça: `https://s1.cptec.inpe.br/grafico/Observados/portal_geada/tmin/{SIGLA}.gif` (ex. `SP`, `CG`, `PF`, `FL`).
- O link para `ftp.cptec.inpe.br/modelos/tempo/CRNG/GEADA/indice` que aparece na página responde `404`.

Consequência prática: é **imagem, não dado**. Serve para conferência visual humana, não para regra automática. Para número, use temperatura mínima medida (INMET/CEMADEN) e climatologia. O próprio CPTEC alerta que o modelo pode superestimar o indicativo de geada.

Observação de rede: `agricultura.cptec.inpe.br` não respondeu por HTTPS na verificação e respondeu na porta 80. Trate TLS instável como cenário previsto no coletor.

## Licença e uso

A página de conteúdo do CPTEC referencia licença **CC BY-ND 3.0** — atribuição obrigatória e sem obra derivada; redistribuir mapa alterado não é permitido sob esse termo. Para as demais fontes, verificar termo de uso antes de uso comercial: responder a `curl` não é concessão de licença.
