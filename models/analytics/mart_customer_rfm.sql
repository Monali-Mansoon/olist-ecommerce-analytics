with ref as (
    select max(purchased_at) + interval '1 day' as ref_date
    from {{ ref('fct_orders') }}
    where in_analysis_window
),
base as (
    select
        c.customer_unique_id,
        c.state,
        r.ref_date::date - c.last_order_at::date as recency_days,
        c.n_orders                               as frequency,
        c.revenue                                as monetary
    from {{ ref('dim_customers') }} c
    cross join ref r
    where c.last_order_at <= r.ref_date
),
scored as (
    select *,
        6 - ntile(5) over (order by recency_days) as r_score,
        case when frequency >= 3 then 5 when frequency = 2 then 3 else 1 end as f_score,
        ntile(5) over (order by monetary)          as m_score
    from base
)
select *,
    case
        when f_score >= 3 and r_score >= 4 then 'Champions'
        when f_score >= 3                  then 'Loyal, lapsing'
        when r_score >= 4 and m_score >= 4 then 'New high-value'
        when r_score >= 4                  then 'New low-value'
        when r_score <= 2 and m_score >= 4 then 'At risk high-value'
        else 'Hibernating'
    end as segment
from scored
