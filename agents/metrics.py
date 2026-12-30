import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Metric:

    name: str
    label: str
    definition: str
    table: str
    expression: str
    aliases: tuple[str, ...]
    format_spec: str

    def reference_sql(
        self,
        project_id: str,
        dataset: str
    ) -> str:

        return f"""
        SELECT
            {self.expression} AS metric_value
        FROM `{project_id}.{dataset}.{self.table}`
        """


METRICS = (

    Metric(
        name="total_customers",
        label="Total customers",
        definition="Count of unique customer IDs.",
        table="dim_customers",
        expression="COUNT(DISTINCT customer_id)",
        aliases=(
            "how many customers do we have",
            "how many customers are there",
            "total customers",
            "what is the total number of customers",
        ),
        format_spec=",.0f",
    ),

    Metric(
        name="total_products",
        label="Total products",
        definition="Count of unique product IDs.",
        table="dim_products",
        expression="COUNT(DISTINCT product_id)",
        aliases=(
            "how many products do we have",
            "how many products are there",
            "total products",
            "what is the total number of products",
        ),
        format_spec=",.0f",
    ),

    Metric(
        name="total_revenue",
        label="Total net sales revenue",
        definition="Sum of net_amount after discounts.",
        table="fact_sales",
        expression="COALESCE(SUM(net_amount), 0)",
        aliases=(
            "what is our total revenue",
            "what is our total sales revenue",
            "what is the total revenue",
            "what is the total sales revenue",
            "total revenue",
            "total net sales",
        ),
        format_spec=",.2f",
    ),

    Metric(
        name="total_quantity",
        label="Total quantity sold",
        definition="Sum of quantity in the sales fact table.",
        table="fact_sales",
        expression="COALESCE(SUM(quantity), 0)",
        aliases=(
            "total quantity sold",
            "how many units have we sold",
            "what is the total quantity sold",
        ),
        format_spec=",.0f",
    ),

)


def normalize_question(question: str) -> str:

    question = question.casefold()

    question = re.sub(
        r"[^a-z0-9\s]",
        "",
        question
    )

    return " ".join(question.split())


def identify_metric(question: str) -> Metric | None:

    normalized = normalize_question(question)

    for metric in METRICS:

        if normalized in metric.aliases:
            return metric

    return None