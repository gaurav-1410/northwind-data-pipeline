WITH source_snapshot AS (

    SELECT
        customer_id,
        company_name,
        contact_name,
        contact_title,
        CASE
            WHEN @scenario = 'changed'
                AND customer_id = 'ALFKI'
            THEN IF(city = 'Munich', 'Hamburg', 'Munich')
            ELSE city
        END AS city,
        region,
        country,
        postal_code
    FROM `northwind_staging.stg_customers`

    UNION ALL

    SELECT
        'DEMO1' AS customer_id,
        'Demo Retail GmbH' AS company_name,
        'Max Miller' AS contact_name,
        'Owner' AS contact_title,
        'Berlin' AS city,
        CAST(NULL AS STRING) AS region,
        'Germany' AS country,
        '10115' AS postal_code
    FROM UNNEST([1]) AS dummy
    WHERE @scenario = 'changed'

),

hashed_snapshot AS (

    SELECT
        *,
        TO_HEX(
            SHA256(
                TO_JSON_STRING(
                    STRUCT(
                        company_name,
                        contact_name,
                        contact_title,
                        city,
                        region,
                        country,
                        postal_code
                    )
                )
            )
        ) AS state_hash
    FROM source_snapshot

),

latest_history AS (

    SELECT
        customer_id,
        state_hash
    FROM `northwind_history.customer_changes`
    QUALIFY ROW_NUMBER() OVER (
        PARTITION BY customer_id
        ORDER BY observed_at DESC
    ) = 1

)

SELECT
    s.customer_id,
    s.company_name,
    s.contact_name,
    s.contact_title,
    s.city,
    s.region,
    s.country,
    s.postal_code,
    s.state_hash,
    CURRENT_TIMESTAMP() AS observed_at,
    CASE
        WHEN h.customer_id IS NULL THEN 'NEW'
        ELSE 'CHANGED'
    END AS change_type
FROM hashed_snapshot AS s
LEFT JOIN latest_history AS h
    ON s.customer_id = h.customer_id
WHERE
    h.customer_id IS NULL
    OR s.state_hash != h.state_hash;