CREATE OR REPLACE VIEW `northwind_staging.stg_territories` AS

SELECT DISTINCT
    TRIM(CAST(TerritoryID AS STRING)) AS territory_id,
    TRIM(TerritoryDescription) AS territory_description,
    SAFE_CAST(RegionID AS INT64) AS region_id,
    SAFE_CAST(_ingested_at AS TIMESTAMP) AS ingested_at

FROM `northwind_raw.territories`;