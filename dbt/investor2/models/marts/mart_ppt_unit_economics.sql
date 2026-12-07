{{ config(materialized='table') }}

select
    record_key,
    source_id,
    record_type,
    status_code,
    registry_state,
    guardrail_outcome,
    reason_code,
    1::bigint as research_output_count,
    cast(null as bigint) as input_tokens,
    cast(null as bigint) as output_tokens,
    cast(null as decimal(18, 6)) as api_cost_usd,
    cast(null as decimal(18, 6)) as compute_cost_usd,
    cast(null as double) as measured_return,
    'uninstrumented' as cost_measurement_status,
    'heterogeneous_unmapped' as performance_metric_status,
    (guardrail_outcome = 'quarantined' or registry_state in ('disproved', 'stale', 'retired')) as pruning_candidate
from {{ ref('int_guardrail_decisions') }}
