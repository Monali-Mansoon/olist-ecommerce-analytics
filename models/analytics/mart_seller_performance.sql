select
    i.seller_id,
    max(i.seller_state)                             as seller_state,
    count(distinct i.order_id)                      as orders,
    sum(i.price)                                    as revenue,
    avg(o.review_score)                             as avg_review,
    avg(case when o.is_late then 1.0 else 0.0 end)  as late_rate
from {{ ref('fct_order_items') }} i
join {{ ref('fct_orders') }} o using (order_id)
where o.order_status = 'delivered' and o.in_analysis_window
group by i.seller_id
