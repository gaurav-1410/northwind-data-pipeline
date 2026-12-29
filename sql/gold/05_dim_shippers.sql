CREATE OR REPLACE TABLE `northwind_analytics.dim_shippers` AS

SELECT DISTINCT
    FARM_FINGERPRINT(
        CONCAT('shipper:', CAST(shipper_id AS STRING))
    ) AS shipper_key,

    shipper_id,
    company_name AS shipper_name,
    phone

FROM `northwind_staging.stg_shippers`

WHERE shipper_id IS NOT NULL;