SELECT
    'fact_valid_customer' AS check_name,
    'ERROR' AS severity,
    COUNT(*) AS failed_count

FROM `northwind_analytics.fact_sales` AS f

WHERE NOT EXISTS (
    SELECT 1
    FROM `northwind_analytics.dim_customers` AS c
    WHERE c.customer_key = f.customer_key
)

UNION ALL

SELECT
    'fact_valid_product',
    'ERROR',
    COUNT(*)

FROM `northwind_analytics.fact_sales` AS f

WHERE NOT EXISTS (
    SELECT 1
    FROM `northwind_analytics.dim_products` AS p
    WHERE p.product_key = f.product_key
)

UNION ALL

SELECT
    'fact_valid_employee',
    'ERROR',
    COUNT(*)

FROM `northwind_analytics.fact_sales` AS f

WHERE f.employee_key IS NOT NULL

AND NOT EXISTS (
    SELECT 1
    FROM `northwind_analytics.dim_employees` AS e
    WHERE e.employee_key = f.employee_key
)

UNION ALL

SELECT
    'fact_valid_shipper',
    'ERROR',
    COUNT(*)

FROM `northwind_analytics.fact_sales` AS f

WHERE f.shipper_key IS NOT NULL

AND NOT EXISTS (
    SELECT 1
    FROM `northwind_analytics.dim_shippers` AS s
    WHERE s.shipper_key = f.shipper_key
)

UNION ALL

SELECT
    'fact_valid_order_date',
    'ERROR',
    COUNT(*)

FROM `northwind_analytics.fact_sales` AS f

WHERE NOT EXISTS (
    SELECT 1
    FROM `northwind_analytics.dim_date` AS d
    WHERE d.date_key = f.order_date_key
)

UNION ALL

SELECT
    'fact_valid_shipped_date',
    'ERROR',
    COUNT(*)

FROM `northwind_analytics.fact_sales` AS f

WHERE f.shipped_date_key IS NOT NULL

AND NOT EXISTS (
    SELECT 1
    FROM `northwind_analytics.dim_date` AS d
    WHERE d.date_key = f.shipped_date_key
)

UNION ALL

SELECT
    'fact_valid_required_date',
    'ERROR',
    COUNT(*)

FROM `northwind_analytics.fact_sales` AS f

WHERE f.required_date_key IS NOT NULL

AND NOT EXISTS (
    SELECT 1
    FROM `northwind_analytics.dim_date` AS d
    WHERE d.date_key = f.required_date_key
);