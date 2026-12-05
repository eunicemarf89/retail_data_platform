-- GRAIN: one row per payment attempt. Kept separate from the order-line fact because
-- joining payments to line items would repeat each payment once per item (wrong totals).
select
    pay.payment_id,
    pay.order_id,
    c.customer_sk,
    pay.payment_method,
    pay.payment_status,
    pay.payment_status in ({{ sql_list(var('successful_payment_statuses')) }}) as is_successful,
    pay.amount,
    pay.paid_at,
    to_char(coalesce(pay.paid_at, o.order_date), 'YYYYMMDD')::int as date_key
from {{ ref('stg_payments') }} pay
join {{ ref('stg_orders') }} o on o.order_id = pay.order_id
left join {{ ref('dim_customer') }} c on c.customer_id = o.customer_id
