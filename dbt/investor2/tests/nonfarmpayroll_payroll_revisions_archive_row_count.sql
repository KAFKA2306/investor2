-- Fails (returns a row) unless the frozen nonfarmpayroll payroll-revisions CSV has exactly its 15 data rows (header excluded).
select record_count
from (
    select count(*) as record_count
    from {{ source('canonical', 'nonfarmpayroll_payroll_revisions_archive') }}
)
where record_count <> 15
