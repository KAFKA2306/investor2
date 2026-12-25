-- facts_json is keyed by concept_key per company. Two latest-period facts with the same key would collide.
select h.sec_code, h.concept_key, count(*) as row_count
from {{ ref('company_latest_financials') }} lf
join {{ ref('int_company_fact_history') }} h
  on h.sec_code = lf.sec_code
 and coalesce(h.period_end, h.instant_date) = lf.period_end
 and h.consolidated is distinct from false
 and coalesce(json_extract_string(h.dimensions_json, '$.scenario'), 'actual') = 'actual'
group by h.sec_code, h.concept_key
having count(*) > 1
