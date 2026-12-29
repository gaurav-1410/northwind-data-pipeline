WITH metrics AS (

    SELECT
        'customers' AS table_name,
        COUNT(*) AS total_rows,
        COUNT(DISTINCT NULLIF(customer_id, '')) AS distinct_keys,
        MAX(ingested_at) AS latest_ingestion
    FROM `northwind_staging.stg_customers`

    UNION ALL

    SELECT 'employees', COUNT(*),
        COUNT(DISTINCT employee_id), MAX(ingested_at)
    FROM `northwind_staging.stg_employees`

    UNION ALL

    SELECT 'products', COUNT(*),
        COUNT(DISTINCT product_id), MAX(ingested_at)
    FROM `northwind_staging.stg_products`

    UNION ALL

    SELECT 'orders', COUNT(*),
        COUNT(DISTINCT order_id), MAX(ingested_at)
    FROM `northwind_staging.stg_orders`

    UNION ALL

    SELECT 'order_details', COUNT(*),
        COUNT(DISTINCT CONCAT(
            CAST(order_id AS STRING), ':',
            CAST(product_id AS STRING)
        )),
        MAX(ingested_at)
    FROM `northwind_staging.stg_order_details`

    UNION ALL

    SELECT 'suppliers', COUNT(*),
        COUNT(DISTINCT supplier_id), MAX(ingested_at)
    FROM `northwind_staging.stg_suppliers`

    UNION ALL

    SELECT 'categories', COUNT(*),
        COUNT(DISTINCT category_id), MAX(ingested_at)
    FROM `northwind_staging.stg_categories`

    UNION ALL

    SELECT 'shippers', COUNT(*),
        COUNT(DISTINCT shipper_id), MAX(ingested_at)
    FROM `northwind_staging.stg_shippers`

    UNION ALL

    SELECT 'regions', COUNT(*),
        COUNT(DISTINCT region_id), MAX(ingested_at)
    FROM `northwind_staging.stg_regions`

    UNION ALL

    SELECT 'territories', COUNT(*),
        COUNT(DISTINCT NULLIF(territory_id, '')),
        MAX(ingested_at)
    FROM `northwind_staging.stg_territories`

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
FROM metrics

UNION ALL

SELECT
    CONCAT(table_name, '_freshness'),
    'WARNING',
    IF(
        latest_ingestion IS NULL
        OR latest_ingestion < TIMESTAMP_SUB(
            CURRENT_TIMESTAMP(),
            INTERVAL 48 HOUR
        ),
        1,
        0
    )
FROM metrics;