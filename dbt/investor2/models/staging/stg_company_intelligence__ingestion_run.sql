select
    cast(ingestion_run_id as bigint) as ingestion_run_id,
    cast(run_key as varchar) as run_key,
    cast(source_id as bigint) as source_id,
    try_cast(started_at as timestamptz) as started_at,
    try_cast(completed_at as timestamptz) as completed_at,
    cast(status as varchar) as status,
    cast(scope as varchar) as scope_json,
    cast(fetched_count as integer) as fetched_count,
    cast(inserted_count as integer) as inserted_count,
    cast(updated_count as integer) as updated_count,
    cast(error_count as integer) as error_count,
    cast(code_version as varchar) as code_version
from {{ ref('company_intelligence_ingestion_run') }}
