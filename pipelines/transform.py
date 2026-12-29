import logging
import os
import time
import uuid
from pathlib import Path

from dotenv import load_dotenv
from google.cloud import bigquery

from ingestion.load import create_dataset
from pipelines.quality_checks import run_quality_checks
from utils.logger import setup_logging


logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parents[1]


def execute_sql_files(
    client: bigquery.Client,
    folder: Path
) -> None:

    sql_files = sorted(folder.glob("*.sql"))

    if not sql_files:
        raise FileNotFoundError(
            f"No SQL files found in {folder}"
        )

    for sql_file in sql_files:

        start_time = time.perf_counter()

        logger.info(
            "event=transformation_started file=%s",
            sql_file.name
        )

        query = sql_file.read_text(encoding="utf-8")

        query_job = client.query(query)

        query_job.result()

        logger.info(
            "event=transformation_complete "
            "file=%s job_id=%s duration=%.2fs",
            sql_file.name,
            query_job.job_id,
            time.perf_counter() - start_time
        )


def main():

    load_dotenv()

    project_id = os.environ["GCP_PROJECT_ID"]
    location = os.environ["BQ_LOCATION"]

    client = bigquery.Client(
        project=project_id,
        location=location
    )

    create_dataset(
        client,
        project_id,
        "northwind_staging",
        location
    )

    # Step 1: Silver transformations

    logger.info("Starting Silver transformations")

    execute_sql_files(
        client,
        BASE_DIR / "sql" / "silver"
    )

    # Step 2: Silver data quality

    logger.info("Starting Silver quality checks")

    run_quality_checks(
        client,
        BASE_DIR / "sql" / "quality" / "silver"
    )

    # Step 3: Gold transformations

    create_dataset(
        client,
        project_id,
        "northwind_analytics",
        location
    )

    logger.info("Starting Gold transformations")

    execute_sql_files(
        client,
        BASE_DIR / "sql" / "gold"
    )

    # Step 4: Gold data quality

    logger.info("Starting Gold quality checks")

    run_quality_checks(
        client,
        BASE_DIR / "sql" / "quality" / "gold"
    )

    logger.info("All transformations and checks completed")


if __name__ == "__main__":

    run_id = uuid.uuid4().hex[:12]

    setup_logging(run_id)

    start_time = time.perf_counter()

    try:

        main()

        logger.info(
            "event=transformation_pipeline_success "
            "duration=%.2fs",
            time.perf_counter() - start_time
        )

    except Exception:

        logger.exception(
            "event=transformation_pipeline_failed"
        )

        raise SystemExit(1)