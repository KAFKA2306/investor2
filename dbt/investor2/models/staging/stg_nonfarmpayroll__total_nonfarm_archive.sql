-- One row per data row of the frozen KAFKA2306/nonfarmpayroll total-nonfarm CSV (BLS CES0000000001).
-- Every value stays as the text in the file; nothing is converted.
select
    cast(series_id as varchar) as series_id,
    cast(observation_date as varchar) as observation_date,
    cast(value_thousands as varchar) as value_thousands,
    cast(preliminary as varchar) as preliminary
from {{ source('canonical', 'nonfarmpayroll_total_nonfarm_archive') }}
