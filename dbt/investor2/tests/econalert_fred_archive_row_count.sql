-- Fails (returns a row) unless the econalert FRED liquidity archive holds exactly the 26 pinned files.
select record_count
from (
    select count(*) as record_count
    from {{ source('canonical', 'econalert_fred_archive') }}
)
where record_count <> 26
