# Hackathon WISE — mapa de cotações públicas

Documentação técnica, evidências e utilitários para consumir os painéis públicos de preços da Conab e as cotações da Ceagesp.

- [Mapa técnico das APIs](docs/api-map.md)
- [Catálogo completo validado no portal da Conab](data/conab-options.json)
- [Auditoria reproduzível com Playwright](scripts/audit_conab.py)

Os HARs de origem ficam somente no ambiente local porque contêm cookies de sessão e telemetria de terceiros; eles não são publicados no Git.

## Reproduzir a auditoria

```bash
python -m pip install playwright
python -m playwright install chromium
python scripts/audit_conab.py
```

O script abre o portal público, usa a sessão do iframe Pentaho e enumera os filtros dependentes diretamente pelos mesmos data access IDs usados pela interface.
