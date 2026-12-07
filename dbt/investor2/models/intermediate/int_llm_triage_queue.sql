{{ config(materialized='view') }}

select
    record_key,
    source_id as research_id,
    status_code,
    as_of_date,
    date_diff('day', as_of_date, current_date) as freshness_lag_days,
    materiality_statement,
    next_action,
    case
        when status_code = 'CONDITION' then 1
        when status_code = 'USE' then 2
    end as triage_rank,
    reason_code
from {{ ref('int_guardrail_decisions') }}
where guardrail_outcome = 'passed'
    and registry_state = 'alive'
    and record_type = 'research_result'
    and (
        (status_code = 'CONDITION' and nullif(trim(materiality_statement), '') is not null)
        or (status_code = 'USE' and nullif(trim(next_action), '') is not null)
    )
