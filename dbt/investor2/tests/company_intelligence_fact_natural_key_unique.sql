-- Mirrors UNIQUE NULLS NOT DISTINCT on company_intelligence.fact: GROUP BY treats NULLs as equal.
select
    company_id, source_id, filing_id, element_id, context_id,
    period_start, period_end, instant_date, unit_id, revision,
    count(*) as row_count
from {{ ref('stg_company_intelligence__fact') }}
group by company_id, source_id, filing_id, element_id, context_id,
    period_start, period_end, instant_date, unit_id, revision
having count(*) > 1
