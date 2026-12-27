-- Fails (returns a row) when one CSV data row of the legacy mstr archive appears more than once.
select
    source_file,
    source_row,
    count(*) as duplicate_count
from {{ ref('stg_mstr__legacy_archive') }}
group by source_file, source_row
having count(*) > 1
