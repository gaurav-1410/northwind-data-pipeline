import logging
from pathlib import Path

from google.cloud import bigquery


logger = logging.getLogger(__name__)


def run_quality_checks(
    client: bigquery.Client,
    folder: Path
) -> None:

    sql_files = sorted(folder.glob("*.sql"))

    if not sql_files:
        raise FileNotFoundError(
            f"No quality checks found in {folder}"
        )

    passed = 0
    warnings = 0
    failures = []

    for sql_file in sql_files:

        logger.info(
            "event=quality_file_started file=%s",
            sql_file.name
        )

        query = sql_file.read_text(encoding="utf-8")

        job = client.query(query)

        results = list(job.result())

        if not results:
            raise RuntimeError(
                f"Quality query returned no results: {sql_file}"
            )

        for row in results:

            check_name = row["check_name"]
            severity = row["severity"]
            failed_count = row["failed_count"]

            if severity not in {"ERROR", "WARNING"}:
                raise ValueError(
                    f"Invalid severity: {severity}"
                )

            if (
                not isinstance(failed_count, int)
                or failed_count < 0
            ):
                raise ValueError(
                    f"Invalid failed_count: {check_name}"
                )

            if failed_count == 0:

                passed += 1

                logger.info(
                    "event=quality_passed check=%s",
                    check_name
                )

            elif severity == "WARNING":

                warnings += 1

                logger.warning(
                    "event=quality_warning "
                    "check=%s failed_count=%s",
                    check_name,
                    failed_count
                )

            else:

                failures.append(check_name)

                logger.error(
                    "event=quality_failed "
                    "check=%s failed_count=%s",
                    check_name,
                    failed_count
                )

    logger.info(
        "event=quality_summary "
        "layer=%s passed=%s warnings=%s failures=%s",
        folder.name,
        passed,
        warnings,
        len(failures)
    )

    if failures:

        raise RuntimeError(
            "Critical data quality checks failed: "
            + ", ".join(failures)
        )