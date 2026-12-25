{{ config(materialized='table') }}

select
    reuse_key,
    latest_dataset_id,
    latest_source_name,
    latest_status_code,
    latest_snapshot_id,
    latest_observed_date,
    datediff('day', latest_observed_date, current_date) as days_since_observed,
    snapshot_count,
    accepted_count,
    case
        when latest_status_code != 'accepted' then 'not_accepted'
        when latest_observed_date is null then 'missing_date'
        when datediff('day', latest_observed_date, current_date) <= 7 then 'fresh'
        when datediff('day', latest_observed_date, current_date) <= 30 then 'aging'
        else 'stale'
    end as freshness_bucket
from {{ ref('mart_snapshot_coverage') }}
