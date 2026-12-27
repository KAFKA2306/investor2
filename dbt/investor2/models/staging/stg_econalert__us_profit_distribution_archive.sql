-- One row per archived econalert US profit distribution artifact. The raw JSON content stays as text; it is not parsed here.
select
    cast(artifact_path as varchar) as artifact_path,
    cast(artifact_sha256 as varchar) as artifact_sha256,
    cast(source_path as varchar) as source_path,
    cast(source_sha as varchar) as source_sha,
    cast(captured_at as varchar) as captured_at,
    cast(content_utf8 as varchar) as content_text
from {{ source('canonical', 'econalert_us_profit_distribution_archive') }}
