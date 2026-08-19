# Hackathon WISE — contratos HTTP agropecuários

Documentação técnica de APIs, endpoints institucionais e downloads usados para preços, clima, hidrologia e risco agrícola. Cada arquivo em `docs/apis/` descreve uma fonte, seu contrato observado, acesso, resposta, desempenho e limites.

## Preços e comercialização

- [Conab — Preço Agropecuário (SIAGRO)](docs/apis/conab-siagro.md)
- [Conab — Preços Diários no Atacado (PROHORT)](docs/apis/conab-prohort.md)
- [Ceagesp — Cotações da Capital](docs/apis/ceagesp-cotacoes.md)
- [IEA-SP — preços e levantamento subjetivo](docs/apis/iea-sp.md)

## Clima, hidrologia e risco

- [Agritempo — mapas e dados agroclimáticos](docs/apis/agritempo.md)
- [INMET — previsão, avisos, estações e mapas](docs/apis/inmet.md)
- [ANA/SNIRH — Hidroweb e Hidro Webservice](docs/apis/ana-hidroweb.md)
- [CEMADEN — Plataforma de Entrega de Dados](docs/apis/cemaden-ped.md)
- [NASA POWER — dados científicos em lote](docs/apis/nasa-power.md)
- [CPTEC/INPE — produtos de geada](docs/apis/cptec-geada.md)
- [MAPA/CKAN — descoberta de dados ZARC](docs/apis/zarc-ckan.md)
- [INPE Queimadas — downloads de focos](docs/apis/inpe-queimadas.md)

## Índices e regras comuns

- [Fontes e rotas com possibilidade de uso real](docs/api-map.md#possibilidade-de-uso-real)
- [Fontes e rotas ineficientes, frágeis ou apenas visuais](docs/api-map.md#ineficientes-frágeis-ou-sem-dado-estruturado-adequado)
- [Catálogo completo dos contratos](docs/api-map.md#catálogo-completo)
- [Qualidade, proveniência e interpretação](docs/data-quality.md)
- [Catálogo completo validado no portal da Conab](data/conab-options.json)
- [Catálogo de produtos e centrais PROHORT](data/prohort-options.json)

Os HARs de origem ficam somente no ambiente local porque contêm cookies de sessão e telemetria de terceiros; eles não são publicados no Git.

Os documentos descrevem somente contratos HTTP e superfícies de dados. Automação de navegador é usada internamente para descoberta e validação, não como interface pública de consumo.
