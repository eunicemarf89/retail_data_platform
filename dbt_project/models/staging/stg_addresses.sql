select
    address_id,
    customer_id,
    lower(trim(address_type))             as address_type,
    nullif(trim(address_line), '')        as address_line,
    nullif(initcap(trim(city)), '')       as city,
    nullif(initcap(trim(state)), '')      as state,
    nullif(initcap(trim(country)), '')    as country,
    nullif(trim(postal_code), '')         as postal_code,
    coalesce(is_default, false)           as is_default,
    created_at,
    updated_at
from {{ source('staging', 'addresses') }}
