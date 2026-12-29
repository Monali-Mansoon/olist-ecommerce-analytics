-- some orders have several reviews: keep the most recently answered one
select order_id, review_id, review_score, review_created_at
from (
    select
        order_id,
        review_id,
        review_score::int                  as review_score,
        review_creation_date::timestamp    as review_created_at,
        row_number() over (
            partition by order_id
            order by review_answer_timestamp::timestamp desc, review_id
        ) as rn
    from {{ source('raw', 'reviews') }}
) t
where rn = 1
