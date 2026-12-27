-- Fails (returns a row) unless the econalert World Bank archive holds exactly the 2 pinned files.
select record_count
from (
    select count(*) as record_count
    from {{ source('canonical', 'econalert_world_bank_archive') }}
)
where record_count <> 2
