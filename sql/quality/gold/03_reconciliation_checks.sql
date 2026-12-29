WITH silver AS (

    SELECT
        COUNT(*) AS total_rows,
        COALESCE(SUM(net_amount), 0) AS revenue,
        COALESCE(SUM(quantity), 0) AS quantity

    FROM `northwind_staging.stg_order_details`

),

gold AS (

    SELECT
        COUNT(*) AS total_rows,
        COALESCE(SUM(net_amount), 0) AS revenue,
        COALESCE(SUM(quantity), 0) AS quantity

    FROM `northwind_analytics.fact_sales`

),

monthly AS (

    SELECT
        COALESCE(SUM(total_order_lines), 0) AS total_rows,
        COALESCE(SUM(net_sales), 0) AS revenue

    FROM `northwind_analytics.monthly_sales`

)

SELECT
    'silver_gold_row_reconciliation' AS check_name,
    'ERROR' AS severity,
    ABS(s.total_rows - g.total_rows) AS failed_count

FROM silver AS s
CROSS JOIN gold AS g

UNION ALL

SELECT
    'silver_gold_revenue_reconciliation',
    'ERROR',
    IF(s.revenue = g.revenue, 0, 1)

FROM silver AS s
CROSS JOIN gold AS g

UNION ALL

SELECT
    'silver_gold_quantity_reconciliation',
    'ERROR',
    IF(s.quantity = g.quantity, 0, 1)

FROM silver AS s
CROSS JOIN gold AS g

UNION ALL

SELECT
    'monthly_sales_row_reconciliation',
    'ERROR',
    ABS(g.total_rows - m.total_rows)

FROM gold AS g
CROSS JOIN monthly AS m

UNION ALL

SELECT
    'monthly_sales_revenue_reconciliation',
    'ERROR',
    IF(g.revenue = m.revenue, 0, 1)

FROM gold AS g
CROSS JOIN monthly AS m

UNION ALL

SELECT
    'fact_sales_unmatched_orders',
    'ERROR',
    COUNTIF(NOT has_matching_order)

FROM `northwind_analytics.fact_sales`;