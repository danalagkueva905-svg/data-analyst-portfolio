"""Airflow 2.x deployment example; SQLite path is verified separately."""
import sys
from pathlib import Path
from datetime import datetime,timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from pipeline import run_postgres
with DAG(dag_id="marketplace_daily",start_date=datetime(2025,1,1),
         schedule="@daily",catchup=False,max_active_runs=1,
         default_args={"retries":2,"retry_delay":timedelta(minutes=5)},
         tags=["portfolio","marketplace"]) as dag:
    load=PythonOperator(task_id="extract_validate_load_reconcile",python_callable=run_postgres)
