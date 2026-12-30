import argparse

from decimal import Decimal
from typing import TypedDict

from google.cloud import bigquery
from google.api_core.exceptions import BadRequest

from langgraph.graph import StateGraph, START, END
from sqlglot.errors import SqlglotError

from agents.metrics import (
    METRICS,
    identify_metric
)

from agents.sql_agent import (
    PROJECT_ID,
    LOCATION,
    MODEL,
    MAX_ATTEMPTS,
    get_database_schema,
    generate_sql,
    validate_sql,
    dry_run_query,
    execute_query,
    get_reference_value,
    extract_numeric_value,
    print_result_table
)


METRIC_LOOKUP = {
    metric.name: metric
    for metric in METRICS
}


class AgentState(TypedDict, total=False):

    question: str
    metric_name: str | None

    attempts: int
    feedback: str

    sql: str
    estimated_bytes: int

    rows: list[dict]
    total_rows: int

    reference_value: str | None
    verified: bool

    status: str
    message: str


def get_metric(state: AgentState):

    return METRIC_LOOKUP.get(
        state.get("metric_name") or ""
    )


def retry_update(error) -> dict:

    return {
        "status": "retry",
        "feedback": str(error),
        "message": str(error)
    }


def failure_update(error) -> dict:

    return {
        "status": "failed",
        "message": str(error)
    }


def build_graph(
    client: bigquery.Client,
    schema: str
):

    def prepare_node(
        state: AgentState
    ) -> dict:

        metric = identify_metric(
            state["question"]
        )

        return {
            "metric_name": (
                metric.name if metric else None
            ),
            "attempts": 0,
            "feedback": "",
            "reference_value": None,
            "verified": False,
            "status": "continue",
            "message": ""
        }


    def generate_node(
        state: AgentState
    ) -> dict:

        attempt = state["attempts"] + 1

        print(
            f"\nGenerating SQL "
            f"(attempt {attempt})..."
        )

        updates = {
            "attempts": attempt,
            "sql": "",
            "estimated_bytes": 0,
            "rows": [],
            "total_rows": 0,
            "verified": False,
            "message": ""
        }

        try:

            plan = generate_sql(
                state["question"],
                schema,
                get_metric(state),
                state.get("feedback", "")
            )

            if not plan["answerable"]:

                if get_metric(state) is not None:

                    return {
                        **updates,
                        **retry_update(
                            "Use the registered metric definition."
                        )
                    }

                return {
                    **updates,
                    "status": "refused",
                    "message": plan.get(
                        "message",
                        "Question cannot be answered."
                    )
                }

            return {
                **updates,
                "sql": plan["sql"],
                "status": "continue"
            }

        except ValueError as error:

            return {
                **updates,
                **retry_update(error)
            }

        except Exception as error:

            return {
                **updates,
                **failure_update(error)
            }


    def validate_node(
        state: AgentState
    ) -> dict:

        print("Validating SQL...")

        try:

            sql = validate_sql(
                state["sql"]
            )

            estimated_bytes = dry_run_query(
                client,
                sql
            )

            return {
                "sql": sql,
                "estimated_bytes": estimated_bytes,
                "status": "continue"
            }

        except (
            ValueError,
            SqlglotError,
            BadRequest
        ) as error:

            return retry_update(error)

        except Exception as error:

            return failure_update(error)


    def execute_node(
        state: AgentState
    ) -> dict:

        print("Executing validated query...")

        try:

            rows, total_rows = execute_query(
                client,
                state["sql"]
            )

            return {
                "rows": rows,
                "total_rows": total_rows,
                "status": "continue"
            }

        except BadRequest as error:

            return retry_update(error)

        except Exception as error:

            return failure_update(error)


    def verify_node(
        state: AgentState
    ) -> dict:

        metric = get_metric(state)

        if metric is None:

            return {
                "verified": False,
                "status": "success",
                "message": (
                    "Business interpretation is not "
                    "independently verified."
                )
            }

        print("Verifying business metric...")

        reference = state.get("reference_value")

        if reference is None:

            try:

                reference = str(
                    get_reference_value(
                        client,
                        metric
                    )
                )

            except Exception as error:

                return failure_update(
                    f"Reference verification failed: {error}"
                )

        try:

            actual_value = extract_numeric_value(
                state["rows"],
                state["total_rows"]
            )

        except ValueError as error:

            return {
                "reference_value": reference,
                **retry_update(error)
            }

        reference_value = Decimal(reference)

        if actual_value != reference_value:

            print("Business metric mismatch detected.")

            return {
                "reference_value": reference,
                **retry_update(
                    "Result does not match the registered "
                    f"business metric: {metric.definition}"
                )
            }

        formatted_value = format(
            actual_value,
            metric.format_spec
        )

        return {
            "reference_value": reference,
            "verified": True,
            "status": "success",
            "message": (
                f"{metric.label}: {formatted_value}"
            )
        }


    def finish_node(
        state: AgentState
    ) -> dict:

        if state["status"] == "retry":

            return {
                "status": "failed",
                "message": (
                    "Unable to generate a valid answer "
                    "after the maximum number of attempts. "
                    f"Last error: {state.get('feedback', '')}"
                )
            }

        return {
            "status": state["status"]
        }


    def route(
        state: AgentState
    ) -> str:

        status = state["status"]

        if status == "continue":
            return "next"

        if (
            status == "retry"
            and state["attempts"] < MAX_ATTEMPTS
        ):
            return "retry"

        return "finish"


    graph = StateGraph(AgentState)

    graph.add_node("prepare", prepare_node)
    graph.add_node("generate", generate_node)
    graph.add_node("validate", validate_node)
    graph.add_node("execute", execute_node)
    graph.add_node("verify", verify_node)
    graph.add_node("finish", finish_node)

    graph.add_edge(START, "prepare")
    graph.add_edge("prepare", "generate")

    graph.add_conditional_edges(
        "generate",
        route,
        {
            "next": "validate",
            "retry": "generate",
            "finish": "finish"
        }
    )

    graph.add_conditional_edges(
        "validate",
        route,
        {
            "next": "execute",
            "retry": "generate",
            "finish": "finish"
        }
    )

    graph.add_conditional_edges(
        "execute",
        route,
        {
            "next": "verify",
            "retry": "generate",
            "finish": "finish"
        }
    )

    graph.add_conditional_edges(
        "verify",
        route,
        {
            "next": "finish",
            "retry": "generate",
            "finish": "finish"
        }
    )

    graph.add_edge("finish", END)

    return graph.compile()


def display_answer(
    state: AgentState,
    show_sql: bool
) -> None:

    if state["status"] != "success":

        print(
            "\nAgent stopped:",
            state.get("message", "Unknown error")
        )

        return

    if show_sql:

        print("\nGenerated SQL:")
        print(state["sql"])

        print(
            "\nEstimated data processed: "
            f"{state['estimated_bytes'] / (1024 ** 2):.2f} MB"
        )

    print("\nAnswer:")

    if state["verified"]:

        print(state["message"])

        print(
            "\nVerification: Matched trusted "
            "reference query."
        )

    else:

        print_result_table(
            state["rows"]
        )

        if state["total_rows"] > len(state["rows"]):

            print(
                f"\nShowing {len(state['rows'])} "
                f"of {state['total_rows']} rows."
            )

        print(
            "\nVerification:",
            state["message"]
        )


def main() -> None:

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--show-sql",
        action="store_true"
    )

    parser.add_argument(
        "--show-graph",
        action="store_true"
    )

    args = parser.parse_args()

    client = bigquery.Client(
        project=PROJECT_ID,
        location=LOCATION
    )

    print("Loading database schema...")

    schema = get_database_schema(client)

    graph = build_graph(
        client,
        schema
    )

    if args.show_graph:

        print(
            graph.get_graph().draw_mermaid()
        )

        return

    print("\nNorthwind LangGraph SQL Agent")
    print(f"Model: {MODEL}")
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

            final_state = graph.invoke(
                {"question": question},
                config={"recursion_limit": 25}
            )

            display_answer(
                final_state,
                args.show_sql
            )

        except Exception as error:

            print(f"Agent error: {error}")


if __name__ == "__main__":
    main()