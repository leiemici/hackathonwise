# NASA POWER — dados científicos em lote

## Contexto

O NASA POWER fornece dados meteorológicos e energéticos científicos. A evidência observada nesta revisão cobre o download Global em NetCDF; as submissões Point e Regional não tiveram contrato HTTP funcional comprovado.

Base observada: `https://power.larc.nasa.gov`.

## Viabilidade de uso

**Status: VIÁVEL EM LOTE.** O download Global em NetCDF é um contrato funcional para processamento assíncrono e cache. A visualização que retornou `500` fica excluída do caminho de dados, e Point/Regional permanecem apenas como possibilidades até uma submissão bem-sucedida comprovar seus contratos finais.

## Contrato comprovado

```http
GET /api/application/zones/global
```

Parâmetros observados:

| Parâmetro | Semântica |
|---|---|
| `start`, `end` | intervalo temporal |
| `units` | sistema de unidades; `metric` foi observado |
| `format` | formato de saída |
| `user` | identificação exigida pelo fluxo observado |

A chamada Global respondeu `200` com NetCDF de 3.407.872 B em 12.957 ms. Esse perfil é adequado para job assíncrono e cache, não para o caminho interativo.

## Point e Regional

A interface oferece:

- Point: Hourly, Daily, Monthly e Climatology;
- Regional: Daily, Monthly e Climatology;
- comunidades RE, SB e AG;
- seleção de parâmetros, coordenadas, unidade e formatos JSON/CSV/ASCII/NetCDF.

Os endpoints e parâmetros finais de Point/Regional não foram comprovados por submissão bem-sucedida nesta captura. Até isso ocorrer, a interface é pista de descoberta e não contrato documentado neste repositório.

## Semântica NetCDF

Antes de interpretar um valor, valide no arquivo:

- variável e unidade;
- dimensões e coordenadas;
- calendário e intervalo;
- atributo `cell_methods`;
- valor de preenchimento e dados ausentes.

A extensão `.nc` e o nome da variável não bastam para afirmar média, soma, extremo ou percentil.

## Falhas e operação

Uma rota de visualização respondeu `500` após 11.891 ms. Isso não demonstra falha do download científico. Trate visualização e contrato de dados como superfícies separadas.

Recomendações:

1. executar em lote com timeout próprio para arquivo pesado;
2. cachear por parâmetros e verificar checksum;
3. validar schema/metadados antes de publicar o dataset;
4. não fazer retry irrestrito em downloads grandes.
