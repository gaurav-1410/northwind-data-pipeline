from datetime import timedelta

import pendulum

from airflow.sdk import DAG
from airflow.providers.standard.operators.bash import (
    BashOperator,
)


PROJECT_DIR = "/opt/northwind"

PYTHON_EXECUTABLE = (
    "/home/airflow/northwind-venv/bin/python"
)


DEFAULT_ARGS = {
    "owner": "data_engineering",
    "retries": 2,
    "retry_delay": timedelta(minutes=2),
}


with DAG(
    dag_id="northwind_pipeline",
    description="Northwind end-to-end data pipeline",
    default_args=DEFAULT_ARGS,
    start_date=pendulum.datetime(
        2026, 1, 1, tz="Europe/Berlin"
    ),
    schedule="0 8 * * *",
    catchup=False,
    max_active_runs=1,
    tags=["northwind", "bigquery", "elt"],
) as dag:

    ingest_raw = BashOperator(
        task_id="ingest_raw",
        bash_command=(
            f"{PYTHON_EXECUTABLE} "
            "-u -m pipelines.main"
        ),
        cwd=PROJECT_DIR,
        execution_timeout=timedelta(minutes=30),
        skip_on_exit_code=None,
        do_xcom_push=False,
    )

    transform_and_validate = BashOperator(
        task_id="transform_and_validate",
        bash_command=(
            f"{PYTHON_EXECUTABLE} "
            "-u -m pipelines.transform"
        ),
        cwd=PROJECT_DIR,
        execution_timeout=timedelta(minutes=30),
        skip_on_exit_code=None,
        do_xcom_push=False,
    )

    ingest_raw >> transform_and_validate