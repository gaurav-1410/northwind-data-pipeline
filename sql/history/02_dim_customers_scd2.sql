CREATE OR REPLACE VIEW
    `northwind_history.dim_customers_scd2` AS

WITH versions AS (

    SELECT
        *,

        observed_at AS valid_from,

        LEAD(observed_at) OVER (
            PARTITION BY customer_id
            ORDER BY observed_at
        ) AS valid_to

    FROM `northwind_history.customer_changes`

)

SELECT
    TO_HEX(
        SHA256(
            TO_JSON_STRING(
                STRUCT(
                    customer_id,
                    valid_from
                )
            )
        )
    ) AS customer_version_key,

    customer_id,
    company_name,
    contact_name,
    contact_title,
    city,
    region,
    country,
    postal_code,
    state_hash,
    change_type,
    valid_from,
    valid_to,

    valid_to IS NULL AS is_current

FROM versions;