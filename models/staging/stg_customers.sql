-- customer_id is created per order; customer_unique_id is the real person
select
    customer_id,
    customer_unique_id,
    lpad(customer_zip_code_prefix, 5, '0') as zip_prefix,
    customer_city  as city,
    customer_state as state
from {{ source('raw', 'customers') }}
