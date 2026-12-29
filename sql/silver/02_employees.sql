CREATE OR REPLACE VIEW `northwind_staging.stg_employees` AS

SELECT DISTINCT
    SAFE_CAST(EmployeeID AS INT64) AS employee_id,
    TRIM(FirstName) AS first_name,
    TRIM(LastName) AS last_name,

    CONCAT(
        TRIM(FirstName), ' ', TRIM(LastName)
    ) AS full_name,

    TRIM(Title) AS job_title,
    DATE(SAFE_CAST(BirthDate AS TIMESTAMP)) AS birth_date,
    DATE(SAFE_CAST(HireDate AS TIMESTAMP)) AS hire_date,
    TRIM(City) AS city,
    TRIM(Country) AS country,
    SAFE_CAST(ReportsTo AS INT64) AS manager_id,
    SAFE_CAST(_ingested_at AS TIMESTAMP) AS ingested_at

FROM `northwind_raw.employees`;