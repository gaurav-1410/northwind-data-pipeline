CREATE OR REPLACE VIEW `northwind_staging.stg_shippers` AS

SELECT DISTINCT
    SAFE_CAST(ShipperID AS INT64) AS shipper_id,
    TRIM(CompanyName) AS company_name,
    TRIM(Phone) AS phone,
    SAFE_CAST(_ingested_at AS TIMESTAMP) AS ingested_at

FROM `northwind_raw.shippers`;