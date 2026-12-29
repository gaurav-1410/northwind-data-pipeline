WITH current_versions AS (

    SELECT
        customer_id,
        COUNTIF(is_current) AS current_count

    FROM `northwind_history.dim_customers_scd2`

    GROUP BY customer_id

),

consecutive_versions AS (

    SELECT
        customer_id,
        state_hash,

        LAG(state_hash) OVER (
            PARTITION BY customer_id
            ORDER BY observed_at
        ) AS previous_hash

    FROM `northwind_history.customer_changes`

)

SELECT
    'scd_unique_version_key' AS check_name,
    'ERROR' AS severity,

    COUNT(*) - COUNT(
        DISTINCT customer_version_key
    ) AS failed_count

FROM `northwind_history.dim_customers_scd2`

UNION ALL

SELECT
    'scd_one_current_version',
    'ERROR',
    COUNTIF(current_count != 1)

FROM current_versions

UNION ALL

SELECT
    'scd_valid_time_intervals',
    'ERROR',
    COUNTIF(
        valid_from IS NULL
        OR (
            valid_to IS NOT NULL
            AND valid_to <= valid_from
        )
    )

FROM `northwind_history.dim_customers_scd2`

UNION ALL

SELECT
    'scd_no_consecutive_duplicate_versions',
    'ERROR',
    COUNTIF(state_hash = previous_hash)

FROM consecutive_versions

UNION ALL

SELECT
    'scd_history_not_empty',
    'ERROR',
    IF(COUNT(*) = 0, 1, 0)

FROM `northwind_history.customer_changes`;