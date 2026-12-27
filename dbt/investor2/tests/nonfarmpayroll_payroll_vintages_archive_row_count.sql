-- Fails (returns a row) unless the staged nonfarmpayroll payroll-vintages JSON has exactly the 24 records
-- its own record_count states.
select record_count
from (
    select count(*) as record_count
    from {{ ref('stg_nonfarmpayroll__payroll_vintages_archive') }}
)
where record_count <> 24
