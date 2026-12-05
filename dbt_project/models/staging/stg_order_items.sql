with src as (
    select * from {{ source('staging', 'order_items') }}
),
normalised as (
    select
        order_item_id, order_id, product_id, quantity, unit_price, discount_pct,
        -- discount_rate is always a fraction 0..1. Source values above 1 are treated as percents.
        -- CHECK this against sql/explore_source.sql (E5) before trusting it.
        case
            when discount_pct is null then 0
            when discount_pct > 1 then discount_pct / 100.0
            else discount_pct
        end as discount_rate,
        created_at, updated_at
    from src
)
select
    *,
    round((quantity * unit_price * (1 - discount_rate))::numeric, 2) as line_amount,
    coalesce(quantity > 0 and unit_price >= 0 and discount_rate between 0 and 1, false) as is_valid_line
from normalised
