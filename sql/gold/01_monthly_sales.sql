CREATE OR REPLACE TABLE `northwind_analytics.monthly_sales` AS

SELECT
    DATE_TRUNC(o.order_date, MONTH) AS order_month,
    o.ship_country AS country,

    COUNT(DISTINCT d.order_id) AS total_orders,
    COUNT(*) AS total_order_lines,
    SUM(d.quantity) AS total_quantity,

    SUM(d.gross_amount) AS gross_sales,
    SUM(d.discount_amount) AS total_discount,
    SUM(d.net_amount) AS net_sales,

    COUNTIF(d.net_amount IS NULL) AS invalid_sales_lines,
    COUNTIF(o.order_id IS NULL) AS unmatched_order_lines

FROM `northwind_staging.stg_order_details` AS d

LEFT JOIN `northwind_staging.stg_orders` AS o
    ON d.order_id = o.order_id

GROUP BY
    order_month,
    country;