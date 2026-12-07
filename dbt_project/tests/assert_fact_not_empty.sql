-- Fails if the fact tables are empty. Without this, "all tests passed" can mean "nothing was tested".
select 'fact_order_items is empty' as problem
where (select count(*) from {{ ref('fact_order_items') }}) = 0
union all
select 'fact_payments is empty'
where (select count(*) from {{ ref('fact_payments') }}) = 0
