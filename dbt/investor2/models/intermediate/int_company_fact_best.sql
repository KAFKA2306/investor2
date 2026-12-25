{{ config(materialized='table') }}

-- One preferred fact per company, concept, element, period, consolidation and unit.
-- Replaces company_intelligence.v_best_fact (source priority, then revision, then insertion time).
select distinct on (
    f.company_id,
    coalesce(f.fact_concept_id, 0),
    f.element_id,
    coalesce(f.period_end, f.instant_date),
    coalesce(f.consolidated, false),
    coalesce(f.unit_id, '')
)
    f.fact_id,
    f.company_id,
    f.source_id,
    f.filing_id,
    f.raw_document_id,
    f.fact_concept_id,
    f.element_id,
    f.label,
    f.context_id,
    f.period_start,
    f.period_end,
    f.instant_date,
    f.fiscal_year,
    f.accounting_standard,
    f.consolidated,
    f.relative_fiscal_year,
    f.unit_id,
    f.unit_label,
    f.decimals_text,
    f.value_numeric,
    f.value_text,
    f.dimensions_json,
    f.quality_flag,
    f.source_priority,
    f.revision,
    f.metadata_json,
    f.inserted_at,
    fc.concept_key,
    fc.statement_type,
    fc.label_ja as canonical_label_ja,
    fc.canonical_unit,
    s.source_key,
    s.source_name,
    s.officiality,
    s.base_url
from {{ ref('stg_company_intelligence__fact') }} f
join {{ ref('stg_company_intelligence__source') }} s on s.source_id = f.source_id
left join {{ ref('stg_company_intelligence__fact_concept') }} fc on fc.fact_concept_id = f.fact_concept_id
order by
    f.company_id,
    coalesce(f.fact_concept_id, 0),
    f.element_id,
    coalesce(f.period_end, f.instant_date),
    coalesce(f.consolidated, false),
    coalesce(f.unit_id, ''),
    f.source_priority asc,
    f.revision desc,
    f.inserted_at desc
