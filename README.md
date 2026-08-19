# Hackathon WISE — mapa de cotações públicas

Documentação técnica dos contratos HTTP usados pelos painéis públicos de preços da Conab e pela consulta de cotações da Ceagesp.

- [Índice e comparação das APIs](docs/api-map.md)
- [Conab — Preço Agropecuário (SIAGRO)](docs/apis/conab-siagro.md)
- [Conab — Preços Diários no Atacado (PROHORT)](docs/apis/conab-prohort.md)
- [Ceagesp — Cotações da Capital](docs/apis/ceagesp-cotacoes.md)
- [Qualidade, proveniência e interpretação dos números](docs/data-quality.md)
- [Catálogo completo validado no portal da Conab](data/conab-options.json)
- [Catálogo de produtos e centrais PROHORT](data/prohort-options.json)

Os HARs de origem ficam somente no ambiente local porque contêm cookies de sessão e telemetria de terceiros; eles não são publicados no Git.

Os documentos descrevem somente os contratos de API. Automação de navegador é usada internamente para descoberta e validação, não como interface pública de consumo.
