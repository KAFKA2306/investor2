-- Fails (returns a row) unless the frozen nonfarmpayroll total-nonfarm CSV has exactly its 61 data rows (header excluded).
select record_count
from (
    select count(*) as record_count
    from {{ source('canonical', 'nonfarmpayroll_total_nonfarm_archive') }}
)
where record_count <> 61
