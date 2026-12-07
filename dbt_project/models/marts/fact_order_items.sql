{{ config(
    materialized='incremental',
    unique_key='order_item_id',
    incremental_strategy='delete+insert'
) }}
-- GRAIN: one row per valid order line item.
-- INCREMENTAL: only rows whose line item OR parent order changed since the last build are reprocessed.
-- delete+insert replaces changed rows, so running twice never duplicates.
with items as (
    select * from {{ ref('stg_order_items') }} where is_valid_line
),
orders as (
    select * from {{ ref('stg_orders') }}
)
select
    i.order_item_id,
    i.order_id,
    c.customer_sk,
    p.product_sk,
    to_char(o.order_date, 'YYYYMMDD')::int          as date_key,
    i.quantity,
    i.unit_price,
    i.discount_rate,
    i.line_amount,
    o.status                                        as order_status,
    o.status in ({{ sql_list(var('revenue_order_statuses')) }}) as is_revenue,
    greatest(i.updated_at, o.updated_at)            as source_updated_at
from items i
join orders o                     on o.order_id = i.order_id
left join {{ ref('dim_customer') }} c on c.customer_id = o.customer_id
left join {{ ref('dim_product') }}  p on p.product_id  = i.product_id
{% if is_incremental() %}
-- coalesce: if the table exists but is EMPTY, max() is NULL and nothing would ever load
where greatest(i.updated_at, o.updated_at) >= coalesce(
    (select max(source_updated_at) from {{ this }}), '1900-01-01'::timestamptz)
{% endif %}
