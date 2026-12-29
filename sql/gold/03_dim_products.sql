CREATE OR REPLACE TABLE `northwind_analytics.dim_products` AS

SELECT DISTINCT
    FARM_FINGERPRINT(
        CONCAT('product:', CAST(p.product_id AS STRING))
    ) AS product_key,

    p.product_id,
    p.product_name,
    p.category_id,
    c.category_name,
    p.supplier_id,
    s.company_name AS supplier_name,
    s.country AS supplier_country,
    p.unit_price AS current_unit_price,
    p.units_in_stock,
    p.reorder_level,
    p.is_discontinued

FROM `northwind_staging.stg_products` AS p

LEFT JOIN `northwind_staging.stg_categories` AS c
    ON p.category_id = c.category_id

LEFT JOIN `northwind_staging.stg_suppliers` AS s
    ON p.supplier_id = s.supplier_id

WHERE p.product_id IS NOT NULL;