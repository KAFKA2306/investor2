{{ config(materialized='table') }}

select *
from {{ ref('stg_advent_calendar_articles') }}
qualify row_number() over (
    partition by record_key
    order by updated_at desc nulls last, retrieved_at desc nulls last
) = 1
