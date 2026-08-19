# CEMADEN — Plataforma de Entrega de Dados (PED)

## Contexto

A Plataforma de Entrega de Dados do CEMADEN oferece dados de PCDs, incluindo chuva acumulada e séries ambientais por estação.

## Viabilidade de uso

**Status:** `VIÁVEL COM CREDENCIAL`.

É uma das candidatas mais fortes para produção porque possui Swagger e fluxo de autenticação definidos. A pendência é operacional — cadastro/token e medição de limites —, não descoberta de endpoint.

### Classificação e descoberta

- classe: **API documentada com credencial**;
- Swagger: `https://sws.cemaden.gov.br/PED/api/ui/swagger.json`;
- versão observada: Swagger 2.0, PED 2.0.2;
- base: `https://sws.cemaden.gov.br/PED/rest/`;
- operações publicadas: 15;
- autenticação: JWT obrigatório em parâmetro `token`.

A especificação fica em `/PED/api/ui/swagger.json`; `/PED/api/swagger.json` respondeu `404` na verificação de 19/08/2026.

## Autenticação

O fluxo documentado obtém token em `/controle-token/tokens`. O cliente deve manter o JWT apenas pelo tempo necessário e nunca gravá-lo em log, fixture ou URL persistida.

## Endpoints relevantes

Todos os contratos abaixo são `GET` sob a base `/PED/rest/`.

| Rota | Uso | Parâmetros obrigatórios |
|---|---|---|
| `/pcds-cadastro/cidades` | municípios com estação | `token` |
| `/pcds-cadastro/estacoes` | estações do município | `token`, `codibge` |
| `/pcds-acum/acumulados-recentes` | chuva acumulada recente | `token`, `codibge` |
| `/pcds-acum/acumulados-historicos` | série histórica de acumulados | `token`, `codibge` |
| `/pcds/dados_pcd` | dado ambiental por estação/período | `token`, `codigo`, `rede`, `inicio`, `fim` |
| `/pcds/pcds-dados-pg` | leitura paginada | `token` e controle de página |
| `/controle-paginacao/pagina` | navegação de volume paginado | parâmetros definidos no Swagger |
| `/controle-agendamento/*` | requisições de volume elevado | conforme operação escolhida |

Datas usam `aaaaMMddHHmm`. Volumes grandes devem usar paginação ou agendamento, não uma única chamada síncrona.

## Limites

- O Swagger `200` comprova documentação, não uma credencial ativa.
- Latência, limites de taxa, cobertura e atualização não foram medidos nesta revisão.
- O mapa interativo do portal não substitui o contrato PED.
- Termos de uso devem ser confirmados antes de redistribuição ou uso comercial.
