-- One row per archived EIA electricity file. The raw JSON content stays as text; it is not parsed here.
-- archive_month is the UTC year-month of the file's retrieved_at (captured_at), which the archive enforces as UTC.
select
    cast(artifact_path as varchar) as artifact_path,
    cast(artifact_sha256 as varchar) as artifact_sha256,
    cast(source_path as varchar) as source_path,
    cast(source_sha as varchar) as source_sha,
    cast(captured_at as varchar) as captured_at,
    cast(substr(captured_at, 1, 7) as varchar) as archive_month,
    cast(record_count as bigint) as record_count,
    cast(content_utf8 as varchar) as content_text
from {{ source('canonical', 'electricity_eia_archive') }}
