{{ config(unique_key='record_key') }}

with mapped as (
    select
        r.*,
        p.registry_state as mapped_state,
        p.guardrail_outcome as mapped_outcome,
        p.reason_code as mapped_reason,
        p.ttl_days
    from {{ ref('int_research_registry') }} as r
    left join {{ ref('guardrail_status_map') }} as p
        on p.record_type = r.record_type
        and p.status_code = r.status_code
), evaluated as (
    select
        *,
        case
            when nullif(trim(source_id), '') is null then 'missing_identity'
            when payload_version_count > 1 then 'conflicting_duplicate_identity'
            when status_code is null then 'missing_status'
            when mapped_outcome is null then 'unmapped_status'
            when mapped_outcome = 'quarantined' then mapped_reason
            when as_of_raw is null then 'missing_as_of'
            when as_of_date is null then 'invalid_as_of'
            when as_of_date > current_date then 'future_as_of'
            when mapped_state = 'alive' and date_diff('day', as_of_date, current_date) > ttl_days
                then 'evidence_ttl_expired'
            else mapped_reason
        end as reason_code,
        case
            when nullif(trim(source_id), '') is null then 'quarantined'
            when payload_version_count > 1 then 'quarantined'
            when status_code is null or mapped_outcome is null then 'quarantined'
            when mapped_outcome = 'quarantined' then 'quarantined'
            when as_of_raw is null or as_of_date is null or as_of_date > current_date then 'quarantined'
            else 'passed'
        end as guardrail_outcome
    from mapped
)
select
    record_type,
    source_id,
    record_key,
    status_code,
    as_of_raw,
    as_of_date,
    case
        when guardrail_outcome = 'quarantined' then cast(null as varchar)
        when mapped_state = 'alive' and reason_code = 'evidence_ttl_expired' then 'stale'
        else mapped_state
    end as registry_state,
    guardrail_outcome,
    reason_code,
    ttl_days,
    thesis,
    materiality_statement,
    next_action,
    source_path,
    payload_hash
from evaluated
