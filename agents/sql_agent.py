import argparse
import json
import os

from decimal import Decimal
from pathlib import Path

import requests
import sqlglot

from dotenv import load_dotenv
from google.cloud import bigquery
from google.api_core.exceptions import BadRequest
from sqlglot import exp
from sqlglot.errors import SqlglotError
from sqlglot.optimizer.scope import traverse_scope

from agents.metrics import Metric, identify_metric


BASE_DIR = Path(__file__).resolve().parents[1]

load_dotenv(BASE_DIR / ".env")


PROJECT_ID = os.environ["GCP_PROJECT_ID"]
LOCATION = os.environ["BQ_LOCATION"]

DATASET = "northwind_analytics"

MODEL = os.getenv(
    "OLLAMA_MODEL",
    "qwen3:4b-instruct-2507-q4_K_M"
)

OLLAMA_URL = "http://127.0.0.1:11434/api/chat"

MAX_BYTES = 100 * 1024 * 1024
MAX_ROWS = 20
MAX_ATTEMPTS = 3


ALLOWED_TABLES = [
    "fact_sales",
    "dim_customers",
    "dim_products",
    "dim_employees",
    "dim_shippers",
    "dim_date",
]

ALLOWED_TABLE_IDS = {
    f"{PROJECT_ID}.{DATASET}.{table}"
    for table in ALLOWED_TABLES
}


SQL_RESPONSE_SCHEMA = {
    "type": "object",
    "properties": {
        "answerable": {"type": "boolean"},
        "sql": {"type": "string"},
        "message": {"type": "string"},
    },
    "required": [
        "answerable",
        "sql",
        "message"
    ],
    "additionalProperties": False,
}


def call_ollama(
    system_prompt: str,
    user_prompt: str
) -> dict:

    payload = {
        "model": MODEL,
        "messages": [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],
        "format": SQL_RESPONSE_SCHEMA,
        "stream": False,
        "options": {
            "temperature": 0,
            "num_ctx": 8192,
            "num_predict": 768
        }
    }

    response = requests.post(
        OLLAMA_URL,
        json=payload,
        timeout=(5, 300)
    )

    response.raise_for_status()

    content = response.json()["message"]["content"]

    result = json.loads(content)

    if not isinstance(result, dict):
        raise ValueError("Invalid model response")

    if not isinstance(result.get("sql"), str):
        raise ValueError("Invalid SQL response")

    if not isinstance(result.get("answerable"), bool):
        raise ValueError("Invalid answerable value")

    return result


def get_database_schema(
    client: bigquery.Client
) -> str:

    schemas = []

    for table_name in ALLOWED_TABLES:

        table_id = (
            f"{PROJECT_ID}.{DATASET}.{table_name}"
        )

        table = client.get_table(table_id)

        if table.table_type != "TABLE":
            raise ValueError(
                f"Expected a physical table: {table_id}"
            )

        columns = [
            f"{field.name}: {field.field_type}"
            for field in table.schema
        ]

        schemas.append(
            f"Table: `{table_id}`\n"
            + "\n".join(columns)
        )

    return "\n\n".join(schemas)


def generate_sql(
    question: str,
    schema: str,
    metric: Metric | None,
    feedback: str = ""
) -> dict:

    system_prompt = f"""
You are a BigQuery SQL analytics agent.

Database schema:

{schema}

Rules:
- Generate GoogleSQL for BigQuery.
- Use only the provided tables and columns.
- Use fully qualified table names.
- Generate exactly one read-only SELECT query.
- Common table expressions are allowed.
- Never generate data modification statements.
- Do not use remote functions or external queries.
- Sales revenue means SUM(net_amount).
- Fact sales grain is one order-product line.
- Join dimensions using their corresponding keys.
- Include descriptive column aliases.
- Do not invent columns or tables.
- If the question cannot be answered,
  set answerable to false.
- Return only the required JSON response.
"""

    if metric is not None:

        system_prompt += f"""
Registered business metric:
{metric.name}

Definition:
{metric.definition}

Return exactly one row with one numeric column.
"""

    user_prompt = f"Question: {question}"

    if feedback:

        user_prompt += (
            f"\nPrevious error: {feedback}\n"
            "Correct the SQL query."
        )

    return call_ollama(
        system_prompt,
        user_prompt
    )


def validate_sql(sql: str) -> str:

    statements = [
        statement
        for statement in sqlglot.parse(
            sql,
            read="bigquery"
        )
        if statement is not None
    ]

    if len(statements) != 1:
        raise ValueError(
            "Only one SQL statement is allowed"
        )

    tree = statements[0]

    if not isinstance(tree, exp.Select):
        raise ValueError(
            "Only SELECT queries are allowed"
        )

    for node in tree.walk():

        if isinstance(
            node,
            (
                exp.Command,
                exp.Anonymous,
                exp.Dot,
                exp.Unnest
            )
        ):
            raise ValueError(
                "Unsupported expression or function"
            )

        if (
            isinstance(node, exp.Select)
            and node.args.get("into")
        ):
            raise ValueError(
                "SELECT INTO is not allowed"
            )

    used_tables = set()

    for scope in traverse_scope(tree):

        for _, (_, source) in (
            scope.selected_sources.items()
        ):

            if isinstance(source, exp.Table):

                if not isinstance(
                    source.this,
                    exp.Identifier
                ):
                    raise ValueError(
                        "Unsupported table expression"
                    )

                table_id = (
                    f"{source.catalog}."
                    f"{source.db}."
                    f"{source.name}"
                )

                if table_id not in ALLOWED_TABLE_IDS:
                    raise ValueError(
                        f"Table is not allowed: {table_id}"
                    )

                used_tables.add(table_id)

    if not used_tables:
        raise ValueError(
            "Query must reference an allowed Gold table"
        )

    return tree.sql(dialect="bigquery")


def dry_run_query(
    client: bigquery.Client,
    sql: str
) -> int:

    job_config = bigquery.QueryJobConfig(
        dry_run=True,
        use_query_cache=False,
        use_legacy_sql=False,
        maximum_bytes_billed=MAX_BYTES
    )

    job = client.query(
        sql,
        job_config=job_config
    )

    if job.statement_type != "SELECT":
        raise ValueError(
            "BigQuery did not confirm a SELECT statement"
        )

    referenced_tables = job.referenced_tables

    if not referenced_tables:
        raise ValueError(
            "Unable to verify referenced tables"
        )

    for table in referenced_tables:

        if isinstance(table, dict):

            table_id = (
                f"{table['projectId']}."
                f"{table['datasetId']}."
                f"{table['tableId']}"
            )

        else:

            table_id = (
                f"{table.project}."
                f"{table.dataset_id}."
                f"{table.table_id}"
            )

        if table_id not in ALLOWED_TABLE_IDS:
            raise ValueError(
                f"Unexpected referenced table: {table_id}"
            )

    estimated_bytes = job.total_bytes_processed

    if estimated_bytes is None:
        raise ValueError(
            "Could not estimate query size"
        )

    if estimated_bytes > MAX_BYTES:
        raise ValueError(
            "Query exceeds the allowed size"
        )

    return estimated_bytes


def execute_query(
    client: bigquery.Client,
    sql: str
) -> tuple[list[dict], int]:

    job_config = bigquery.QueryJobConfig(
        use_legacy_sql=False,
        use_query_cache=False,
        maximum_bytes_billed=MAX_BYTES,
        job_timeout_ms=60_000
    )

    job = client.query(
        sql,
        job_config=job_config
    )

    results = job.result(
        max_results=MAX_ROWS,
        timeout=90
    )

    rows = [dict(row) for row in results]

    return rows, results.total_rows


def extract_numeric_value(
    rows: list[dict],
    total_rows: int
) -> Decimal:

    if (
        total_rows != 1
        or len(rows) != 1
        or len(rows[0]) != 1
    ):
        raise ValueError(
            "Expected one row with one numeric column"
        )

    value = next(iter(rows[0].values()))

    if (
        isinstance(value, bool)
        or not isinstance(
            value,
            (int, float, Decimal)
        )
    ):
        raise ValueError(
            "Result is not a numeric value"
        )

    number = Decimal(str(value))

    if not number.is_finite():
        raise ValueError(
            "Result is not a finite number"
        )

    return number


def get_reference_value(
    client: bigquery.Client,
    metric: Metric
) -> Decimal:

    reference_sql = metric.reference_sql(
        PROJECT_ID,
        DATASET
    )

    reference_sql = validate_sql(reference_sql)

    dry_run_query(
        client,
        reference_sql
    )

    rows, total_rows = execute_query(
        client,
        reference_sql
    )

    return extract_numeric_value(
        rows,
        total_rows
    )


def print_result_table(
    rows: list[dict]
) -> None:

    if not rows:

        print("No matching records found.")
        return

    columns = list(rows[0].keys())

    data = [
        [
            str(row.get(column))
            if row.get(column) is not None
            else "NULL"
            for column in columns
        ]
        for row in rows
    ]

    widths = [
        max(
            len(column),
            max(len(row[i]) for row in data)
        )
        for i, column in enumerate(columns)
    ]

    separator = "-+-".join(
        "-" * width
        for width in widths
    )

    print(
        " | ".join(
            column.ljust(widths[i])
            for i, column in enumerate(columns)
        )
    )

    print(separator)

    for row in data:

        print(
            " | ".join(
                value.ljust(widths[i])
                for i, value in enumerate(row)
            )
        )


def run_agent(
    client: bigquery.Client,
    question: str,
    schema: str,
    show_sql: bool = False
) -> None:

    metric = identify_metric(question)

    feedback = ""
    reference_value = None

    for attempt in range(1, MAX_ATTEMPTS + 1):

        print(
            f"\nAnalyzing question "
            f"(attempt {attempt})..."
        )

        try:

            plan = generate_sql(
                question,
                schema,
                metric,
                feedback
            )

            if not plan["answerable"]:

                if metric is not None:

                    feedback = (
                        "This registered metric can be "
                        "answered using the provided schema."
                    )

                    continue

                print(
                    plan.get(
                        "message",
                        "Question cannot be answered."
                    )
                )

                return

            sql = validate_sql(plan["sql"])

            estimated_bytes = dry_run_query(
                client,
                sql
            )

            if show_sql:

                print("\nGenerated SQL:")
                print(sql)

                print(
                    "\nEstimated data processed: "
                    f"{estimated_bytes / (1024 ** 2):.2f} MB"
                )

            print("Executing validated query...")

            rows, total_rows = execute_query(
                client,
                sql
            )

        except (
            ValueError,
            SqlglotError,
            BadRequest
        ) as error:

            feedback = str(error)

            print(f"Query validation failed: {feedback}")

            continue

        if metric is not None:

            print("Verifying business metric...")

            if reference_value is None:

                # Execute the reference query once.
                # Reuse its value during retries.

                try:

                    reference_value = (
                        get_reference_value(
                            client,
                            metric
                        )
                    )

                except Exception as error:

                    print(
                        "Reference verification failed: "
                        f"{error}"
                    )

                    print(
                        "No verified answer will be returned."
                    )

                    return

            try:

                actual_value = extract_numeric_value(
                    rows,
                    total_rows
                )

            except ValueError as error:

                feedback = str(error)

                print(f"Result validation failed: {feedback}")

                continue

            if actual_value != reference_value:

                print("Business metric mismatch detected.")

                feedback = (
                    "The result does not match the "
                    "registered business metric. "
                    f"Use this definition: "
                    f"{metric.definition}. "
                    "Return exactly one numeric value."
                )

                continue

            formatted_value = format(
                actual_value,
                metric.format_spec
            )

            print("\nAnswer:")
            print(
                f"{metric.label}: {formatted_value}"
            )

            print(
                "\nVerification: Matched trusted "
                "reference query."
            )

            return

        print("\nAnswer:")

        print_result_table(rows)

        if total_rows > len(rows):

            print(
                f"\nShowing {len(rows)} "
                f"of {total_rows} rows."
            )

        print(
            "\nVerification: SQL validated and results "
            "retrieved from BigQuery. "
            "Business interpretation not independently "
            "verified."
        )

        return

    print(
        "\nUnable to produce a valid answer "
        "after the maximum number of attempts."
    )


def main() -> None:

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--show-sql",
        action="store_true",
        help="Display generated SQL and query size"
    )

    args = parser.parse_args()

    client = bigquery.Client(
        project=PROJECT_ID,
        location=LOCATION
    )

    print("Loading database schema...")

    schema = get_database_schema(client)

    print("\nNorthwind AI SQL Agent")
    print(f"Model: {MODEL}")
    print("Automatic execution enabled.")
    print("Type 'exit' to quit.")

    while True:

        question = input(
            "\nAsk a business question: "
        ).strip()

        if question.lower() == "exit":
            break

        if not question:
            continue

        try:

            run_agent(
                client,
                question,
                schema,
                args.show_sql
            )

        except Exception as error:

            print(f"Agent error: {error}")


if __name__ == "__main__":
    main()
