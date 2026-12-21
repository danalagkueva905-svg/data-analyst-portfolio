# Dana Lagkueva | Data Analyst

E-commerce & commercial analytics · Python · SQL · BI · Data automation

I have professional analytics experience in banking and e-commerce. My focus is
commercial performance, assortment, pricing, forecasting, financial analytics and
automation of data workflows. BSc in Applied Mathematics and Informatics.

## Portfolio

Seven reproducible independent projects based on synthetic coffee marketplace data.
The cases are inspired by practical business questions, but are **not employer
deployments or real commercial results**.

| Project | Problem | Methods |
|---|---|---|
| [Pricing & price elasticity](01-pricing-elasticity/) | Price / contribution trade-off | Log-linear demand, bootstrap, temporal validation |
| [Demand forecasting & inventory](02-demand-forecasting/) | Replenishment and forecast | Gradient boosting, baseline, calibration |
| [Marketplace data pipeline](03-marketplace-data-pipeline/) | Analytical ingestion | Mock REST API, SQL upsert, reconciliation, Airflow DAG example |
| [Unit economics](04-unit-economics/) | Price floor and profitability | Contribution P&L, fee sensitivity |
| [Assortment optimization](05-assortment-optimization/) | Product portfolio priorities | ABC/XYZ, margin and availability |
| [Advertising analytics](06-advertising-analytics/) | Campaign cost efficiency | Weighted funnel metrics, DRR, attribution |
| [Pricing experiments](07-pricing-experiments/) | Incremental price changes | Switchback, randomization inference, DiD |

### Selected results

| Case | Result (synthetic data only) |
|---|---|
| Pricing | Holdout WAPE 6.92% vs 16.52% price-free baseline |
| Forecasting | Holdout WAPE 9.50% vs 11.96% last-seven-days baseline |
| ETL | 5,840 facts, 730 daily marketplace records, idempotent repeat load |
| Unit economics | Two of 16 segments below a 20% contribution margin target |
| Experiments | +485 RUB estimated contribution per segment-day; p≈0.132, inconclusive |

## Preview

![Price elasticity by SKU and marketplace](01-pricing-elasticity/reports/figures/elasticity.png)

![Daily forecast](02-demand-forecasting/reports/figures/forecast.png)

## Reproducibility

Each project contains a README, a deterministic synthetic dataset generator,
source code, a rendered Jupyter notebook, output tables and automated tests.
Follow the setup instructions in its respective README. The projects share a
fictional sales grain (date × SKU × marketplace) and run independently.

Local analytical pipelines and 19 unit checks have been executed. The ETL mock
HTTP API and SQLite implementation are validated locally; PostgreSQL and Airflow
are deployment examples not integration-tested. The pricing project uses a
contribution definition excluding advertising spend, while subsequent financial
projects include simulated advertising costs.

## Contact

- Email: lagkueva.dana@yandex.ru
- Telegram: @Dynassha
