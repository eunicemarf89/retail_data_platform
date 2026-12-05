with src as (
    select * from {{ source('staging', 'customers') }}
),
cleaned as (
    select
        customer_id,
        nullif(initcap(trim(first_name)), '') as first_name,
        nullif(initcap(trim(last_name)), '')  as last_name,
        -- keep an email only if it looks like one; always lower-case it
        case when lower(trim(email)) ~ '^[^@[:space:]]+@[^@[:space:]]+[.][^@[:space:]]+$'
             then lower(trim(email)) end      as email,
        nullif(trim(phone), '')               as phone,
        signup_date,
        coalesce(is_active, false)            as is_active,
        created_at,
        updated_at
    from src
)
select
    *,
    -- flag (do not delete) customers sharing an email, so the report can count them
    (email is not null and count(*) over (partition by email) > 1) as is_duplicate_email
from cleaned
