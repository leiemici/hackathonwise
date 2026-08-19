# Hackathon WISE — mapa de cotações públicas e risco climático

Documentação técnica dos contratos HTTP usados pelos painéis públicos de preços da Conab e pela consulta de cotações da Ceagesp, mais o mapeamento das fontes de clima e risco que cercam essas cotações.

- [Índice e comparação das APIs](docs/api-map.md)
- [Conab — Preço Agropecuário (SIAGRO)](docs/apis/conab-siagro.md)
- [Conab — Preços Diários no Atacado (PROHORT)](docs/apis/conab-prohort.md)
- [Ceagesp — Cotações da Capital](docs/apis/ceagesp-cotacoes.md)
- [Qualidade, proveniência e interpretação dos números](docs/data-quality.md)
- [Clima e risco — fontes verificadas (geada, seca, chuva)](docs/meteorologia/fontes-clima-risco.md)
- [Auditoria sanitizada do HAR unificado — filtros, métricas e desempenho](docs/meteorologia/auditoria-diversas-har.md)
- [Auditoria sanitizada dos HARs novos — Agritempo, ANA, NASA, INMET e CPTEC](docs/meteorologia/auditoria-hars-novos.md)
- [Filtros validados com Playwright — checkboxes, selects e parâmetros](docs/meteorologia/filtros-playwright.md)
- [Plano pós-HAR — validações restantes e o que não repetir](docs/meteorologia/plano-har.md)
- [Continuidade em outra máquina](docs/continuidade.md)
- [Catálogo completo validado no portal da Conab](data/conab-options.json)
- [Catálogo de produtos e centrais PROHORT](data/prohort-options.json)

Os HARs de origem ficam somente no ambiente local porque contêm cookies de sessão e telemetria de terceiros; eles não são publicados no Git.

Os documentos descrevem somente os contratos de API. Automação de navegador é usada internamente para descoberta e validação, não como interface pública de consumo.
