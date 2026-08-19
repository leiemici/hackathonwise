# Auditoria sanitizada do `diversas.har`

Os checkboxes, selects, dependências entre campos e sua relação com parâmetros HTTP foram complementados em [Filtros validados com Playwright](filtros-playwright.md).

Última revisão: 19/08/2026.

> **Evidência posterior:** esta página preserva os resultados da sessão de `diversas.har`, inclusive o `503` do Agritempo. Uma captura posterior encontrou APIs Agritempo funcionais e está consolidada em [Auditoria sanitizada dos HARs novos](auditoria-hars-novos.md). Os dois registros demonstram disponibilidade intermitente; o resultado posterior não transforma o endpoint interno autenticado em API pública.

Este documento registra somente evidência técnica derivada do HAR. O arquivo bruto mistura navegação meteorológica com tráfego privado e contém cookies, tokens e parâmetros transitórios. Ele não deve ser versionado nem compartilhado.

As interfaces do Portal INMET, Mapas INMET e ANA Hidroweb também foram abertas com Playwright em 19/08/2026 para confirmar que continuavam navegáveis. Playwright foi usado apenas para reproduzir a interação; os contratos abaixo vêm das respostas HTTP observadas.

## Como interpretar a comparação

- **Autoridade** avalia a proveniência institucional do dado, não a estabilidade técnica do endpoint.
- **Estabilidade** distingue contrato padronizado/documentado de rota interna de frontend.
- **Latência** é a medição desta sessão do HAR. Mediana e p95 com amostra pequena são descritivos, não SLA.
- **Confiabilidade não é percentual único**: cobertura, atualização, completude, metodologia e proximidade da estação precisam ser avaliadas separadamente.

## Resumo prático

| Fonte/consulta | Natureza do resultado | Classe observada | Amostra e latência | Uso recomendado |
|---|---|---|---:|---|
| INMET geada | temperatura mínima observada por estação | endpoint interno oficial | `n=4`; mediana 56 ms; p95 141 ms | confirmação observacional, conferindo data/unidade |
| INMET/DECEA radar | quadros de radar observados | endpoint interno oficial | `n=2`; mediana 65 ms; p95 66 ms | chuva/eco recente; não é previsão |
| ANA Hidroweb históricos | cadastro/download hidrológico paginado | endpoint institucional; formato JSON paginado | mediana 235 ms; p95 277 ms | séries de chuva, nível e vazão |
| ANA Hidroweb telemetria | estações telemétricas paginadas | endpoint institucional | mediana 314 ms; p95 342 ms | localizar observações próximas |
| INMET mapas `/dados` | valor por estação e escala de cor | endpoint interno protegido | `n=2`; 351–423 ms | mapas/observações; cachear catálogos |
| INMET estação | 24 observações horárias | endpoint interno protegido | 299–469 ms; mediana 384 ms | temperatura, chuva, vento e umidade medidos |
| INMET previsão municipal | previsão de cinco dias | endpoint interno oficial | 820–840 ms | planejamento municipal, sem interpretar como probabilidade |
| INMET estação próxima | estação, distância e última leitura | endpoint interno oficial | cerca de 934–1.077 ms | selecionar observação; distância não garante representatividade |
| INMET avisos ativos | alerta categórico e geometria | endpoint interno oficial | `n=5`; mediana 1.416 ms; p95 1.725 ms | risco operacional por geocode IBGE |
| INMET VIME | campos de modelo em imagem | endpoint interno oficial | mediana 1.958 ms; p95 2.186 ms | conferência visual; separar imagem de metadado |
| ANA ArcGIS `query` | feições/vetores | ArcGIS REST institucional | `n=6`; mediana 419 ms; p95 1.896 ms | preferir a `export` e tiles para integração |
| ANA ArcGIS `export` | imagem de mapa | download renderizado | mediana 4.211 ms; p95 4.462 ms | visualização, não dado tabular |
| INMET satélite | dez produtos com imagem base64 | endpoint interno oficial | mediana 5.326 ms; p95 6.072 ms | assíncrono/cache; payload pesado |
| INMET previsão nacional | 5.570 municípios/polígonos | endpoint interno oficial | `n=3`; 13,3–14,75 s | batch/cache; nunca no caminho síncrono |
| NASA POWER NetCDF | arquivo científico histórico | download científico oficial | `n=1`; 14,57 s | processamento em lote; validar metadados NetCDF |
| Agritempo | indisponibilidade naquela sessão | portal sem contrato | 503 após 21,07 s | pendência histórica resolvida pela captura posterior; validar acesso/termos |

## INMET: previsão, alertas e estação próxima

Base observada: `https://apiprevmet3.inmet.gov.br`.

| Método e rota | Filtro/retorno observado |
|---|---|
| `GET /autocomplete/{prefixo}` | município, geocode IBGE, latitude e longitude |
| `GET /previsao/{geocode}` | cinco dias; os dois primeiros divididos em manhã/tarde/noite |
| `GET /estacao/proxima/{geocode}` | estação, distância e última observação |
| `GET /avisos/ativos` | grupos `hoje`/`futuro`, severidade, período, riscos, instruções, polígonos e geocodes |
| `GET /avisos/getByGeocode/{geocode}` | alertas localizados pelo código IBGE |
| `POST /Previsao_Portal` | JSON com `data`, `tipo: "turno"` e `turno: "manha"` ou `"tarde"` |

A previsão traz temperatura mínima/máxima, umidade mínima/máxima, vento, tendência e categoria/ícone. A captura não demonstrou probabilidade nem ensemble: não transforme categoria, ícone ou cor em “% de chance”. Nos avisos, severidade é categoria operacional. Percentuais escritos no texto, como faixa de umidade, medem a variável meteorológica e não a confiança do alerta.

O `POST /Previsao_Portal` devolveu 5.570 municípios com geometria e levou de 13 a 15 segundos. Use consulta municipal no fluxo interativo e reserve o nacional para atualização assíncrona com cache.

## INMET: mapas e observações

Bases observadas: `https://apimapas.inmet.gov.br` e `https://apitempo.inmet.gov.br`.

O frontend consulta catálogos de entidades, regiões, tipos de estação/dado, horários, atributos e estações. A busca de estações retornou 7.759 itens. A consulta de mapa observada foi:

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

O retorno continha 48 estações, valor, cor e coordenadas. `/escala/precipitacao` retornou 59 classes de mínimo/máximo/RGB. A cor é classe cartográfica, não indicador de confiança.

`POST /estacao/front` recebeu estação e período e devolveu 24 observações horárias. Campos instantâneos representam o instante; `MIN`/`MAX` são extremos da janela; chuva/precipitação é acumulado da janela indicada. Não somar ou tirar média sem confirmar unidade e período.

Essas rotas usam parâmetros antiabuso transitórios observados no navegador. Eles não são credenciais estáveis, não devem ser documentados nem persistidos. A fonte é oficial, mas o HAR não demonstrou contrato público/versionado; trate as rotas como internas e frágeis.

## Radar, satélite e modelo

- `apidecea.inmet.gov.br`: catálogo de radares, cinco níveis e dez quadros por radar/nível/data. É observação remota recente, não previsão.
- `apisat.inmet.gov.br/BR`: dez produtos com imagem base64. Payload pesado; não transportar a imagem quando só o metadado for necessário.
- `apivime.inmet.gov.br/BRA`: seis campos de modelo com rodada, validade e imagem. É saída de modelo; rodada/validade devem ser preservadas.
- CPTEC/INPE Geada: GIFs WRF07 são prognóstico de modelo; mapas `tmin` são temperatura mínima observada. Como são imagens, servem para conferência humana e não para ingestão numérica ou OCR como fonte primária.

## ANA/SNIRH Hidroweb

Base observada: `https://www.snirh.gov.br/hidroweb/rest/api`.

`/dadosHistoricos` e `/estacaotelemetrica` aceitaram bacia, sub-bacia, UF, operação, tipo, `page` e `size`. A resposta segue paginação Spring (`content`, `totalElements`, `totalPages`). Na captura, históricos tiveram 648 itens/130 páginas de cinco e telemétricas 92 itens/19 páginas.

O download `/documento/download/files` devolve arquivo binário por estação/tipo; não é resposta analítica JSON. Para mapas ArcGIS, prefira `MapServer/{layer}/query` com `where`, `f` e flags de geometria. `export` e tiles são imagens e foram bem mais lentos.

ANA é autoridade oficial, e ArcGIS REST é um protocolo padronizado. Ainda assim, a estabilidade/licença do serviço específico deve ser confirmada antes de prometer integração permanente.

## NASA POWER

A captura solicitou uma zona global de 1997 a 2002, unidades métricas e formato NetCDF. O arquivo é adequado para processamento científico em lote, não para alerta em tempo real.

Não é possível saber a agregação estatística apenas pela extensão ou URL capturada. Antes de chamar um valor de média, soma ou percentil, leia no NetCDF a variável, unidade, dimensões e `cell_methods`.

## IEA-SP: contexto agropecuário adicional

O portal ASP.NET observado expôs filtros de produto, anos de 2023 a 2025, nível Estado/RA/EDR, região e saída. Os dados embutidos continham produto, região, ano, unidade e campos genéricos. Como os campos não são autodescritivos, não atribua semântica sem a legenda/metodologia institucional.

As páginas de preços usam os rótulos “preços médios” e “preços diários recebidos”. Preserve o rótulo original: não misture preço recebido pelo produtor com atacado PROHORT/CEAGESP, e não invente ponderação ausente do contrato.

## Regras de implementação

1. Registrar fonte, endpoint lógico, filtros, unidade, janela, rodada/validade e instante da coleta.
2. Preservar `null` como ausência; nunca converter em zero nem preencher automaticamente.
3. Usar geocode IBGE como chave municipal estável.
4. Separar observado, previsto/modelado, alerta e climatologia no schema do produto.
5. Aplicar cache e atualização assíncrona aos payloads nacionais, imagens e NetCDF.
6. Revalidar rotas internas sem sessão antes de classificá-las como anônimas; responder no navegador não as torna API pública.
7. Não persistir tokens, cookies, parâmetros antiabuso nem imagens base64 desnecessárias.
