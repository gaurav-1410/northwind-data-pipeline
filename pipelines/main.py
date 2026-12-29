import logging
import os
import time
import uuid

from dotenv import load_dotenv
from google.cloud import bigquery

from config.endpoints import TABLES, OPTIONAL_TABLES
from ingestion.extract import discover_endpoints, extract_data
from ingestion.load import create_dataset, load_data
from utils.http_client import create_session
from utils.logger import setup_logging


logger = logging.getLogger(__name__)


def main():

    load_dotenv()

    project_id = os.environ["GCP_PROJECT_ID"]
    dataset_name = os.environ["BQ_DATASET"]
    location = os.environ["BQ_LOCATION"]
    base_url = os.environ["API_BASE_URL"]

    client = bigquery.Client(
        project=project_id,
        location=location
    )

    total_rows = 0
    loaded_tables = 0
    skipped_tables = 0

    with create_session() as session:

        available = discover_endpoints(
            base_url,
            session
        )

        missing = set(TABLES) - set(available)

        if missing:
            raise ValueError(
                f"Required endpoints unavailable: {missing}"
            )

        create_dataset(
            client,
            project_id,
            dataset_name,
            location
        )

        all_tables = {**TABLES, **OPTIONAL_TABLES}

        for endpoint, table_name in all_tables.items():

            if endpoint not in available:
                logger.warning(
                    "event=endpoint_unavailable endpoint=%s",
                    endpoint
                )

                skipped_tables += 1
                continue

            table_start = time.perf_counter()

            logger.info(
                "event=table_started endpoint=%s",
                endpoint
            )

            table_id = (
                f"{project_id}.{dataset_name}.{table_name}"
            )

            records = extract_data(
                base_url,
                available[endpoint],
                session
            )

            if not records:

                if endpoint in TABLES:
                    raise ValueError(
                        f"Required endpoint is empty: {endpoint}"
                    )

                logger.warning(
                    "event=empty_source endpoint=%s",
                    endpoint
                )

                skipped_tables += 1
                continue

            loaded_rows = load_data(
                client,
                records,
                table_id
            )

            total_rows += loaded_rows
            loaded_tables += 1

            logger.info(
                "event=table_complete table=%s duration=%.2fs",
                table_name,
                time.perf_counter() - table_start
            )

    logger.info(
        "event=pipeline_summary "
        "loaded_tables=%s skipped_tables=%s total_rows=%s",
        loaded_tables,
        skipped_tables,
        total_rows
    )


if __name__ == "__main__":

    run_id = uuid.uuid4().hex[:12]

    setup_logging(run_id)

    start_time = time.perf_counter()

    logger.info("event=pipeline_started")

    try:
        main()

        logger.info(
            "event=pipeline_success duration=%.2fs",
            time.perf_counter() - start_time
        )

    except Exception:

        logger.exception(
            "event=pipeline_failed duration=%.2fs",
            time.perf_counter() - start_time
        )

        raise SystemExit(1)