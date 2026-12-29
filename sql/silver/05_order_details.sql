CREATE OR REPLACE VIEW `northwind_staging.stg_order_details` AS

WITH standardized AS (

    SELECT DISTINCT
        SAFE_CAST(OrderID AS INT64) AS order_id,
        SAFE_CAST(ProductID AS INT64) AS product_id,
        SAFE_CAST(UnitPrice AS NUMERIC) AS unit_price,
        SAFE_CAST(Quantity AS INT64) AS quantity,
        SAFE_CAST(Discount AS NUMERIC) AS discount_rate,
        SAFE_CAST(_ingested_at AS TIMESTAMP) AS ingested_at

    FROM `northwind_raw.order_details`

),

gross_calculation AS (

    SELECT
        *,
        ROUND(unit_price * quantity, 2) AS gross_amount
    FROM standardized

),

discount_calculation AS (

    SELECT
        *,
        CASE
            WHEN discount_rate BETWEEN 0 AND 1
            THEN ROUND(gross_amount * discount_rate, 2)
        END AS discount_amount
    FROM gross_calculation

)

SELECT
    *,
    gross_amount - discount_amount AS net_amount
FROM discount_calculation;