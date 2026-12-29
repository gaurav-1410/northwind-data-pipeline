CREATE OR REPLACE VIEW `northwind_staging.stg_orders` AS

SELECT DISTINCT
    SAFE_CAST(OrderID AS INT64) AS order_id,
    UPPER(TRIM(CAST(CustomerID AS STRING))) AS customer_id,
    SAFE_CAST(EmployeeID AS INT64) AS employee_id,

    DATE(SAFE_CAST(OrderDate AS TIMESTAMP)) AS order_date,
    DATE(SAFE_CAST(RequiredDate AS TIMESTAMP)) AS required_date,
    DATE(SAFE_CAST(ShippedDate AS TIMESTAMP)) AS shipped_date,

    SAFE_CAST(ShipVia AS INT64) AS shipper_id,
    SAFE_CAST(Freight AS NUMERIC) AS freight,
    TRIM(ShipCity) AS ship_city,
    TRIM(ShipCountry) AS ship_country,
    SAFE_CAST(_ingested_at AS TIMESTAMP) AS ingested_at

FROM `northwind_raw.orders`;