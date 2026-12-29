with orders as (
    select customer_unique_id, purchase_month
    from {{ ref('fct_orders') }}
    where order_status = 'delivered' and in_analysis_window
),
cohorts as (
    select customer_unique_id, min(purchase_month) as cohort_month
    from orders group by customer_unique_id
),
activity as (
    select distinct
        c.cohort_month,
        o.customer_unique_id,
        ((extract(year from o.purchase_month) - extract(year from c.cohort_month)) * 12
          + (extract(month from o.purchase_month) - extract(month from c.cohort_month)))::int as months_since
    from orders o
    join cohorts c using (customer_unique_id)
),
sizes as (
    select cohort_month, count(*) as cohort_size from cohorts group by cohort_month
)
select
    a.cohort_month,
    a.months_since,
    s.cohort_size,
    count(*)                              as active_customers,
    count(*)::numeric / s.cohort_size     as retention
from activity a
join sizes s using (cohort_month)
group by a.cohort_month, a.months_since, s.cohort_size
order by a.cohort_month, a.months_since
