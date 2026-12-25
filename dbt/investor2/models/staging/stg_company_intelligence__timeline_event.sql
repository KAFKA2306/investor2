select
    cast(timeline_event_id as bigint) as timeline_event_id,
    cast(company_id as bigint) as company_id,
    cast(source_id as bigint) as source_id,
    cast(raw_document_id as bigint) as raw_document_id,
    cast(event_date as date) as event_date,
    cast(event_year as integer) as event_year,
    cast(event_type as varchar) as event_type,
    cast(title as varchar) as title,
    cast(description as varchar) as description,
    cast(significance as smallint) as significance,
    cast(source_url as varchar) as source_url,
    cast(export_allowed as boolean) as export_allowed,
    cast(metadata as varchar) as metadata_json
from {{ ref('company_intelligence_timeline_event') }}
