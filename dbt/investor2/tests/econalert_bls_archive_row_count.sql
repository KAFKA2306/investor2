-- Fails (returns a row) unless the econalert BLS archive holds exactly the 24 pinned files.
select record_count
from (
    select count(*) as record_count
    from {{ source('canonical', 'econalert_bls_archive') }}
)
where record_count <> 24
