# Qualidade, proveniência e interpretação

## Classificação rápida

Os dados vêm de fontes institucionais, mas isso não torna toda URL uma API aberta, versionada e com SLA. A superfície e o acesso precisam acompanhar cada valor.

| Fonte | Superfície documentada | Acesso observado | Natureza principal |
|---|---|---|---|
| Conab SIAGRO | CDA interno | sessão obrigatória; chamada isolada `401` | agregado publicado como preço médio |
| Conab PROHORT/SISPRD | CDA interno | sessão obrigatória; chamada isolada `401` | preço modal por produto, central e dia |
| Ceagesp `/cotacoes` | formulário HTML | POST anônimo `200` | menor, comum/modal e maior |
| IEA-SP | POST AJAX e ASP.NET stateful | sessão/estado de formulário | preços recebidos/médios e estimativas subjetivas |
| Agritempo | endpoints internos de mapas/JSON | autorização do portal | clima, estação e produtos agroclimáticos |
| INMET | endpoints anônimos e internos | varia por família | observação, previsão/modelo e alerta |
| ANA Hidro Webservice | OpenAPI/OAuth | credencial obrigatória | chuva, nível e vazão |
| ANA Hidroweb | endpoints internos paginados | autorização observada | catálogos, estações e históricos |
| CEMADEN PED | Swagger/JWT | credencial obrigatória | PCDs e chuva acumulada |
| NASA POWER | download científico | Global funcional observado | variáveis científicas em NetCDF |
| CPTEC Geada | download de GIF | anônimo observado | modelo e temperatura mínima observada |
| MAPA ZARC / INPE Queimadas | CKAN / arquivos | anônimo observado | zoneamento / focos de incêndio |

“Aberta” significa contrato oficialmente oferecido para integração, não apenas uma URL que responde no navegador.

A decisão operacional está separada por rota em [possibilidade de uso real](api-map.md#possibilidade-de-uso-real) e [fontes ineficientes, frágeis ou sem dado estruturado adequado](api-map.md#ineficientes-frágeis-ou-sem-dado-estruturado-adequado). Essa triagem considera custo, estabilidade e formato, não apenas a autoridade da instituição.

## Os dados são “certos”?

Eles são adequados como **referência oficial dentro do recorte e da metodologia de cada fonte**. Não são uma verdade universal do mercado:

- Há amostragem e participação de comerciantes/entrepostos, não observação de toda negociação existente.
- Produto, variedade, classificação, embalagem, unidade, local e nível comercial mudam o significado do preço.
- Datas podem estar atrasadas por central; ausência de linha não significa preço zero.
- Valores discrepantes passam por controles, mas as próprias centrais continuam corresponsáveis pela integridade dos dados.
- Uma cotação histórica não é previsão nem probabilidade de preço futuro.

## PROHORT: modal versus média ponderada

A [Norma Conab 30.305](https://www.gov.br/conab/pt-br/acesso-a-informacao/institucional/atos-normativos/normas-da-organizacao/operacoes/30-305_norma_captacao_divulgacao_dados_comercializacao_20_9_23.pdf) separa dois conceitos:

- SISPRD/Preço Diário: **preço modal**, isto é, o preço mais recorrente na pesquisa do dia para cada produto e entreposto.
- SIMAB: **preço médio ponderado** pela quantidade comercializada, por variedade e origem.

O HAR `penta.har` aponta para `/home/PROHORT/precoDia.cda`, portanto corresponde ao contexto de Preços Diários/SISPRD. Não se deve chamar esse dado de média ponderada do SIMAB.

A norma ainda prevê coleta em períodos de pico, revisão contra série histórica e sazonalidade, conversão padronizada de unidade e controles de consistência pela Conab. Os lançamentos devem aparecer em até seis horas, mas podem ser inseridos retroativamente. A [página oficial do PROHORT](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/hortigranjeiros-prohort/prohort) confirma que os dados vêm da comercialização nas principais Ceasas.

## Ceagesp: faixa e preço comum

A [Ceagesp](https://ceagesp.gov.br/cotacoes/) declara que pesquisa preços de venda no atacado do Entreposto da Capital e que eles não são preços pagos ao produtor. `Menor` e `Maior` formam a faixa observada; `Comum` é o valor mais praticado. A instituição também descreve a divulgação como média baseada nas quantidades recebidas e preços fornecidos pelos participantes, mas não publica a fórmula no contrato HTTP.

Não calcular `(Menor + Comum + Maior) / 3`: isso não reproduz uma estatística oficial.

## SIAGRO: “Preço Médio” sem fórmula no contrato

A [Conab](https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/precos-agropecuarios/precos-agropecuarios) mantém pesquisa sistemática de preços agropecuários há décadas. Entretanto, as respostas CDA e a apresentação institucional consultada não informam o ponderador ou a amostra da medida `Preço Médio KG`. Até localizar a norma específica, o consumidor deve preservar o rótulo original e evitar afirmar se é média simples, ponderada ou outra agregação.

## Regras para uso responsável

1. Nunca misturar atacado, varejo e preço recebido/pago pelo produtor.
2. Comparar somente unidades compatíveis e manter a classificação do produto.
3. Usar a data específica da fonte/central, não a data da coleta do robô.
4. Guardar `null` como ausência e nunca converter para zero.
5. Registrar fonte, endpoint lógico, parâmetros e instante da extração.
6. Exibir aviso de defasagem quando a última data estiver fora do limite definido pelo negócio.
7. Não usar esses valores isoladamente como recomendação financeira, previsão ou probabilidade.

## Clima: observado, previsto, alerta e percentual

Os quatro conceitos também não podem ser misturados:

- **Observado**: leitura de estação, radar ou satélite, sujeita a distância, sensor, horário e falhas.
- **Previsto/modelado**: saída de modelo com rodada e validade; não é observação futura garantida.
- **Alerta**: categoria operacional de severidade, período e área; ausência de alerta não prova ausência de risco.
- **Climatologia**: estatística histórica usada como referência, não previsão do próximo evento.

Percentual dentro de um aviso pode ser a faixa da variável — por exemplo, umidade relativa — e não probabilidade nem confiança. Cor de mapa é classe de escala. Ícone/categoria de previsão não deve ser convertido em chance percentual sem um campo e metodologia explícitos.

Para comparar confiabilidade, avalie separadamente autoridade/proveniência, cobertura espacial e temporal, atualização, completude, metodologia, estabilidade do contrato e licença. Não produza um “score percentual de confiança” sem modelo validado.
