select
    cast(segment_fact_id as bigint) as segment_fact_id,
    cast(company_id as bigint) as company_id,
    cast(source_id as bigint) as source_id,
    cast(filing_id as bigint) as filing_id,
    cast(raw_document_id as bigint) as raw_document_id,
    cast(fiscal_year as integer) as fiscal_year,
    cast(segment_name as varchar) as segment_name,
    cast(metric_key as varchar) as metric_key,
    cast(value_numeric as decimal(38, 8)) as value_numeric,
    cast(unit as varchar) as unit,
    cast(dimensions as varchar) as dimensions_json,
    cast(quality_flag as varchar) as quality_flag
from {{ ref('company_intelligence_segment_fact') }}
