import logging
from pathlib import Path


def setup_logging(run_id: str) -> None:

    log_directory = Path("logs")
    log_directory.mkdir(exist_ok=True)

    log_file = log_directory / f"pipeline_{run_id}.log"

    logging.basicConfig(
        level=logging.INFO,
        format=(
            "%(asctime)s | "
            "%(levelname)s | "
            f"run_id={run_id} | "
            "%(name)s | "
            "%(message)s"
        ),
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler()
        ]
    )