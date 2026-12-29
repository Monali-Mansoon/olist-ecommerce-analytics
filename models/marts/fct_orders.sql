-- grain: one row per order
with items as (
    select order_id,
           count(*)                  as n_items,
           sum(price)                as items_value,
           sum(freight_value)        as freight_value,
           count(distinct seller_id) as n_sellers
    from {{ ref('stg_order_items') }}
    group by order_id
),
payments as (
    select order_id,
           sum(payment_value)        as payment_value,
           max(payment_installments) as installments,
           (array_agg(payment_type order by payment_value desc))[1] as main_payment_type
    from {{ ref('stg_payments') }}
    group by order_id
)
select
    o.order_id,
    c.customer_unique_id,
    c.state                                        as customer_state,
    o.order_status,
    o.purchased_at,
    date_trunc('month', o.purchased_at)            as purchase_month,
    coalesce(i.n_items, 0)                         as n_items,
    i.n_sellers,
    i.items_value,
    i.freight_value,
    p.payment_value,
    p.installments,
    p.main_payment_type,
    o.delivered_at::date - o.purchased_at::date            as delivery_days,
    o.delivered_at::date - o.estimated_delivery_at::date   as delay_days,
    o.delivered_at > o.estimated_delivery_at + interval '1 day' as is_late,
    r.review_score,
    r.review_score <= 2                            as is_bad_review,
    o.purchased_at >= '{{ var("analysis_start") }}'::timestamp
      and o.purchased_at < '{{ var("analysis_end") }}'::timestamp + interval '1 day'
                                                   as in_analysis_window
from {{ ref('stg_orders') }} o
join {{ ref('stg_customers') }} c using (customer_id)
left join items    i using (order_id)
left join payments p using (order_id)
left join {{ ref('stg_reviews') }} r using (order_id)
