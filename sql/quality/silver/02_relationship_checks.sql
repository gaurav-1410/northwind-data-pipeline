SELECT
    'order_details_valid_order' AS check_name,
    'ERROR' AS severity,
    COUNT(*) AS failed_count

FROM `northwind_staging.stg_order_details` AS d

WHERE NOT EXISTS (
    SELECT 1
    FROM `northwind_staging.stg_orders` AS o
    WHERE o.order_id = d.order_id
)

UNION ALL

SELECT
    'order_details_valid_product',
    'ERROR',
    COUNT(*)

FROM `northwind_staging.stg_order_details` AS d

WHERE NOT EXISTS (
    SELECT 1
    FROM `northwind_staging.stg_products` AS p
    WHERE p.product_id = d.product_id
)

UNION ALL

SELECT
    'orders_valid_customer',
    'ERROR',
    COUNT(*)

FROM `northwind_staging.stg_orders` AS o

WHERE NOT EXISTS (
    SELECT 1
    FROM `northwind_staging.stg_customers` AS c
    WHERE c.customer_id = o.customer_id
)

UNION ALL

SELECT
    'orders_valid_employee',
    'ERROR',
    COUNT(*)

FROM `northwind_staging.stg_orders` AS o

WHERE o.employee_id IS NOT NULL

AND NOT EXISTS (
    SELECT 1
    FROM `northwind_staging.stg_employees` AS e
    WHERE e.employee_id = o.employee_id
)

UNION ALL

SELECT
    'orders_valid_shipper',
    'ERROR',
    COUNT(*)

FROM `northwind_staging.stg_orders` AS o

WHERE o.shipper_id IS NOT NULL

AND NOT EXISTS (
    SELECT 1
    FROM `northwind_staging.stg_shippers` AS s
    WHERE s.shipper_id = o.shipper_id
)

UNION ALL

SELECT
    'products_valid_category',
    'ERROR',
    COUNT(*)

FROM `northwind_staging.stg_products` AS p

WHERE p.category_id IS NOT NULL

AND NOT EXISTS (
    SELECT 1
    FROM `northwind_staging.stg_categories` AS c
    WHERE c.category_id = p.category_id
)

UNION ALL

SELECT
    'products_valid_supplier',
    'ERROR',
    COUNT(*)

FROM `northwind_staging.stg_products` AS p

WHERE p.supplier_id IS NOT NULL

AND NOT EXISTS (
    SELECT 1
    FROM `northwind_staging.stg_suppliers` AS s
    WHERE s.supplier_id = p.supplier_id
)

UNION ALL

SELECT
    'territories_valid_region',
    'ERROR',
    COUNT(*)

FROM `northwind_staging.stg_territories` AS t

WHERE NOT EXISTS (
    SELECT 1
    FROM `northwind_staging.stg_regions` AS r
    WHERE r.region_id = t.region_id
)

UNION ALL

SELECT
    'employees_valid_manager',
    'ERROR',
    COUNT(*)

FROM `northwind_staging.stg_employees` AS e

WHERE e.manager_id IS NOT NULL

AND NOT EXISTS (
    SELECT 1
    FROM `northwind_staging.stg_employees` AS m
    WHERE m.employee_id = e.manager_id
);