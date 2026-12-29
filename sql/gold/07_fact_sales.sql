CREATE OR REPLACE TABLE `northwind_analytics.fact_sales` AS

SELECT
    FARM_FINGERPRINT(
        CONCAT(
            'sales:',
            CAST(d.order_id AS STRING),
            ':',
            CAST(d.product_id AS STRING)
        )
    ) AS sales_key,

    d.order_id,
    d.product_id,

    FARM_FINGERPRINT(
        CONCAT('customer:', NULLIF(o.customer_id, ''))
    ) AS customer_key,

    FARM_FINGERPRINT(
        CONCAT('product:', CAST(d.product_id AS STRING))
    ) AS product_key,

    FARM_FINGERPRINT(
        CONCAT('employee:', CAST(o.employee_id AS STRING))
    ) AS employee_key,

    FARM_FINGERPRINT(
        CONCAT('shipper:', CAST(o.shipper_id AS STRING))
    ) AS shipper_key,

    CAST(
        FORMAT_DATE('%Y%m%d', o.order_date) AS INT64
    ) AS order_date_key,

    CAST(
        FORMAT_DATE('%Y%m%d', o.required_date) AS INT64
    ) AS required_date_key,

    CAST(
        FORMAT_DATE('%Y%m%d', o.shipped_date) AS INT64
    ) AS shipped_date_key,

    o.ship_country,

    d.quantity,
    d.unit_price,
    d.discount_rate,
    d.gross_amount,
    d.discount_amount,
    d.net_amount,

    d.ingested_at AS detail_ingested_at,
    o.order_id IS NOT NULL AS has_matching_order

FROM `northwind_staging.stg_order_details` AS d

LEFT JOIN `northwind_staging.stg_orders` AS o
    ON d.order_id = o.order_id;