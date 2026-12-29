-- Fail if more than 2% of delivered orders have payment != items + freight (off by more than 1 BRL)
with d as (
    select abs(payment_value - (items_value + freight_value)) > 1 as off
    from {{ ref('fct_orders') }}
    where order_status = 'delivered'
      and payment_value is not null and items_value is not null
)
select share_off
from (select avg(case when off then 1.0 else 0.0 end) as share_off from d) t
where share_off > 0.02
