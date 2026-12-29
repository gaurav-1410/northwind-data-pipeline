import logging
from datetime import datetime, timezone

from google.cloud import bigquery


logger = logging.getLogger(__name__)


def create_dataset(
    client: bigquery.Client,
    project_id: str,
    dataset_name: str,
    location: str
) -> None:

    dataset_id = f"{project_id}.{dataset_name}"

    dataset = bigquery.Dataset(dataset_id)
    dataset.location = location

    created = client.create_dataset(
        dataset,
        exists_ok=True
    )

    if created.location.upper() != location.upper():
        raise ValueError(
            f"Dataset is in {created.location}, "
            f"but configured location is {location}"
        )

    logger.info(
        "event=dataset_ready dataset=%s",
        dataset_id
    )


def load_data(
    client: bigquery.Client,
    records: list[dict],
    table_id: str
) -> int:

    if not records:
        logger.warning(
            "event=empty_source table=%s",
            table_id
        )
        return 0

    ingested_at = datetime.now(timezone.utc).isoformat()

    for record in records:
        record["_ingested_at"] = ingested_at

    job_config = bigquery.LoadJobConfig(
        autodetect=True,
        source_format=(
            bigquery.SourceFormat.NEWLINE_DELIMITED_JSON
        ),
        write_disposition=(
            bigquery.WriteDisposition.WRITE_TRUNCATE
        ),
        create_disposition=(
            bigquery.CreateDisposition.CREATE_IF_NEEDED
        )
    )

    load_job = client.load_table_from_json(
        records,
        table_id,
        job_config=job_config
    )

    logger.info(
        "event=load_submitted table=%s job_id=%s",
        table_id,
        load_job.job_id
    )

    load_job.result()

    extracted_rows = len(records)
    loaded_rows = load_job.output_rows

    if extracted_rows != loaded_rows:
        raise RuntimeError(
            f"Row count mismatch for {table_id}: "
            f"extracted={extracted_rows}, "
            f"loaded={loaded_rows}"
        )

    logger.info(
        "event=load_complete table=%s extracted=%s loaded=%s",
        table_id,
        extracted_rows,
        loaded_rows
    )

    return loaded_rows