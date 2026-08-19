# Agritempo — mapas e dados agroclimáticos

## Contexto

O portal Agritempo, da Embrapa/Cepagri, expôs duas famílias de endpoints no host `https://api.cnptia.embrapa.br`: mapas renderizados e dados JSON de estações. A evidência observada cobre geada, precipitação, temperatura, SPI, evapotranspiração, estiagem, irrigação e outras camadas agroclimáticas.

## Viabilidade de uso

**Status:** `CONDICIONADA`.

O desempenho e os formatos permitem uso real, mas a integração de produção permanece bloqueada até comprovar acesso oficial para terceiros, termos, unidade e legenda. Não é uma fonte ineficiente; é uma fonte funcional com barreira de autorização e governança.

### Classificação e acesso

As chamadas funcionais usaram autorização obtida pelo portal. Não foi localizado um contrato público que ofereça esse fluxo para integração de terceiros.

- classificação: **endpoint interno oficial autenticado**;
- acesso anônimo: não comprovado;
- licença e estabilidade: não comprovadas;
- credencial capturada: não é reutilizável nem deve ser persistida;
- disponibilidade: houve uma sessão anterior com `503` e outra posterior funcional, portanto não há base para afirmar SLA.

Uma integração persistente só deve ser habilitada após validar o fluxo oficial, os termos de uso e a renovação da credencial.

## Contratos observados

### Mapas

| Método e rota | Parâmetros | Resposta |
|---|---|---|
| `GET /agritempo-mapas/v1/diario/nacional/{produto}` | produto no path | PNG |
| `GET /agritempo-mapas/v1/diario/estadual/{uf}/{produto}` | UF e produto no path | PNG |
| `GET /agritempo-mapas/v1/altimetria/estadual/{uf}` | `altaResolucao` | JPEG |
| `GET /agritempo-mapas/v1/chuva/historico/estadual/{uf}/media/mensal/{mes}` | UF e mês no path | GIF |

Foram observados 47 códigos de produto nas rotas nacional e estadual. Exemplos: `GEAD48ABC`, `GEAD120DEF`, `PREC24`, `TMIN96`, `SPI01` e `SPI24`. O código identifica uma camada; não representa unidade, probabilidade nem nível de confiança.

### Dados

| Método e rota | Parâmetros | Resposta |
|---|---|---|
| `GET /agritempo-dados/v1/estacao` | `idMunicipio`, `uf` | array JSON |
| `GET /agritempo-dados/v1/clima/{idEstacao}` | `dataInicial`, `dataFinal` | array JSON |
| `GET /agritempo-dados/v1/estatisticas-avancadas/{idEstacao}` | filtros/agregadores de ano, mês e temperatura | array JSON |
| `GET /agritempo-dados/v1/graficos/estacao/{id}/{inicio}/{fim}` | agregadores de precipitação e temperatura | JSON ou `204` |

O cadastro de estação inclui identificação, instituição, município/UF, latitude, longitude, altitude, período de operação, tipo, subtipo, situação e características de solo/zona homogênea.

A série climática inclui data, precipitação, temperaturas mínima/média/máxima, umidade, pressão, ponto de orvalho, vento, radiação solar, evapotranspiração, disponibilidade de água e indicadores de estiagem. Campos como `temperatura_minima_estimada` e `precipitacao_estimada` distinguem valores estimados, mas a captura não comprova unidade nem metodologia.

Regras de parsing:

- preservar `null` como ausência;
- interpretar `204` como `no_data`, não como zero ou falha genérica;
- conservar os campos `*_estimada` junto ao valor correspondente;
- exigir metadados de unidade, data-base, rodada/validade e legenda antes de uso decisório.

## Desempenho observado

Medição de 19/08/2026; percentis nearest-rank sobre o tempo total da requisição.

| Família `GET` | n | Status | p50 | p95 | Máximo | Tamanho mediano |
|---|---:|---|---:|---:|---:|---:|
| mapa nacional | 47 | 47 × `200` | 41 ms | 45 ms | 49 ms | 108.680 B |
| mapa estadual | 94 | 94 × `200` | 51 ms | 70 ms | 1.052 ms | 138.488 B |
| estação | 2 | 2 × `200` | 33 ms | 42 ms | 42 ms | 502 B |
| clima | 2 | 2 × `200` | 60 ms | 72 ms | 72 ms | 12.353 B |
| estatísticas avançadas | 1 | `200` | 166 ms | 166 ms | 166 ms | 1.441 B |
| gráfico | 1 | `204` | 36 ms | 36 ms | 36 ms | 0 B |
| altimetria | 1 | `200` | 87 ms | 87 ms | 87 ms | 253.876 B |
| chuva histórica | 2 | 2 × `200` | 38 ms | 40 ms | 40 ms | 48.185 B |

Uma preflight `OPTIONS` levou 5.668 ms; esse valor não pertence à latência dos `GET`. Métricas CORS devem ficar separadas das métricas de carga útil.

## Regras de integração

1. Injetar a credencial em memória e redigir cabeçalhos, query completa e corpos nos logs.
2. Distinguir `401`, `403`, `204`, timeout, `5xx` e mudança de schema.
3. Cachear imagens por produto, área e data de referência.
4. Não inferir semântica a partir do nome ou da cor de um produto.
5. Bloquear a coleta persistente enquanto acesso e termos não estiverem formalmente validados.
