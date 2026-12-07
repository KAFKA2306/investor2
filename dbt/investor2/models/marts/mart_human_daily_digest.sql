{{ config(unique_key='digest_date') }}

with today_funnel as (
    select item_count as queue_count
    from {{ ref('mart_funnel_conversion') }}
    where snapshot_date = current_date and stage_name = 'llm_triage_queue'
), queue_top as (
    select string_agg(research_id, ', ' order by triage_rank, research_id) as top_triage_items
    from (
        select research_id, triage_rank
        from {{ ref('int_llm_triage_queue') }}
        order by triage_rank, research_id
        limit 5
    )
), current_health as (
    select * from {{ ref('mart_knowledge_health') }} where snapshot_date = current_date
), previous_health as (
    {% if is_incremental() %}
    select * from {{ ref('mart_knowledge_health') }}
    where snapshot_date = (
        select max(snapshot_date) from {{ ref('mart_knowledge_health') }} where snapshot_date < current_date
    )
    {% else %}
    select * from {{ ref('mart_knowledge_health') }} where false
    {% endif %}
), transitions as (
    select
        count(*) filter (where current_health.registry_state = 'stale' and previous_health.registry_state = 'alive')::bigint as newly_stale_count,
        count(*) filter (where current_health.registry_state = 'disproved' and previous_health.registry_state = 'alive')::bigint as newly_disproved_count
    from current_health
    inner join previous_health using (record_key)
), quarantine as (
    select
        count(*)::bigint as quarantine_count,
        string_agg(reason_summary, '; ' order by reason_code) as quarantine_alerts
    from (
        select reason_code, reason_code || '=' || count(*)::varchar as reason_summary
        from {{ ref('int_guardrail_decisions') }}
        where guardrail_outcome = 'quarantined'
        group by reason_code
    )
), previous_digest as (
    {% if is_incremental() %}
    select queue_count
    from {{ this }}
    where digest_date = (select max(digest_date) from {{ this }} where digest_date < current_date)
    {% else %}
    select cast(null as bigint) as queue_count where false
    {% endif %}
)
select
    current_date as digest_date,
    today_funnel.queue_count,
    today_funnel.queue_count - previous_digest.queue_count as queue_count_delta,
    queue_top.top_triage_items,
    (select count(*)::bigint from current_health where registry_state = 'stale') as stale_count,
    (select count(*)::bigint from current_health where registry_state = 'disproved') as disproved_count,
    case when (select count(*) from previous_health) = 0 then cast(null as bigint) else transitions.newly_stale_count end as newly_stale_count,
    case when (select count(*) from previous_health) = 0 then cast(null as bigint) else transitions.newly_disproved_count end as newly_disproved_count,
    quarantine.quarantine_count,
    quarantine.quarantine_alerts
from today_funnel
cross join queue_top
cross join transitions
cross join quarantine
left join previous_digest on true
