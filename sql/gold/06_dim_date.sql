CREATE OR REPLACE TABLE `northwind_analytics.dim_date` AS

WITH date_range AS (

    SELECT
        MIN(d) AS start_date,
        MAX(d) AS end_date

    FROM `northwind_staging.stg_orders`

    CROSS JOIN UNNEST([
        order_date,
        required_date,
        shipped_date
    ]) AS d

)

SELECT
    CAST(
        FORMAT_DATE('%Y%m%d', calendar_date) AS INT64
    ) AS date_key,

    calendar_date,
    EXTRACT(YEAR FROM calendar_date) AS year,
    EXTRACT(QUARTER FROM calendar_date) AS quarter,
    EXTRACT(MONTH FROM calendar_date) AS month,
    FORMAT_DATE('%B', calendar_date) AS month_name,
    EXTRACT(ISOWEEK FROM calendar_date) AS iso_week,
    EXTRACT(ISOYEAR FROM calendar_date) AS iso_year,
    EXTRACT(DAY FROM calendar_date) AS day,
    FORMAT_DATE('%A', calendar_date) AS day_name,

    CASE
        WHEN EXTRACT(DAYOFWEEK FROM calendar_date) IN (1, 7)
        THEN TRUE
        ELSE FALSE
    END AS is_weekend

FROM date_range

CROSS JOIN UNNEST(
    GENERATE_DATE_ARRAY(start_date, end_date)
) AS calendar_date;