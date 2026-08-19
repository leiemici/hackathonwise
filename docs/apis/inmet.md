# INMET — previsão, avisos, estações e mapas

## Contexto

O INMET expõe várias superfícies HTTP independentes. A família `apiprevmet3` respondeu anonimamente nas chamadas observadas; mapas, estações, radar, satélite e produtos de modelo usam endpoints internos dos portais e não devem ser apresentados como uma única API pública versionada.

## Viabilidade de uso

**Status: VIÁVEL POR ROTA.** A família `apiprevmet3` é candidata de alta prioridade para previsão municipal, estação próxima e avisos estruturados. Estações e mapas são úteis, mas ficam condicionados por rotas internas e parâmetros transitórios. Previsão nacional, satélite e VIME devem operar somente em lote/cache ou como apoio visual, nunca no caminho interativo. Uma falha ou ineficiência dessas rotas pesadas não invalida os contratos municipais.

## Previsão e avisos

Base observada: `https://apiprevmet3.inmet.gov.br`.

| Método e rota | Retorno |
|---|---|
| `GET /autocomplete/{prefixo}` | município, geocode IBGE, latitude e longitude |
| `GET /previsao/{geocode}` | previsão de cinco dias; manhã/tarde/noite nos dois primeiros |
| `GET /estacao/proxima/{geocode}` | estação, distância e última observação |
| `GET /avisos/ativos` | avisos agrupados em `hoje` e `futuro` |
| `GET /avisos/getByGeocode/{geocode}` | avisos localizados pelo código IBGE |
| `GET /avisos/rss` | feed RSS dos avisos |
| `POST /Previsao_Portal` | previsão nacional por data e turno |

Envie um `User-Agent` identificável. Em teste direto, a conexão sem esse cabeçalho foi recusada antes de produzir status HTTP.

### Schema de avisos

`/avisos/ativos` retorna um objeto, não uma lista. Cada aviso pode conter:

- identificadores `id_aviso` e `codigo`;
- tipo em `descricao` e categoria em `severidade`/`aviso_cor`;
- início e fim separados em data e hora;
- `poligono` GeoJSON serializado como string;
- municípios, estados e `geocodes` IBGE;
- riscos, instruções, estado de alteração e encerramento.

Use `geocodes` para associação municipal. Nomes podem conter acentos e UF concatenada. `poligono`, `riscos` e `instrucoes` exigem desserialização quando chegam como string. O campo `icone` carrega imagem base64 e deve ser descartado quando não for necessário.

Ausência de um tipo de aviso não prova ausência de risco. Categoria, cor e ícone também não representam probabilidade.

## Mapas e observações

Bases observadas: `https://apimapas.inmet.gov.br` e `https://apitempo.inmet.gov.br`.

O frontend consulta catálogos de entidades, regiões, tipos de estação/dado, horários, atributos e estações. A busca observada de estações devolveu 7.759 itens.

Exemplo de corpo lógico da consulta de mapa:

```json
{
  "tipoDado": "mensal",
  "tipoEstacao": "M",
  "atributo": "precipitacao-I208",
  "data": "2026-07-31",
  "horario": "0000",
  "regiao": "BRASIL"
}
```

O retorno observado continha estação, valor, coordenadas e classe de cor. A rota `/escala/precipitacao` forneceu limites e RGB para 59 classes. Cor é legenda cartográfica, não confiança.

`POST /estacao/front` recebeu estação e período e devolveu 24 observações horárias. Campos instantâneos, mínimos, máximos e acumulados precisam conservar unidade e janela temporal; não agregue antes de confirmá-las.

Essas rotas usaram parâmetros antiabuso transitórios do navegador. Não persistir nem documentar seus valores. A proveniência é oficial, mas o contrato público/versionado não foi comprovado.

## Radar, satélite e modelo

| Host | Conteúdo | Regra de consumo |
|---|---|---|
| `apidecea.inmet.gov.br` | catálogo de radares, cinco níveis e quadros por data | observação remota; não é previsão |
| `apisat.inmet.gov.br` | produtos de satélite com imagem base64 | evitar transportar imagem quando só o metadado importa |
| `apivime.inmet.gov.br` | campos de modelo com rodada, validade e imagem | preservar rodada/validade e classificar como modelado |

## Desempenho observado

Medições de 19/08/2026; descrevem as sessões, não SLA.

| Contrato | Amostra | Latência observada | Observação |
|---|---:|---:|---|
| `/avisos/ativos` | 2 em uma captura; 5 em outra | 419 ms a p95 1.725 ms | payload próximo de 442 KB |
| previsão municipal | 2 | 820–840 ms | adequada ao fluxo municipal |
| estação próxima | 2 | 934–1.077 ms | distância não garante representatividade |
| estação horária | 3 | 299–469 ms | 24 observações |
| mapa `/dados` | 2 | 351–423 ms | cachear catálogos e escalas |
| satélite | amostra da sessão | p50 5.326 ms; p95 6.072 ms | imagens pesadas |
| previsão nacional | 3 | 13,3–14,75 s | 5.570 municípios; somente batch/cache |

## Regras de integração

1. Preferir consulta municipal no caminho interativo.
2. Atualizar previsão nacional, satélite e imagens de modelo de forma assíncrona.
3. Preservar natureza `observed`, `forecast` ou `alert`, além de unidade, data e validade.
4. Filtrar avisos por geocode IBGE e não por nome textual.
5. Tratar endpoints internos como frágeis e impedir vazamento de parâmetros transitórios.
