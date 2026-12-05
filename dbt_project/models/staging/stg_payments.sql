select
    payment_id,
    order_id,
    replace(lower(trim(payment_method)), ' ', '_') as payment_method,
    lower(trim(payment_status))                    as payment_status,
    amount,
    nullif(trim(transaction_ref), '')              as transaction_ref,
    paid_at,
    created_at,
    updated_at
from {{ source('staging', 'payments') }}
