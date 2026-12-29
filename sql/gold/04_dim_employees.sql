CREATE OR REPLACE TABLE `northwind_analytics.dim_employees` AS

SELECT DISTINCT
    FARM_FINGERPRINT(
        CONCAT('employee:', CAST(employee_id AS STRING))
    ) AS employee_key,

    employee_id,
    full_name,
    job_title,
    hire_date,
    manager_id,
    city,
    country

FROM `northwind_staging.stg_employees`

WHERE employee_id IS NOT NULL;