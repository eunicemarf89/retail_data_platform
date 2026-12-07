-- Fails if the fact table lost (or gained) rows compared with valid staged line items
-- whose order exists. This is the reconciliation check you show in the demo.
with expected as (
    select count(*) as n
    from {{ ref('stg_order_items') }} i
    join {{ ref('stg_orders') }} o on o.order_id = i.order_id
    where i.is_valid_line
),
actual as (
    select count(*) as n from {{ ref('fact_order_items') }}
)
select expected.n as expected_rows, actual.n as actual_rows
from expected, actual
where expected.n <> actual.n
