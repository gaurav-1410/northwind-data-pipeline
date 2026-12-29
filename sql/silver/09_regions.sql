CREATE OR REPLACE VIEW `northwind_staging.stg_regions` AS

SELECT DISTINCT
    SAFE_CAST(RegionID AS INT64) AS region_id,
    TRIM(RegionDescription) AS region_description,
    SAFE_CAST(_ingested_at AS TIMESTAMP) AS ingested_at

FROM `northwind_raw.regions`;