# P1 — pesquisa da ideia

Status: `researched`
Etapa executada: `step-p-02-idea-research`
Data: 19/08/2026

## Questão pesquisada

Quais fontes observadas no repositório e nos HARs locais oferecem contratos HTTP funcionais e razoáveis para a sequência imediata, considerando utilidade agrícola, autenticação, semântica, latência, falhas, tamanho, estabilidade e segurança?

Esta pesquisa usa somente metadados públicos e derivados. Valores de credencial, cookies, dados pessoais, query strings completas, respostas brutas e tráfego de serviços privados foram deliberadamente excluídos.

## Método e limites da evidência

- Fontes: documentação existente do repositório e metadados sanitizados de `todos.har`, `testes.har` e da auditoria anterior de `diversas.har`.
- Latências são observações de uma sessão em 19/08/2026, não SLA.
- `200` comprova que uma combinação respondeu naquela sessão; não comprova licença, estabilidade ou acesso anônimo.
- Presença de cabeçalho de autorização foi contabilizada como booleano; nenhum valor foi lido ou persistido.
- O HAR comprova o comportamento do frontend, não uma especificação pública da API.
- O registro `.neocortex/tech-debt-registry.json` continua ausente; esta pesquisa não cria um substituto especulativo.

## Resultado executivo

O Agritempo/Embrapa é o melhor alvo do próximo incremento, dividido em dois adaptadores: um para mapas/imagens e outro para dados JSON. Ele cobre geada, seca, precipitação, temperatura e irrigação, apresenta baixa latência típica e tem evidência funcional ampla. A restrição central é o token transitório emitido ao portal: a superfície é oficial e funcional, mas ainda não é uma API aberta comprovada.

ANA/Hidroweb é um bom complemento para séries hidrológicas e telemetria, com JSON paginado e latência interativa razoável, mas o fluxo capturado usou autorização e ainda faltam nomes de filtros. Deve entrar após um teste mínimo do contrato documentado/OAuth ou como trabalho paralelo de validação, não dentro do primeiro adaptador Agritempo.

NASA POWER é apropriada para histórico e processamento científico em lote. A única chamada de dados comprovada nesta captura foi Global/NetCDF, com 3,4 MB e quase 13 segundos. Point/Regional não estão demonstrados, e uma chamada de visualização falhou com `500` após quase 12 segundos. Não é fonte para caminho síncrono nem para alerta imediato.

CPTEC por imagem serve para conferência humana; INMET continua sendo a opção mais pronta para avisos e previsão municipal estruturada. Nenhuma imagem deve ser convertida em dado numérico primário.

## Agritempo/Embrapa

### Fluxo de autenticação observado

O portal chama sua rota interna `POST /api/token/`, que respondeu JSON. Depois, as 150 requisições `GET` ao serviço da Embrapa observadas no HAR continham cabeçalho de autorização; as requisições CORS `OPTIONS` não continham. Isso demonstra um fluxo browser → token transitório → API, mas não demonstra que o token seja destinado a integrações externas.

Consequências técnicas:

- nunca reutilizar ou versionar o token do HAR;
- obter credencial somente pelo fluxo oficialmente permitido e mantê-la em memória;
- renovar após expiração e distinguir `401`/`403` de indisponibilidade;
- não registrar cabeçalhos ou URL completa em logs;
- validar termos/licença antes de operar um coletor persistente;
- tratar a rota interna do portal como detalhe substituível, não como contrato estável.

### Contratos de mapa observados

| Contrato lógico | Método | Retorno | Amostra | Latência observada | Tamanho observado |
|---|---|---|---:|---:|---:|
| `/agritempo-mapas/v1/diario/nacional/{produto}` | `GET` | PNG | 47; todos `200` | mediana 41 ms; p95 45 ms; máx. 49 ms | mediana 109 KB; máx. 130 KB |
| `/agritempo-mapas/v1/diario/estadual/{uf}/{produto}` | `GET` | PNG | 94; todos `200` | mediana 51 ms; p95 70 ms; máx. 1,052 s | mediana 138 KB; máx. 159 KB |
| `/agritempo-mapas/v1/altimetria/estadual/{uf}` | `GET` | JPEG | 1; `200` | 87 ms | 254 KB |
| família histórica de chuva | `GET` | GIF | 2; ambos `200` | até 40 ms | 49 KB |

Os códigos observados cobrem 47 produtos em âmbito nacional e estadual. Grupos funcionalmente relevantes:

- geada atual e horizontes de 48, 72, 96 e 120 horas, com classes distintas;
- precipitação observada/estimada e horizontes de 24, 48, 72 e 96 horas;
- temperatura mínima e máxima em horizontes de 24 a 96 horas e produtos históricos;
- SPI de 1, 3, 6, 9, 12 e 24 meses;
- evapotranspiração, estiagem, colheita, fitossanidade, irrigação e manejo.

O significado completo de cada sigla, escala, unidade, data-base e classe de cor ainda precisa ser obtido de legenda/metadado institucional antes de uso decisório. A imagem é uma apresentação; não deve ser submetida a OCR nem convertida em probabilidade.

### Contratos de dados observados

| Contrato lógico | Parâmetros não sensíveis comprovados | Resultado observado |
|---|---|---|
| `/agritempo-dados/v1/estacao` | `idMunicipio`, `uf` | `200`, JSON; 514 bytes na amostra |
| `/agritempo-dados/v1/clima/{idEstacao}` | `dataInicial`, `dataFinal` | `200`, JSON; 12–17 KB nas amostras |
| `/agritempo-dados/v1/estatisticas-avancadas/{idEstacao}` | agregador de temperatura mínima, operador de ano e de mês | `200`, JSON; 1,4 KB |
| `/agritempo-dados/v1/graficos/estacao/{id}/{inicio}/{fim}` | agregadores de precipitação e temperaturas mínima, média e máxima | `204` para a combinação testada |

Os seis `GET` da família de dados tiveram cinco respostas `200` e uma `204`; mediana 60 ms, p95/máximo 166 ms. Uma preflight `OPTIONS` levou 5,668 s, enquanto o `GET` associado não repetiu essa demora. O cliente deve medir fases separadamente e não atribuir o outlier ao processamento do dado sem nova amostra.

`204` é ausência de conteúdo válida, não erro e não valor zero. O adaptador deve retornar um estado explícito `no_data` e preservar período/filtros consultados.

### Semântica e seleção interna

| Necessidade | Produto preferido | Natureza | Restrição |
|---|---|---|---|
| risco de geada no mapa | família GEAD por horizonte | previsto/modelado | validar legenda, rodada e validade |
| confirmação local | clima de estação + INMET próximo | observado | distância e completude da estação importam |
| seca de curto/longo prazo | SPI por janela + estiagem | índice/climatologia | janelas não são intercambiáveis |
| chuva recente/futura | clima de estação + PREC por horizonte | observado + previsto | manter fontes e tempos separados |
| irrigação | IRRI como camada de apoio | derivado/modelado | não emitir recomendação sem metodologia e cultura |
| gráficos locais | dados JSON, não imagem | observado/agregado | tratar `204` e confirmar agregadores/unidades |

## ANA/Hidroweb

O HAR confirmou JSON para sub-bacias, rios, municípios, históricos e estações telemétricas. As consultas paginadas usaram `codigoBacia`, `estadoCodigo`, `tipoEstacao`, `page` e `size`; as dependências de rio e município também foram comprovadas.

| Superfície | Latência observada | Tamanho observado | Avaliação |
|---|---:|---:|---|
| sub-bacia por bacia | 87 ms | 519 B | catálogo pequeno |
| rio por bacia | 606 ms | 25 KB | cachear por bacia |
| município por estado | 34 ms | 2,2 KB | cachear por UF |
| históricos paginados | até 241 ms | 2,4 KB | adequado para descoberta |
| telemetria paginada | até 220 ms | 4,2 KB | adequado para descoberta |

As sete requisições observadas continham autorização e cookie. O repositório também registra um OpenAPI separado do Hidro Webservice com OAuth. Portanto, a abordagem razoável é preferir o contrato oficialmente documentado quando ele atender ao caso de uso; o endpoint interno do Hidroweb deve permanecer um adaptador secundário e frágil.

Antes de implementação, confirmar em submissões mínimas os nomes de código/nome da estação, rio, município, responsável e operadora. Downloads binários devem ser processados em lote e não confundidos com resposta analítica JSON.

## NASA POWER

### Evidência atual

- `GET /api/application/zones/global` respondeu `200` em NetCDF, com parâmetros `start`, `end`, `units`, `format` e `user`; 3.407.872 bytes e 12,957 s.
- Uma superfície de visualização com localização, período, parâmetro, comunidade e formato respondeu `500` após 11,891 s.
- Catálogos auxiliares responderam JSON, alguns acima de quatro segundos.
- Nenhuma submissão Point ou Regional foi capturada com sucesso.

### Abordagem razoável

- usar somente em job assíncrono/batch, com armazenamento de artefato e cache por chave determinística;
- ler variável, unidade, dimensões e `cell_methods` do NetCDF antes de nomear agregação;
- aplicar timeout próprio de lote, checksum e retry limitado;
- não usar a falha da visualização como prova de falha dos endpoints científicos;
- manter Point/Regional fora do contrato implementado até uma chamada mínima `200` comprovar parâmetros, formato e latência.

## Fontes complementares já mapeadas

| Fonte | Papel recomendado | Prontidão |
|---|---|---|
| INMET avisos/previsão municipal | alerta operacional e previsão estruturada | alta; JSON e geocode já comprovados |
| INMET estação próxima | observação local complementar | alta, com aviso de distância/representatividade |
| CPTEC geada | conferência visual de prognóstico e mínima observada | média para UI; baixa para ingestão numérica |
| Conab/Ceagesp | contexto de preço | documentado; não misturar semânticas de preço |
| CEMADEN PED | chuva acumulada/estações | depende de cadastro/JWT oficial |
| ZARC | janela de plantio | API CKAN anônima já verificada; não é previsão meteorológica |

## Comparação para seleção

| Candidato | Utilidade imediata | Estruturado | Acesso comprovado | Latência interativa | Estabilidade | Decisão |
|---|---|---|---|---|---|---|
| Agritempo mapas | alta | não, imagem | autenticado | boa, com cauda | interna/frágil | incluir como camada visual |
| Agritempo dados | alta | JSON | autenticado | boa | interna/frágil | prioridade do adaptador experimental |
| INMET alertas/município | alta | JSON | anônimo observado | razoável | interna oficial | incluir como fonte complementar |
| ANA/Hidro Webservice | alta para hidrologia | JSON/arquivos | OAuth documentado | a validar no contrato oficial | documentada | validar e integrar depois do núcleo |
| ANA Hidroweb interno | média | JSON paginado | autenticado observado | boa | interna/frágil | fallback de descoberta, não núcleo |
| NASA Global | média para histórico | NetCDF | funcional observado | ruim para UI | científica | batch posterior |
| NASA Point/Regional | potencialmente alta | esperado, não provado | não comprovado no HAR | desconhecida | pública, contrato ainda não capturado aqui | bloquear até teste mínimo |
| CPTEC GIF | média para conferência | não | download público | boa | URL estática | UI/atribuição, sem automação numérica |

## Arquitetura técnica candidata para a etapa seguinte

Esta pesquisa não define arquitetura, mas as evidências favorecem interfaces separadas:

```text
fontes HTTP -> adaptadores por contrato -> normalização semântica -> cache -> API do produto
                    |                         |
                    +-> imagens/artefatos     +-> observado / previsto / alerta / climatologia
                    +-> JSON estruturado
                    +-> jobs científicos batch
```

Cada adaptador precisa de timeout, política de retry, limite de concorrência, schema validation e circuit breaker próprios. Um único cliente genérico esconderia diferenças importantes de autenticação, `204`, paginação, imagem e NetCDF.

## Parâmetros iniciais de operação a validar

| Perfil | Timeout candidato | Retry | Cache candidato | Justificativa |
|---|---:|---:|---:|---|
| Agritempo JSON | 3 s por tentativa; 8 s total | até 2, apenas falhas transitórias | 5–30 min conforme produto | máximo GET 166 ms, mas contrato interno pode oscilar |
| Agritempo mapa | 4 s por tentativa; 10 s total | 1 | por produto/área/data/validade | máximo estadual 1,052 s; imagem muda menos que UI |
| ANA catálogos | 3 s | 2 | 24 h | catálogos pequenos e reutilizáveis |
| ANA séries/download | 15–60 s em job | 2 | por estação/período | volume e formato variam |
| NASA NetCDF | 60–120 s em job | 1 | imutável por parâmetros | amostra de 12,957 s e 3,4 MB |

São hipóteses operacionais, não valores finais. Devem ser ajustadas após carga repetida, p95/p99 por família e respeito a limites publicados.

## Falhas que o contrato do produto deve representar

- `no_data`: resposta válida sem conteúdo, como o `204` observado;
- `unauthorized`: token ausente, expirado ou rejeitado;
- `rate_limited`: respeitar `Retry-After`, se presente;
- `upstream_timeout`: orçamento esgotado sem mascarar dado antigo;
- `upstream_unavailable`: `5xx` após política limitada;
- `schema_changed`: resposta bem-sucedida que não satisfaz o schema esperado;
- `stale`: cache utilizável, mas além da idade recomendada;
- `unsupported`: produto sem unidade/semântica confirmada.

## Critérios de conclusão da próxima definição

1. Escolher explicitamente os produtos Agritempo do MVP e comprovar legenda, unidade, data-base, rodada/validade e natureza.
2. Decidir se o fluxo oficial autoriza integração e documentar o ciclo de vida da credencial sem segredo persistido.
3. Definir contratos separados para imagem, série JSON e estado `no_data`.
4. Fixar SLOs a partir de amostragem repetida, não desta sessão única.
5. Definir fallback e aviso de defasagem para indisponibilidade.
6. Manter NASA Point/Regional e filtros ANA não comprovados fora do escopo entregue.
7. Garantir que nenhum artefato sensível apareça no staging do Git.

## Fora desta etapa

Esta pesquisa não executa definição, arquitetura ou decomposição, não implementa consumidores, não faz chamadas usando credenciais capturadas e não cria commit ou push.
