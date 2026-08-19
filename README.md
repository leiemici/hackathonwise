# Hackathon WISE — mapa de fontes públicas

Documentação técnica, evidências e utilitários para as fontes públicas que sustentam o MVP: cotações de preço, clima, solo e produção agrícola.

## Cotações

Painéis públicos de preços da Conab e cotações da Ceagesp.

- [Mapa técnico das APIs](docs/api-map.md)
- [Catálogo completo validado no portal da Conab](data/conab-options.json)
- [Auditoria reproduzível com Playwright](scripts/audit_conab.py)

Os HARs de origem ficam somente no ambiente local porque contêm cookies de sessão e telemetria de terceiros; eles não são publicados no Git.

### Reproduzir a auditoria

```bash
python -m pip install playwright
python -m playwright install chromium
python scripts/audit_conab.py
```

O script abre o portal público, usa a sessão do iframe Pentaho e enumera os filtros dependentes diretamente pelos mesmos data access IDs usados pela interface.

## Clima, solo e produção

Fontes que sustentam elegibilidade de cultura, calendário, risco climático e contexto de produção.

- [Mapa técnico das APIs de clima, solo e produção](docs/api-clima-solo.md)
- [Regras determinísticas e fixtures de aceite](docs/regras-deterministicas.md)
- [Snapshot climático datado de Jundiapeba](data/climate-snapshot-2026-08-19.json)

Diferente do eixo de cotações, este não depende de scraping nem de credencial: Open-Meteo, NASA POWER, CPTEC, INMET, SoilGrids e IBGE respondem por REST público sem chave. Cada endpoint foi chamado em 19/08/2026 e o código de resposta registrado.

### Reproduzir

```bash
python3 scripts/build_climate_snapshot.py   # regenera o snapshot datado de Jundiapeba
python3 scripts/test_acceptance.py          # 25 checks determinísticos do handoff
python3 scripts/cv.py Jundiapeba --cultura Alface
```

Sem dependências além da biblioteca padrão do Python.
