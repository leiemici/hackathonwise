"""Audita o catálogo público do painel Preço Agropecuário via Playwright.

Uso interno: python tools/internal/audit_conab.py
Saída: data/conab-options.json
"""

import json
from datetime import datetime, timezone
from pathlib import Path

from playwright.sync_api import sync_playwright


PORTAL_URL = "https://portaldeinformacoes.conab.gov.br/home/preco-agropecuario"
OUTPUT = Path(__file__).resolve().parents[2] / "data" / "conab-options.json"


def main() -> None:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 1000})
        page.goto(PORTAL_URL, wait_until="networkidle", timeout=120_000)
        frame = next(f for f in page.frames if "PrecoMedio.wcdf" in f.url)
        catalog = frame.evaluate(
            """async () => {
              const endpoint = '/pentaho/plugin/cda/api/doQuery?';
              async function query(dataAccessId, params = {}) {
                const body = new URLSearchParams({
                  ...params,
                  path: '/home/SIAGRO/PrecoMedio.cda', dataAccessId,
                  outputIndexId: '1', pageSize: '0', pageStart: '0',
                  sortBy: '', paramsearchBox: ''
                });
                const response = await fetch(endpoint, {
                  method: 'POST',
                  headers: {
                    'Content-Type': 'application/x-www-form-urlencoded;charset=UTF-8',
                    'X-Requested-With': 'XMLHttpRequest'
                  },
                  body
                });
                if (!response.ok) throw new Error(`${dataAccessId}: HTTP ${response.status}`);
                return response.json();
              }
              const products = (await query('PRODUTO2')).resultset.flat().filter(Boolean);
              const levels = {};
              await Promise.all(products.map(async product => {
                levels[product] = (await query('nivelComercializacao', {
                  paramproduto: product
                })).resultset.flat().filter(Boolean);
              }));
              const combinations = [];
              await Promise.all(products.flatMap(product => levels[product].map(async level => {
                const classifications = (await query('Classificacao', {
                  paramproduto: product, paramnivelComercializacao: level
                })).resultset.flat().filter(Boolean);
                combinations.push({product, level, classifications});
              })));
              combinations.sort((a, b) =>
                a.product.localeCompare(b.product) || a.level.localeCompare(b.level));
              return {products, combinations};
            }"""
        )
        browser.close()

    level_counts: dict[str, int] = {}
    for item in catalog["combinations"]:
        level_counts[item["level"]] = level_counts.get(item["level"], 0) + 1
    catalog.update(
        {
            "source": PORTAL_URL,
            "captured_at": datetime.now(timezone.utc).isoformat(),
            "summary": {
                "products": len(catalog["products"]),
                "product_level_combinations": len(catalog["combinations"]),
                "product_level_combinations_without_classification": sum(
                    not item["classifications"] for item in catalog["combinations"]
                ),
                "level_counts": dict(sorted(level_counts.items())),
            },
        }
    )
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(catalog["summary"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
