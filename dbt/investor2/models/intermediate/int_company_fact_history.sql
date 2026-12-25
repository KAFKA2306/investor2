{{ config(materialized='table') }}

-- Preferred facts with company identity and unit. Replaces company_intelligence.v_financial_history.
select
    c.sec_code,
    c.edinet_code,
    c.legal_name_ja,
    f.concept_key,
    f.statement_type,
    f.canonical_label_ja as label_ja,
    f.fiscal_year,
    f.period_start,
    f.period_end,
    f.instant_date,
    f.consolidated,
    f.accounting_standard,
    f.value_numeric,
    f.value_text,
    coalesce(f.unit_label, f.canonical_unit) as unit,
    f.quality_flag,
    f.source_key,
    f.element_id,
    f.context_id,
    f.fact_id,
    f.company_id,
    f.dimensions_json,
    f.metadata_json as fact_metadata_json
from {{ ref('int_company_fact_best') }} f
join {{ ref('stg_company_intelligence__company') }} c on c.company_id = f.company_id
