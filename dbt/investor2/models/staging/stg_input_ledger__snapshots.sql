with raw as (
    select
        cast(snapshot_id as varchar) as snapshot_id,
        cast(dataset_id as varchar) as dataset_id,
        cast(reuse_key as varchar) as reuse_key,
        cast(source as varchar) as source_name,
        cast(source_kind as varchar) as source_kind,
        lower(trim(cast(status as varchar))) as status_code,
        cast(schema_version as varchar) as schema_version,
        cast(media_type as varchar) as media_type,
        cast(artifact_path as varchar) as artifact_path,
        cast(artifact_sha256 as varchar) as artifact_sha256,
        try_cast(record_count as bigint) as record_count,
        try_cast(observed_at as timestamptz)::date as observed_at_date,
        try_cast(provenance.retrieved_at as timestamptz)::date as retrieved_at_date,
        cast(provenance.query_or_scope as varchar) as query_or_scope,
        coalesce(len(provenance.source_urls), 0) as source_url_count
    from {{ source('canonical', 'snapshot_catalog') }}
)
select
    snapshot_id,
    dataset_id,
    reuse_key,
    source_name,
    source_kind,
    status_code,
    schema_version,
    media_type,
    artifact_path,
    artifact_sha256,
    record_count,
    observed_at_date,
    retrieved_at_date,
    query_or_scope,
    source_url_count
from raw
where snapshot_id is not null
qualify row_number() over (
    partition by snapshot_id
    order by retrieved_at_date desc nulls last, observed_at_date desc nulls last, artifact_path
) = 1
