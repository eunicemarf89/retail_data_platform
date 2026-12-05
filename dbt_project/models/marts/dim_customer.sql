with customers as (
    select * from {{ ref('stg_customers') }}
),
one_address as (
    -- exactly one address per customer: the default one, else the most recently updated
    select *
    from (
        select a.*,
               row_number() over (partition by customer_id
                                  order by is_default desc, updated_at desc) as rn
        from {{ ref('stg_addresses') }} a
    ) x
    where rn = 1
),
regions as (
    select lower(state) as state_key, region from {{ ref('state_region_map') }}
)
select
    {{ dbt_utils.generate_surrogate_key(['c.customer_id']) }} as customer_sk,
    c.customer_id,
    c.first_name,
    c.last_name,
    trim(coalesce(c.first_name, '') || ' ' || coalesce(c.last_name, '')) as full_name,
    c.email,
    c.phone,
    c.signup_date,
    c.is_active,
    c.is_duplicate_email,
    a.city,
    a.state,
    a.country,
    coalesce(r.region, 'Unmapped') as region,
    c.updated_at
from customers c
left join one_address a on a.customer_id = c.customer_id
left join regions r     on r.state_key = lower(a.state)
