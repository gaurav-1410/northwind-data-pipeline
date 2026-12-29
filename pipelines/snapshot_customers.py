import argparse
import logging
import os
import uuid
from pathlib import Path

from dotenv import load_dotenv
from google.cloud import bigquery

from ingestion.load import create_dataset
from pipelines.quality_checks import run_quality_checks
from utils.logger import setup_logging


logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parents[1]

HISTORY_DATASET = "northwind_history"

SCHEMA = [
    bigquery.SchemaField(
        "customer_id", "STRING", mode="REQUIRED"
    ),
    bigquery.SchemaField("company_name", "STRING"),
    bigquery.SchemaField("contact_name", "STRING"),
    bigquery.SchemaField("contact_title", "STRING"),
    bigquery.SchemaField("city", "STRING"),
    bigquery.SchemaField("region", "STRING"),
    bigquery.SchemaField("country", "STRING"),
    bigquery.SchemaField("postal_code", "STRING"),
    bigquery.SchemaField(
        "state_hash", "STRING", mode="REQUIRED"
    ),
    bigquery.SchemaField(
        "observed_at", "TIMESTAMP", mode="REQUIRED"
    ),
    bigquery.SchemaField(
        "change_type", "STRING", mode="REQUIRED"
    ),
]


def validate_snapshot(client: bigquery.Client) -> None:

    query = """
        SELECT
            COUNT(*) AS total_rows,
            COUNT(DISTINCT NULLIF(customer_id, ''))
                AS unique_keys,
            COUNTIF(customer_id = 'ALFKI')
                AS demo_customer_count,
            COUNTIF(customer_id = 'DEMO1')
                AS demo_id_conflicts
        FROM `northwind_staging.stg_customers`
    """

    result = next(iter(client.query(query).result()))

    if (
        result.total_rows == 0
        or result.total_rows != result.unique_keys
    ):
        raise ValueError("Invalid source customer keys")

    if result.demo_customer_count != 1:
        raise ValueError("Expected one ALFKI customer")

    if result.demo_id_conflicts != 0:
        raise ValueError("DEMO1 already exists in source")

    logger.info("Customer snapshot validation passed")


def detect_changes(
    client: bigquery.Client,
    scenario: str
) -> list[dict]:

    query = (
        BASE_DIR / "sql" / "history" / "01_detect_changes.sql"
    ).read_text(encoding="utf-8")

    job_config = bigquery.QueryJobConfig(
        query_parameters=[
            bigquery.ScalarQueryParameter(
                "scenario",
                "STRING",
                scenario
            )
        ]
    )

    results = client.query(
        query,
        job_config=job_config
    ).result()

    records = []

    for row in results:

        record = dict(row.items())

        record["observed_at"] = (
            record["observed_at"].isoformat()
        )

        records.append(record)

    return records


def append_changes(
    client: bigquery.Client,
    table_id: str,
    records: list[dict]
) -> None:

    if not records:
        logger.info("No changes detected. Skipping load.")
        return

    job_config = bigquery.LoadJobConfig(
        schema=SCHEMA,
        source_format=(
            bigquery.SourceFormat.NEWLINE_DELIMITED_JSON
        ),
        write_disposition=(
            bigquery.WriteDisposition.WRITE_APPEND
        )
    )

    job = client.load_table_from_json(
        records,
        table_id,
        job_config=job_config
    )

    job.result()

    if job.output_rows != len(records):
        raise RuntimeError("History load row count mismatch")

    logger.info(
        "event=history_appended rows=%s job_id=%s",
        job.output_rows,
        job.job_id
    )


def main(scenario: str):

    load_dotenv()

    project_id = os.environ["GCP_PROJECT_ID"]
    location = os.environ["BQ_LOCATION"]

    client = bigquery.Client(
        project=project_id,
        location=location
    )

    validate_snapshot(client)

    create_dataset(
        client,
        project_id,
        HISTORY_DATASET,
        location
    )

    table_id = (
        f"{project_id}.{HISTORY_DATASET}.customer_changes"
    )

    table = bigquery.Table(
        table_id,
        schema=SCHEMA
    )

    client.create_table(
        table,
        exists_ok=True
    )

    records = detect_changes(
        client,
        scenario
    )

    new_records = sum(
        record["change_type"] == "NEW"
        for record in records
    )

    changed_records = sum(
        record["change_type"] == "CHANGED"
        for record in records
    )

    logger.info(
        "scenario=%s new_records=%s changed_records=%s",
        scenario,
        new_records,
        changed_records
    )

    append_changes(
        client,
        table_id,
        records
    )

    view_query = (
        BASE_DIR
        / "sql"
        / "history"
        / "02_dim_customers_scd2.sql"
    ).read_text(encoding="utf-8")

    client.query(view_query).result()

    run_quality_checks(
        client,
        BASE_DIR / "sql" / "quality" / "history"
    )

    logger.info("Customer history pipeline completed")


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--scenario",
        choices=["baseline", "changed"],
        required=True
    )

    args = parser.parse_args()

    setup_logging(uuid.uuid4().hex[:12])

    try:
        main(args.scenario)

    except Exception:
        logger.exception("Customer history pipeline failed")
        raise SystemExit(1)