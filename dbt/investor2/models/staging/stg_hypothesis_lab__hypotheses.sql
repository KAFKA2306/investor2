with extracted as (
    select
        cast(json_extract_string(json, '$.hypothesis_id') as varchar) as source_id,
        cast(filename as varchar) as source_path,
        upper(trim(coalesce(
            json_extract_string(json, '$.status'),
            json_extract_string(json, '$.research_status')
        ))) as status_code,
        coalesce(
            json_extract_string(json, '$.as_of'),
            json_extract_string(json, '$.created_at'),
            json_extract_string(json, '$.updated_at')
        ) as as_of_raw,
        json_extract_string(json, '$.thesis') as thesis,
        cast(null as varchar) as materiality_statement,
        cast(null as varchar) as next_action,
        md5(cast(json as varchar)) as payload_hash
    from {{ source('canonical', 'hypotheses') }}
), typed as (
    select
        *,
        try_cast(as_of_raw as timestamptz)::date as as_of_date,
        'hypothesis:' || coalesce(nullif(trim(source_id), ''), source_path) as record_key
    from extracted
), distinct_payloads as (
    select *
    from typed
    qualify row_number() over (
        partition by record_key, payload_hash
        order by source_path
    ) = 1
), conflicts as (
    select
        *,
        count(*) over (partition by record_key) as payload_version_count
    from distinct_payloads
)
select *
from conflicts
qualify row_number() over (partition by record_key order by payload_hash) = 1
