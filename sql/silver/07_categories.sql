CREATE OR REPLACE VIEW `northwind_staging.stg_categories` AS

SELECT DISTINCT
    SAFE_CAST(CategoryID AS INT64) AS category_id,
    TRIM(CategoryName) AS category_name,
    TRIM(Description) AS description,
    SAFE_CAST(_ingested_at AS TIMESTAMP) AS ingested_at

FROM `northwind_raw.categories`;