{{ config(materialized='table') }}

with snapshots as (
    select * from {{ ref('stg_input_ledger__snapshots') }}
),
ranked as (
    select
        *,
        row_number() over (
            partition by reuse_key
            order by
                case when status_code = 'accepted' then 0 else 1 end,
                observed_at_date desc nulls last,
                retrieved_at_date desc nulls last,
                snapshot_id desc
        ) as rn
    from snapshots
),
agg as (
    select
        reuse_key,
        count(*) as snapshot_count,
        sum(case when status_code = 'accepted' then 1 else 0 end) as accepted_count,
        sum(coalesce(record_count, 0)) as total_record_count,
        min(observed_at_date) as first_observed_date,
        max(observed_at_date) as latest_observed_date
    from snapshots
    group by reuse_key
),
coverage as (
    select
        agg.reuse_key,
        ranked.dataset_id as latest_dataset_id,
        ranked.source_name as latest_source_name,
        ranked.source_kind as latest_source_kind,
        ranked.status_code as latest_status_code,
        ranked.snapshot_id as latest_snapshot_id,
        ranked.artifact_path as latest_artifact_path,
        ranked.artifact_sha256 as latest_artifact_sha256,
        agg.snapshot_count,
        agg.accepted_count,
        agg.total_record_count,
        agg.first_observed_date,
        agg.latest_observed_date,
        (agg.snapshot_count > 1) as has_multiple_snapshots
    from agg
    inner join ranked
        on agg.reuse_key = ranked.reuse_key
       and ranked.rn = 1
)
-- Freshness is a derived column of the same reuse_key grain, so it lives here
-- rather than in a second table.
select
    coverage.*,
    datediff('day', coverage.latest_observed_date, current_date) as days_since_observed,
    case
        when coverage.latest_status_code != 'accepted' then 'not_accepted'
        when coverage.latest_observed_date is null then 'missing_date'
        when datediff('day', coverage.latest_observed_date, current_date) <= 7 then 'fresh'
        when datediff('day', coverage.latest_observed_date, current_date) <= 30 then 'aging'
        else 'stale'
    end as freshness_bucket
from coverage
