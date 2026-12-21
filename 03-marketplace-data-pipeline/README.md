# Marketplace Data Pipeline

Ingest paginated sales records, validate and normalize facts, and reconcile a daily SQL mart.

[← Portfolio](../README.md) · [Open analysis notebook](notebooks/analysis.ipynb) · [Source code](src/) · [Results](reports/) · [Data](data/)

> **Snapshot:** **5,840 fact records · 730 mart records** · verified idempotent reload. PostgreSQL and Airflow are deployment examples.
>
> Independent case using synthetic data; not a deployed employer project or realized business result.

---

## Business question

Build a reproducible paginated API ingestion with typed facts, idempotent upserts, daily mart and reconciliation.

## Approach and results

- A local HTTP mock API serves pages of synthetic sales records.
- Extract validates cursor progress and retries transient failures; validate unique source key, nonnegative measures and financial reconciliation.
- Land raw JSON, upsert normalized facts, rebuild the aggregate mart inside a transaction.
- Re-run same batch and verify identical results; export load audit and SQL queries.
- PostgreSQL implementation uses raw/core/mart schemas and parameterized psycopg SQL. Airflow 2.x DAG calls the PostgreSQL route on a daily schedule.

**Results:** 5,840 source/core rows, 730 daily marketplace mart rows, RUB 896,444,518 revenue, RUB 241,820,251.20 contribution; repeat load yields identical audit.

**Verification scope:** local HTTP + SQLite route actually executed and tested. PostgreSQL and Airflow integration are provided as deployment examples, but are not executed in the current environment. Full refresh of mart is deliberate for the small demo; incremental partitioning, run metadata, source deletions, secrets management and container integration would be required in production. HTTP mock is not a real Wildberries/Ozon integration.

For PostgreSQL: install `psycopg[binary]`, set `MARKETPLACE_POSTGRES_DSN` to a test database, and call `run_postgres()` from src/pipeline.py. Use a disposable database (mart is rebuilt); schema creation requires privileges. For Airflow, install a compatible Airflow 2.x release in a separate environment, include src + data and DAG in its deployment, and set the DSN as an environment secret. The DAG is a single atomic ETL task, not a distributed production orchestration.

## Reproduce

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python src/generate_data.py
python src/pipeline.py
python -m unittest discover -s tests -v
jupyter lab
```

Open [analysis notebook](notebooks/analysis.ipynb). The notebook runs the analytical pipeline and displays results. Source data and dictionary are in `data/`, outputs are in `reports/`; `src/` contains code and a deterministic data generator. All prices and metrics are illustrative.

## Output tables

- [mart_daily_sales.csv](reports/mart_daily_sales.csv)
