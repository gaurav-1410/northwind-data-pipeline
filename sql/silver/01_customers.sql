CREATE OR REPLACE VIEW `northwind_staging.stg_customers` AS

SELECT DISTINCT
    UPPER(TRIM(CAST(CustomerID AS STRING))) AS customer_id,
    NULLIF(TRIM(CompanyName), '') AS company_name,
    NULLIF(TRIM(ContactName), '') AS contact_name,
    NULLIF(TRIM(ContactTitle), '') AS contact_title,
    NULLIF(TRIM(Address), '') AS address,
    NULLIF(TRIM(City), '') AS city,
    NULLIF(TRIM(Region), '') AS region,
    NULLIF(TRIM(CAST(PostalCode AS STRING)), '') AS postal_code,
    NULLIF(TRIM(Country), '') AS country,
    NULLIF(TRIM(Phone), '') AS phone,
    SAFE_CAST(_ingested_at AS TIMESTAMP) AS ingested_at

FROM `northwind_raw.customers`;