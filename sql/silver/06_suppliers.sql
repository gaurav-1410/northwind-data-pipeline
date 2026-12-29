CREATE OR REPLACE VIEW `northwind_staging.stg_suppliers` AS

SELECT DISTINCT
    SAFE_CAST(SupplierID AS INT64) AS supplier_id,
    TRIM(CompanyName) AS company_name,
    TRIM(ContactName) AS contact_name,
    TRIM(City) AS city,
    TRIM(Country) AS country,
    TRIM(Phone) AS phone,
    SAFE_CAST(_ingested_at AS TIMESTAMP) AS ingested_at

FROM `northwind_raw.suppliers`;