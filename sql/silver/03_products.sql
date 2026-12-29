CREATE OR REPLACE VIEW `northwind_staging.stg_products` AS

SELECT DISTINCT
    SAFE_CAST(ProductID AS INT64) AS product_id,
    TRIM(ProductName) AS product_name,
    SAFE_CAST(SupplierID AS INT64) AS supplier_id,
    SAFE_CAST(CategoryID AS INT64) AS category_id,
    TRIM(QuantityPerUnit) AS quantity_per_unit,
    SAFE_CAST(UnitPrice AS NUMERIC) AS unit_price,
    SAFE_CAST(UnitsInStock AS INT64) AS units_in_stock,
    SAFE_CAST(UnitsOnOrder AS INT64) AS units_on_order,
    SAFE_CAST(ReorderLevel AS INT64) AS reorder_level,
    SAFE_CAST(Discontinued AS BOOL) AS is_discontinued,
    SAFE_CAST(_ingested_at AS TIMESTAMP) AS ingested_at

FROM `northwind_raw.products`;