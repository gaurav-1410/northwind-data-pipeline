SELECT
    'valid_order_line_values' AS check_name,
    'ERROR' AS severity,

    COUNTIF(
        quantity IS NULL
        OR quantity <= 0
        OR unit_price IS NULL
        OR unit_price < 0
        OR discount_rate IS NULL
        OR discount_rate NOT BETWEEN 0 AND 1
        OR net_amount IS NULL
    ) AS failed_count

FROM `northwind_staging.stg_order_details`

UNION ALL

SELECT
    'valid_product_prices',
    'ERROR',
    COUNTIF(
        unit_price IS NULL
        OR unit_price < 0
    )

FROM `northwind_staging.stg_products`

UNION ALL

SELECT
    'valid_inventory',
    'ERROR',
    COUNTIF(
        units_in_stock < 0
        OR units_on_order < 0
        OR reorder_level < 0
    )

FROM `northwind_staging.stg_products`

UNION ALL

SELECT
    'order_date_not_null',
    'ERROR',
    COUNTIF(order_date IS NULL)

FROM `northwind_staging.stg_orders`

UNION ALL

SELECT
    'valid_shipping_dates',
    'WARNING',
    COUNTIF(
        shipped_date < order_date
        OR required_date < order_date
    )

FROM `northwind_staging.stg_orders`

UNION ALL

SELECT
    'missing_order_references',
    'WARNING',
    COUNTIF(
        employee_id IS NULL
        OR shipper_id IS NULL
    )

FROM `northwind_staging.stg_orders`;