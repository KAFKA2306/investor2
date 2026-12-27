-- Fails (returns a row) unless the econalert US profit distribution archive holds exactly the 18 pinned files.
select record_count
from (
    select count(*) as record_count
    from {{ source('canonical', 'econalert_us_profit_distribution_archive') }}
)
where record_count <> 18
