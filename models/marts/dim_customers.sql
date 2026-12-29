-- grain: one row per real customer
select
    customer_unique_id,
    max(customer_state)  as state,
    min(purchased_at)    as first_order_at,
    max(purchased_at)    as last_order_at,
    count(*)             as n_orders,
    sum(payment_value)   as revenue,
    avg(review_score)    as avg_review
from {{ ref('fct_orders') }}
where order_status = 'delivered'
group by customer_unique_id
