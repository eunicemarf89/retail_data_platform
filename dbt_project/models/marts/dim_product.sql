select
    {{ dbt_utils.generate_surrogate_key(['p.product_id']) }} as product_sk,
    p.product_id,
    p.sku,
    p.product_name,
    p.category_id,
    coalesce(c.category_name, 'Uncategorised') as category_name,
    p.unit_price,
    p.cost_price,
    p.is_active,
    p.updated_at
from {{ ref('stg_products') }} p
left join {{ ref('stg_categories') }} c on c.category_id = p.category_id
