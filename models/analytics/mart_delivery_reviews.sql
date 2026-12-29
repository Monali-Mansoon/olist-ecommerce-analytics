select
    case
        when delay_days <= -10 then '1. 10+ days early'
        when delay_days <= -1  then '2. 1-9 days early'
        when delay_days <= 1   then '3. on time (+/-1 day)'
        when delay_days <= 7   then '4. 2-7 days late'
        else                        '5. 8+ days late'
    end                                                 as delivery_bucket,
    count(*)                                            as orders,
    avg(review_score)                                   as avg_review,
    avg(case when is_bad_review then 1.0 else 0.0 end)  as bad_review_rate
from {{ ref('fct_orders') }}
where order_status = 'delivered' and in_analysis_window
  and delay_days is not null and review_score is not null
group by 1
order by 1
