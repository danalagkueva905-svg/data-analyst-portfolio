# Dana Lagkueva — Data Analyst

**E-commerce & commercial analytics** · Saint Petersburg

Professional analytics experience in banking and e-commerce, with a focus on commercial performance, pricing, forecasting, financial analytics and data automation. Degree in Applied Mathematics and Informatics.

`Python` · `SQL` · `Pandas` · `Scikit-learn` · `PostgreSQL` · `Power BI` · `DataLens`

## Featured work

| Pricing & demand | Forecasting & inventory |
| :--- | :--- |
| [![Price elasticity estimates](01-pricing-elasticity/reports/figures/elasticity.png)](01-pricing-elasticity/) | [![Seven-day demand forecast](02-demand-forecasting/reports/figures/forecast.png)](02-demand-forecasting/) |
| **6.92% WAPE** on a chronological holdout | **9.50% WAPE** for gradient boosting on holdout |
| [Case study →](01-pricing-elasticity/) · [Notebook](01-pricing-elasticity/notebooks/pricing_analysis.ipynb) | [Case study →](02-demand-forecasting/) · [Notebook](02-demand-forecasting/notebooks/analysis.ipynb) |

## Portfolio

Seven independent analytical cases share a fictional coffee marketplace dataset. Each has a business question, reproducible Python/SQL workflow, documented assumptions, results and an executed notebook.

| Project | Business question | Explore |
| :--- | :--- | :--- |
| [01 · Pricing & elasticity](01-pricing-elasticity/) | How should price change when demand responds? | [Notebook](01-pricing-elasticity/notebooks/pricing_analysis.ipynb) |
| [02 · Demand forecasting](02-demand-forecasting/) | How much stock should be replenished? | [Notebook](02-demand-forecasting/notebooks/analysis.ipynb) |
| [03 · Data pipeline](03-marketplace-data-pipeline/) | How can marketplace data be collected and reconciled? | [Notebook](03-marketplace-data-pipeline/notebooks/analysis.ipynb) |
| [04 · Unit economics](04-unit-economics/) | What price protects contribution margin? | [Notebook](04-unit-economics/notebooks/analysis.ipynb) |
| [05 · Assortment analysis](05-assortment-optimization/) | Which SKUs need attention and availability protection? | [Notebook](05-assortment-optimization/notebooks/analysis.ipynb) |
| [06 · Advertising analytics](06-advertising-analytics/) | Where do attributed ad costs exceed contribution thresholds? | [Notebook](06-advertising-analytics/notebooks/analysis.ipynb) |
| [07 · Pricing experiments](07-pricing-experiments/) | Does a price intervention increase contribution? | [Notebook](07-pricing-experiments/notebooks/analysis.ipynb) |

| Commercial performance | Advertising efficiency |
| :--- | :--- |
| [![Contribution bridge](04-unit-economics/reports/figures/waterfall.png)](04-unit-economics/) | [![Advertising cost thresholds](06-advertising-analytics/reports/figures/sku_drr.png)](06-advertising-analytics/) |

## Methodology & reproducibility

- 5,840 simulated daily observations · 8 SKUs · 2 fictional marketplaces.
- 7 executed notebooks and 19 locally verified unit checks.
- No confidential company data. All numerical results are illustrative, not realized employer outcomes.
- ETL validated locally with mock HTTP and SQLite; PostgreSQL and Airflow are deployment examples.
- Contributions have different cost definitions in the pricing and financial cases; see each project for details.

Each project runs independently using its documented setup instructions.

## Contact

[Email](mailto:lagkueva.dana@yandex.ru) · [Telegram](https://t.me/Dynassha)
