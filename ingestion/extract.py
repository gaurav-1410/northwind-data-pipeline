import logging
from urllib.parse import urljoin

import requests

logger = logging.getLogger(__name__)


def get_json(
    session: requests.Session,
    url: str
) -> tuple[dict, str]:

    response = session.get(
        url,
        timeout=(5, 30)
    )

    response.raise_for_status()

    data = response.json()

    if not isinstance(data, dict):
        raise ValueError("Invalid API response")

    if not isinstance(data.get("value"), list):
        raise ValueError("Expected OData value list")

    return data, response.url


def discover_endpoints(
    base_url: str,
    session: requests.Session
) -> dict:

    data, _ = get_json(
        session,
        base_url.rstrip("/") + "/"
    )

    return {
        item["name"]: item["url"]
        for item in data["value"]
        if item.get("kind", "EntitySet") == "EntitySet"
    }


def extract_data(
    base_url: str,
    endpoint: str,
    session: requests.Session
) -> list[dict]:

    url = urljoin(
        base_url.rstrip("/") + "/",
        endpoint
    )

    records = []
    visited_urls = set()
    page = 1

    while url:

        if url in visited_urls:
            raise RuntimeError(
                f"Pagination loop detected: {endpoint}"
            )

        visited_urls.add(url)

        data, response_url = get_json(session, url)

        rows = data["value"]

        for row in rows:
            cleaned_row = {
                key: value
                for key, value in row.items()
                if "@" not in key
                and key not in {"Photo", "Picture"}
            }

            records.append(cleaned_row)

        logger.info(
            "endpoint=%s page=%s rows=%s",
            endpoint,
            page,
            len(rows)
        )

        next_link = data.get("@odata.nextLink")

        url = (
            urljoin(response_url, next_link)
            if next_link
            else None
        )

        page += 1

    logger.info(
        "event=extraction_complete endpoint=%s total_rows=%s",
        endpoint,
        len(records)
    )

    return records