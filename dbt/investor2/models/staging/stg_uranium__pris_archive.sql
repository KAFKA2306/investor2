-- One row per archived IAEA PRIS reactor file. archive_month is the YYYY-MM of the <YYYY-MM-DD> folder in source_path.
-- The raw JSON content stays as text; it is not parsed here.
select
    cast(artifact_path as varchar) as artifact_path,
    cast(artifact_sha256 as varchar) as artifact_sha256,
    cast(source_path as varchar) as source_path,
    cast(source_sha as varchar) as source_sha,
    cast(captured_at as varchar) as captured_at,
    cast(regexp_extract(source_path, '/([0-9]{4}-[0-9]{2})-[0-9]{2}/', 1) as varchar) as archive_month,
    cast(record_count as bigint) as record_count,
    cast(content_utf8 as varchar) as content_text
from {{ source('canonical', 'uranium_pris_archive') }}
