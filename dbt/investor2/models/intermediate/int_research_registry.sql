{{ config(unique_key='record_key') }}

select
    'research_result' as record_type,
    source_id,
    record_key,
    status_code,
    as_of_raw,
    as_of_date,
    thesis,
    materiality_statement,
    next_action,
    source_path,
    payload_hash,
    payload_version_count
from {{ ref('stg_docs_research__results') }}

union all

select
    'hypothesis' as record_type,
    source_id,
    record_key,
    status_code,
    as_of_raw,
    as_of_date,
    thesis,
    materiality_statement,
    next_action,
    source_path,
    payload_hash,
    payload_version_count
from {{ ref('stg_hypothesis_lab__hypotheses') }}
