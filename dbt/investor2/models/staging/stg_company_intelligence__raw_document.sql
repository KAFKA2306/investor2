select
    cast(raw_document_id as bigint) as raw_document_id,
    cast(source_id as bigint) as source_id,
    cast(company_id as bigint) as company_id,
    cast(ingestion_run_id as bigint) as ingestion_run_id,
    cast(external_id as varchar) as external_id,
    cast(resource_type as varchar) as resource_type,
    cast(canonical_url as varchar) as canonical_url,
    try_cast(effective_at as timestamptz) as effective_at,
    try_cast(retrieved_at as timestamptz) as retrieved_at,
    cast(content_sha256 as varchar) as content_sha256,
    cast(content_type as varchar) as content_type,
    cast(payload as varchar) as payload_json,
    cast(storage_path as varchar) as storage_path,
    cast(export_allowed as boolean) as export_allowed,
    cast(metadata as varchar) as metadata_json
from {{ ref('company_intelligence_raw_document') }}
