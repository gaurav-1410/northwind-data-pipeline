WITH metrics AS (

    SELECT
        'dim_customers' AS table_name,
        COUNT(*) AS total_rows,
        COUNT(DISTINCT customer_key) AS distinct_keys
    FROM `northwind_analytics.dim_customers`

    UNION ALL

    SELECT 'dim_products', COUNT(*),
        COUNT(DISTINCT product_key)
    FROM `northwind_analytics.dim_products`

    UNION ALL

    SELECT 'dim_employees', COUNT(*),
        COUNT(DISTINCT employee_key)
    FROM `northwind_analytics.dim_employees`

    UNION ALL

    SELECT 'dim_shippers', COUNT(*),
        COUNT(DISTINCT shipper_key)
    FROM `northwind_analytics.dim_shippers`

    UNION ALL

    SELECT 'dim_date', COUNT(*),
        COUNT(DISTINCT date_key)
    FROM `northwind_analytics.dim_date`

    UNION ALL

    SELECT 'fact_sales', COUNT(*),
        COUNT(DISTINCT sales_key)
    FROM `northwind_analytics.fact_sales`

)

SELECT
    CONCAT(table_name, '_key_integrity') AS check_name,
    'ERROR' AS severity,
    total_rows - distinct_keys AS failed_count

FROM metrics

UNION ALL

SELECT
    CONCAT(table_name, '_not_empty'),
    'ERROR',
    IF(total_rows = 0, 1, 0)

FROM metrics;