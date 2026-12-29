-- grain: one row per item in an order
select
    i.order_id, i.order_item_id, i.product_id, i.seller_id,
    p.category,
    s.state as seller_state,
    i.price, i.freight_value
from {{ ref('stg_order_items') }} i
left join {{ ref('stg_products') }} p using (product_id)
left join {{ ref('stg_sellers') }}  s using (seller_id)
