-- One row per record of the frozen KAFKA2306/nonfarmpayroll payroll-vintages.json (BLS release vintages).
-- The records array is unnested without changing any value; every value stays as the text in the JSON.
select
    cast(json_extract_string(record.value, '$.observation_month') as varchar) as observation_month,
    cast(json_extract_string(record.value, '$.release_date') as varchar) as release_date,
    cast(json_extract_string(record.value, '$.revision_stage') as varchar) as revision_stage,
    cast(json_extract_string(record.value, '$.value_thousands') as varchar) as value_thousands,
    cast(json_extract_string(record.value, '$.series_id') as varchar) as series_id,
    cast(json_extract_string(record.value, '$.unit') as varchar) as unit,
    cast(json_extract_string(record.value, '$.seasonal_adjustment') as varchar) as seasonal_adjustment,
    cast(json_extract_string(record.value, '$.source_document_id') as varchar) as source_document_id,
    cast(json_extract_string(record.value, '$.source_url') as varchar) as source_url,
    cast(json_extract_string(record.value, '$.retrieved_at') as varchar) as retrieved_at,
    cast(json_extract_string(record.value, '$.source_snapshot_sha256') as varchar) as source_snapshot_sha256
from {{ source('canonical', 'nonfarmpayroll_payroll_vintages_archive') }} as archive,
    json_each(json_extract(archive.json, '$.records')) as record
