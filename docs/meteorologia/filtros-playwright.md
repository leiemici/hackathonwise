# Filtros de interface validados com Playwright

Última revisão: 19/08/2026. Charles Proxy desligado.

Esta auditoria complementa o [`diversas.har`](auditoria-diversas-har.md). Um controle visual só é tratado como parâmetro HTTP quando a interação produziu requisição identificável. Nenhum CAPTCHA, parâmetro antiabuso, `VIEWSTATE`, cookie ou token foi contornado.

> **Evidência posterior:** Agritempo voltou a responder em outra captura, com mapas e dados autenticados. A reconciliação está na [auditoria dos HARs novos](auditoria-hars-novos.md); repetir navegação ampla deixou de ser pendência.

## INMET

### Mapas e estações

O multiselect `estacao-entidade[]` oferece 19 redes. O ID identifica a camada, não sua qualidade:

| Rede | ID | Rede | ID |
|---|---:|---|---:|
| INMET | 1 | DECEA | 2 |
| CHM | 3 | ANA | 4 |
| INCT-Criosfera | 22 | INPE | 28 |
| SIMEPAR | 29 | CENSIPAM | 33 |
| SEMADESC-MS | 34 | CEMADEN | 35 |
| IAG/USP | 37 | SIMAGRO | 91 |
| Prefeituras | 93 | INEA | 94 |
| CGESP | 95 | CIIAGRO | 96 |
| EMPARN | 97 | Alerta Rio | 98 |
| PNI | 102 |  |  |

Filtros adicionais validados:

- região Brasil/N/NE/CO/SE/S;
- estação automática/convencional/todas;
- horário, diário, mensal, precipitação e extremos;
- data e hora `0000`–`2300` UTC;
- busca textual de estação;
- direção e velocidade do vento, rajada, precipitação, temperatura máxima/mínima/instantânea e umidade máxima/mínima/instantânea.

Catálogos comprovados: `/entidades`, `/regioes`, `/tipos/estacoes`, `/tipos/dados`, `/horarios`, `/atributos/horario/todas`, `/estacoes` e `/estacoes/search`.

Identificadores observados incluem `ventodir-I112-I113`, `precipitacao-I175`, `ventovel-I608`, `temperatura-I611/I612/I101`, `umidade-I617/I618/I105` e `ventovel-I111`. Preserve código, unidade, granularidade e horário.

### Radar, modelo e geada observada

- Radar: todos ou 29 radares; níveis `03km=1`, `05km=2`, `07km=3`, `10km=4`, `maxcappi=5`; hoje ou três dias anteriores. Catálogos `/radares` e `/radar/niveis`.
- Previsão numérica: precipitação dias 1–7 e acumulado de sete dias; Tmax, Tmin, Umax e Umin. São produtos/imagens, não probabilidades.
- Geada observada: data, estação `CONVENCIONAL`/`AUTOMATICA` e janela 0/5/10/15/20/30 dias. A consulta é protegida; nenhum token foi reproduzido.
- Satélite: Plotar/Animar/Limpar são controles visuais, não estatísticas.

### Previsão e avisos

| Interação | Requisição comprovada |
|---|---|
| autocomplete municipal | `GET /autocomplete/{prefixo}` |
| previsão municipal | `GET /previsao/{geocode}` |
| estação mais próxima | `GET /estacao/proxima/{geocode}` |
| aviso municipal | `GET /avisos/getByGeocode/{geocode}` |
| alertas gerais | `GET /avisos/ativos` |

Os dois primeiros dias têm manhã/tarde/noite; os posteriores são diários. No portal de avisos, Hoje e os quatro dias seguintes são filtrados no cliente sobre `avisos/ativos`, não por rota diária. Categorias, cores e ícones não representam probabilidade.

## ANA/SNIRH Hidroweb

Controles validados: tipo pluviométrica/fluviométrica/todas; código e nome da estação; bacia, sub-bacia e rio; Estado e município; operando; responsável; operadora; página e quantidade por página.

Dependências HTTP comprovadas:

```text
Bacia -> GET /subbacia/bacia/{codigoBacia}
Bacia/Sub-bacia -> GET /rio?idBacia=...&idSubbacia=...
Estado -> GET /municipio/estado/{estadoCodigo}
```

`/dadosHistoricos` e `/estacaotelemetrica` usam `page` e `size`; o HAR também comprovou `codigoBacia`, `codigoSubbacia`, `estadoCodigo`, `operando` e `tipoEstacao`. Código/nome da estação, rio, município, responsável e operadora existem na tela, mas seus nomes exatos no query string ainda exigem submissão mínima.

Documentos usam `/documento?page=0&size=5`, com ordenação por nome, descrição, data e tipo. O download usa `tipodocumento` e `forcenewfiles`; é arquivo binário, não resposta analítica.

### ArcGIS REST

Prefira `MapServer/{layer}/query` com:

- `where` para filtro;
- `returnIdsOnly`/`returnCountOnly` para fase barata de descoberta;
- `returnGeometry` — padrão observado `false`;
- `outFields` e `orderByFields`;
- `resultOffset`/`resultRecordCount` — lotes de 50/100;
- `spatialRel` e `f=json|pbf`.

A interface primeiro obtém contagem/IDs e depois registros paginados. `export` e tiles são imagens.

## NASA POWER DAV

Community e Temporal habilitam o multiselect Parameters:

1. Community: Renewable Energy (`RE`), Sustainable Buildings (`SB`) ou Agroclimatology (`AG`).
2. Single Point: Hourly/Daily/Monthly/Climatology; Regional não oferece Hourly.
3. Localização, parâmetros e formato completam os requisitos do Submit.

Single Point oferece resolução Standard/High, latitude/longitude, `LST`/`UTC`, altura do vento 10–300 m (padrão 10), superfície, correção de pressão 0–8.848 m (padrão zero) e JSON/CSV/ASCII/NetCDF.

Regional usa retângulo de quatro coordenadas e limite de área. Global comprovou `start`, `end`, `units=metric`, `format` e `user` em `/api/application/zones/global`. Visualize oferece variáveis, ciclos, zonas, heatmaps e anomalias; Reports oferece Windrose, Climate Design Conditions e Psychrometric Reports.

O nível temporal não prova se cada variável é média, soma ou extremo. Leia unidade e metadados (`cell_methods` no NetCDF). Os nomes HTTP de Point/Regional ainda não foram confirmados por submissão.

## CPTEC Geada

Não há checkbox ou rádio. Existem:

- análise `press0.gif`, previsões 12/24/36/48/60/72 h e animação;
- mínima observada em 17 praças: `UB`, `CJ`, `SP`, `CG`, `DO`, `CR`, `FL`, `SJ`, `LG`, `PA`, `FI`, `UR`, `RG`, `PF`, `SM`, `BA`, `BH`;
- Mais recente, 1 Dia antes e 2 Dias antes.

As interações trocam GIFs. Não há data livre, probabilidade ou API numérica. O download pode ser automatizado, mas a imagem não deve ser fonte principal de regra quantitativa.

## IEA-SP

| Página | Filtros | Natureza |
|---|---|---|
| Preços Diários Recebidos | 52 produtos; 41 EDRs; Estado SP; intervalo diário | POST AJAX, HTML parcial |
| Preços Médios | 102 produtos; período mensal | POSTback ASP.NET |
| Levantamento Subjetivo | 120 produtos; anos 2023–2025; EDR/RA/Estado; 41 regiões; busca; mapa RA/EDR | POSTback ASP.NET |

Os POSTbacks dependem de `VIEWSTATE` e validação de evento: automação stateful, não API pública estável. Preço médio e preço diário recebido pelo produtor não equivalem ao preço modal atacadista do PROHORT.

## Pendências antes de codificar

1. ANA: confirmar nomes HTTP de código/nome da estação, rio, município, responsável e operadora.
2. NASA Point/Regional: submeter uma variável e intervalo mínimos, interceptando a requisição sem baixar dataset grande.
3. Agritempo: testar acesso isolado permitido, termos, legenda, unidade e estabilidade sem reutilizar credencial capturada.

Até essas validações, os controles orientam a navegação e os contratos observados permanecem internos/experimentais; não constituem promessa de API pública estável.
