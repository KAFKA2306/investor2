-- One row per archived data row of the legacy KAFKA2306/mstr CSVs. row_date is the Date cell as text and
-- archive_month is its YYYY-MM. fields_json keeps every cell as a string (no numeric conversion).
select
    cast(source_file as varchar) as source_file,
    cast(source_row as bigint) as source_row,
    cast(source_sha256 as varchar) as source_sha256,
    cast(provenance as varchar) as provenance,
    cast(json_extract_string(fields, '$.Date') as varchar) as row_date,
    cast(substr(json_extract_string(fields, '$.Date'), 1, 7) as varchar) as archive_month,
    cast(fields as varchar) as fields_json
from {{ source('canonical', 'mstr_legacy_archive') }}
