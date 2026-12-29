with o as (
    select f.*, f.purchased_at > c.first_order_at as is_returning
    from {{ ref('fct_orders') }} f
    join {{ ref('dim_customers') }} c using (customer_unique_id)
    where f.order_status = 'delivered' and f.in_analysis_window
)
select
    purchase_month,
    count(*)                                          as orders,
    count(distinct customer_unique_id)                as customers,
    sum(payment_value)                                as gmv,
    sum(payment_value) / count(*)                     as avg_order_value,
    avg(case when is_returning then 1.0 else 0.0 end) as returning_order_share,
    avg(case when is_late then 1.0 else 0.0 end)      as late_rate,
    avg(review_score)                                 as avg_review
from o
group by purchase_month
order by purchase_month
