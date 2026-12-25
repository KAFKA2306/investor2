{{ config(materialized='table') }}

-- Reconciliation issues with both compared values. Replaces company_intelligence.v_source_conflict.
select
    r.reconciliation_issue_id,
    c.sec_code,
    c.legal_name_ja,
    fc.concept_key,
    r.period_end,
    r.issue_type,
    r.absolute_difference,
    r.relative_difference,
    r.status,
    official.value_numeric as official_value,
    comparison.value_numeric as comparison_value,
    official.element_id as official_element_id,
    comparison.element_id as comparison_element_id
from {{ ref('stg_company_intelligence__reconciliation_issue') }} r
join {{ ref('stg_company_intelligence__company') }} c on c.company_id = r.company_id
left join {{ ref('stg_company_intelligence__fact_concept') }} fc on fc.fact_concept_id = r.fact_concept_id
left join {{ ref('stg_company_intelligence__fact') }} official on official.fact_id = r.official_fact_id
left join {{ ref('stg_company_intelligence__fact') }} comparison on comparison.fact_id = r.comparison_fact_id
