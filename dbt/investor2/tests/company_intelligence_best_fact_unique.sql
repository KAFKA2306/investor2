-- int_company_fact_best must keep exactly one fact per preferred-fact key.
select
    company_id, coalesce(fact_concept_id, 0), element_id,
    coalesce(period_end, instant_date), coalesce(consolidated, false), coalesce(unit_id, ''),
    count(*) as row_count
from {{ ref('int_company_fact_best') }}
group by 1, 2, 3, 4, 5, 6
having count(*) > 1
