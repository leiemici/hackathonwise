# Mapeamento das APIs de clima, solo e produção

Auditoria realizada em 19/08/2026 chamando cada endpoint diretamente. Todos os códigos de resposta abaixo foram observados nesta data — nenhum foi copiado de documentação.

Complementa [`api-map.md`](api-map.md), que cobre cotações (Conab/Ceagesp). Aqui estão as fontes que sustentam **elegibilidade de cultura, calendário, risco climático e contexto de produção**.

## Resultado executivo

O eixo climático do MVP não depende de scraping nem de credencial. **Open-Meteo, NASA POWER, CPTEC/INPE, INMET, SoilGrids e IBGE respondem por REST público, sem chave e sem cadastro.** A única fonte indispensável que exige registro é o AgroAPI da Embrapa — a única base aberta em português com época de plantio do ZARC, cultivar, espaçamento e adubação por município.

Metade das "APIs de agricultura" citadas em listas populares está morta. OpenFarm, Trefle e OpenEPI foram testadas e não servem.

> Um alerta que vale para todo o eixo: **nenhuma previsão meteorológica alcança a janela de colheita do MVP.** Alface plantada em 19/08/2026 colhe entre 18/10 e 07/11. A previsão mais longa disponível vai até 02/09. Todo risco climático do ciclo é climatologia, nunca previsão.

## Fontes validadas — sem chave

| Fonte | Endpoint | HTTP | Papel no MVP |
|---|---|---|---|
| Open-Meteo | `api.open-meteo.com/v1/forecast` | 200 | Previsão de grade, umidade e temperatura de solo, ET₀ FAO-56, VPD |
| Open-Meteo Geocoding | `geocoding-api.open-meteo.com/v1/search` | 200 | Nome → lat/lon; resolveu o centroide de Jundiapeba |
| Open-Meteo Archive | `archive-api.open-meteo.com/v1/archive` | 200 | Série ERA5 desde 1940 |
| NASA POWER | `power.larc.nasa.gov/api/temporal/climatology/point` | 200 | **Climatologia do período de colheita** — ver nota abaixo |
| CPTEC/INPE | `servicos.cptec.inpe.br/XML/cidade/3306/previsao.xml` | 200 | Previsão municipal oficial de Mogi das Cruzes |
| INMET estações | `apitempo.inmet.gov.br/estacoes/T` | 200 | Rede de estações automáticas, leitura horária medida |
| INMET previsão | `apiprevmet3.inmet.gov.br/previsao/3530607` | 200 | Previsão por código IBGE, manhã/tarde/noite |
| SoilGrids classificação | `rest.isric.org/soilgrids/v2.0/classification/query` | 200 | Classe de solo — 16 de 16 municípios |
| IBGE SIDRA | `apisidra.ibge.gov.br/values/t/5457/...` | 200 | Produção Agrícola Municipal por cultura |
| IBGE Localidades | `servicodados.ibge.gov.br/api/v1/localidades` | 200 | Código IBGE canônico |

### Armadilhas de implementação observadas

| Fonte | Comportamento | Efeito se ignorado |
|---|---|---|
| INMET | Recusa conexão sem cabeçalho `User-Agent` | Falha de conexão, não HTTP 4xx — confunde o diagnóstico |
| CPTEC | XML em `ISO-8859-1` | Acentos corrompidos silenciosamente |
| CPTEC | Entregou **4 dias**, não 7 | Regra que assume horizonte de 7 dias fica sem cobertura nos dias 5–7 |
| IBGE SIDRA | Responde gzip sem `Accept-Encoding: gzip` | `UnicodeDecodeError` na primeira leitura |
| IBGE SIDRA | Lote grande de municípios excede o tempo limite | Uma chamada por município é mais confiável |

### Por que NASA POWER no lugar de MERGE/SAMeT

MERGE e SAMeT do INPE são grades NetCDF distribuídas por FTP/OPeNDAP. Extrair um ponto exige baixar a grade e processar — trabalho que não cabe no dia do evento e que adiciona uma dependência frágil.

A climatologia da NASA POWER cobre a mesma necessidade por REST JSON, sem chave, com perfil `community=AG`. Valores obtidos para o centroide de Jundiapeba:

| Mês | T2M (°C) | Tmáx | Tmín | Chuva (mm/dia) | UR (%) |
|---|---|---|---|---|---|
| AGO | 17,7 | 33,2 | 4,1 | 1,18 | 75,4 |
| SET | 19,5 | 38,2 | 4,0 | 2,25 | 74,3 |
| OUT | 20,9 | 38,9 | 8,7 | 3,42 | 76,5 |
| NOV | 21,1 | 35,9 | 10,4 | 5,03 | 79,8 |

Outubro e novembro são exatamente a janela de colheita das três culturas do MVP. No snapshot esses valores estão marcados `kind: "historical_context"` — contexto histórico, nunca previsão.

## Fontes que exigem cadastro

| Fonte | HTTP sem chave | Papel |
|---|---|---|
| **Embrapa AgroAPI** | 405 no endpoint de token (existe, aceita só POST) | Agritec: época de plantio ZARC, cultivar, espaçamento, adubação por município e cultura. SATVeg: NDVI/EVI por talhão. **É a única base aberta em português com recomendação agronômica brasileira.** |
| Pl@ntNet | 401 | Identificação de espécie por foto |
| Perenual | 404 na chave de demonstração | Guias de rega e luz — jardinagem em clima temperado, não serve para olericultura tropical |

## Fontes descartadas

| Fonte | Estado observado |
|---|---|
| SoilGrids `properties/query` | **Degradado.** 16 municípios testados sequencialmente, 4 tentativas com 20 s de intervalo: apenas 1 retornou. Os demais devolvem `mean: null`. Não é limite de requisição. |
| OpenEPI | Fora do ar — `530 Origin DNS error` do Cloudflare em todos os endpoints |
| OpenFarm | Descontinuado — redireciona para o repositório no GitHub |
| Trefle | Responde 401, mas o cadastro está parado desde 2021 |
| dados.gov.br (CKAN) | Passou a exigir chave — buscas anônimas retornam 401 |
| Cemaden | Portal responde, endpoints de dados não. Sem API documentada. |

## Custo

Todas as fontes desta página são gratuitas e não exigem cartão. O único custo externo do MVP é a chamada ao provedor de modelo de linguagem.

## Reproduzir

```bash
python3 scripts/build_climate_snapshot.py   # regenera o snapshot datado de Jundiapeba
python3 scripts/test_acceptance.py          # 25 checks determinísticos do handoff
python3 scripts/cv.py Jundiapeba --cultura Alface
```
