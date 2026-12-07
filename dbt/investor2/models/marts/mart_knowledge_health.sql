{{ config(unique_key='snapshot_key') }}

select
    current_date as snapshot_date,
    current_date::varchar || ':' || record_key as snapshot_key,
    record_key,
    source_id,
    record_type,
    status_code,
    registry_state,
    as_of_date,
    date_diff('day', as_of_date, current_date) as age_days,
    ttl_days,
    reason_code
from {{ ref('int_guardrail_decisions') }}
where guardrail_outcome = 'passed'
    and registry_state in ('alive', 'disproved', 'stale', 'retired')
