select
    order_id,
    customer_id,
    shipping_address_id,
    order_date,
    -- one spelling per status: lower-case, and canceled -> cancelled
    case lower(trim(status))
        when 'canceled' then 'cancelled'
        else lower(trim(status))
    end                                   as status,
    total_amount,
    created_at,
    updated_at
from {{ source('staging', 'orders') }}
