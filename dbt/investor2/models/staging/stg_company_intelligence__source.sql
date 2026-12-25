select
    cast(source_id as bigint) as source_id,
    cast(source_key as varchar) as source_key,
    cast(source_name as varchar) as source_name,
    cast(authority as varchar) as authority,
    cast(base_url as varchar) as base_url,
    cast(officiality as varchar) as officiality,
    cast(redistribution_allowed as boolean) as redistribution_allowed,
    cast(license_note as varchar) as license_note,
    cast(metadata as varchar) as metadata_json
from {{ ref('company_intelligence_source') }}
