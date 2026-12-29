CREATE OR REPLACE TABLE `northwind_analytics.dim_customers` AS

SELECT DISTINCT
    FARM_FINGERPRINT(
        CONCAT('customer:', customer_id)
    ) AS customer_key,

    customer_id,
    company_name,
    contact_name,
    contact_title,
    city,
    region,
    country,
    postal_code

FROM `northwind_staging.stg_customers`

WHERE customer_id IS NOT NULL
    AND customer_id != '';