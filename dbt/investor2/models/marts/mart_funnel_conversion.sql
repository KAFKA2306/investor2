{{ config(unique_key='snapshot_key') }}

with population as (
    select * from {{ ref('int_guardrail_decisions') }}
), queue as (
    select count(*) as queue_count from {{ ref('int_llm_triage_queue') }}
), stages as (
    select 1 as stage_order, 'canonical_records' as stage_name, count(*)::bigint as item_count from population
    union all
    select 2, 'guardrail_passed', count(*)::bigint from population where guardrail_outcome = 'passed'
    union all
    select 3, 'fresh_alive', count(*)::bigint from population where guardrail_outcome = 'passed' and registry_state = 'alive'
    union all
    select 4, 'llm_triage_queue', queue_count::bigint from queue
), staged as (
    select *, lag(item_count) over (order by stage_order) as previous_stage_item_count
    from stages
), prior as (
    {% if is_incremental() %}
    select stage_name, item_count
    from {{ this }}
    where snapshot_date = (
        select max(snapshot_date) from {{ this }} where snapshot_date < current_date
    )
    {% else %}
    select cast(null as varchar) as stage_name, cast(null as bigint) as item_count where false
    {% endif %}
), population_metrics as (
    select
        count(*) filter (where guardrail_outcome = 'quarantined')::bigint as quarantined_count,
        count(*) filter (where registry_state = 'disproved')::bigint as disproved_count,
        count(*) filter (where registry_state = 'stale')::bigint as stale_count,
        count(*) filter (where guardrail_outcome = 'passed' and registry_state <> 'alive')::bigint as screened_out_count
    from population
), queue_metrics as (
    select avg(freshness_lag_days)::double as avg_freshness_lag_days
    from {{ ref('int_llm_triage_queue') }}
)
select
    current_date as snapshot_date,
    current_date::varchar || ':' || staged.stage_name as snapshot_key,
    staged.stage_name,
    staged.item_count,
    staged.previous_stage_item_count,
    staged.item_count / nullif(staged.previous_stage_item_count, 0)::double as pass_through_ratio,
    1 - staged.item_count / nullif(staged.previous_stage_item_count, 0)::double as reduction_ratio,
    prior.item_count as previous_item_count,
    staged.item_count - prior.item_count as item_count_delta,
    case when staged.stage_name = 'llm_triage_queue' then queue_metrics.avg_freshness_lag_days end as avg_freshness_lag_days,
    case when staged.stage_name = 'canonical_records' then population_metrics.quarantined_count end as quarantined_count,
    case when staged.stage_name = 'canonical_records' then population_metrics.disproved_count end as disproved_count,
    case when staged.stage_name = 'canonical_records' then population_metrics.stale_count end as stale_count,
    case when staged.stage_name = 'canonical_records' then population_metrics.screened_out_count end as screened_out_count,
    case when staged.stage_name = 'canonical_records' then staged.item_count - queue.queue_count end as records_excluded_from_queue,
    case when staged.stage_name = 'canonical_records' then 1 - queue.queue_count / nullif(staged.item_count, 0)::double end as reduction_vs_canonical_ratio,
    cast(null as bigint) as tokens_avoided,
    'uninstrumented' as token_savings_status
from staged
left join prior using (stage_name)
cross join population_metrics
cross join queue_metrics
cross join queue
