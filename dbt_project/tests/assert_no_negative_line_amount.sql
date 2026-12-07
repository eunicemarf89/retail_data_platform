-- A singular test: it FAILS if this query returns any rows.
select order_item_id, line_amount
from {{ ref('fact_order_items') }}
where line_amount < 0
