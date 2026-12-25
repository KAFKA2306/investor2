with feeds as (
    select
        json as payload,
        filename as source_path,
        json_extract_string(json, '$.schema_version') as schema_version,
        json_extract_string(json, '$.source') as source_name,
        json_extract_string(json, '$.calendar_id') as calendar_id,
        json_extract_string(json, '$.calendar_title') as calendar_title,
        json_extract_string(json, '$.feed_url') as feed_url,
        json_extract_string(json, '$.calendar_url') as calendar_url,
        json_extract_string(json, '$.scope') as scope,
        try_cast(json_extract_string(json, '$.retrieved_at') as timestamptz) as retrieved_at,
        try_cast(json_extract_string(json, '$.feed_updated_at') as timestamptz) as feed_updated_at,
        try_cast(json_extract_string(json, '$.record_count') as integer) as feed_record_count,
        json_extract_string(json, '$.feed_sha256') as feed_sha256
    from {{ source('canonical', 'advent_calendar_feeds') }}
), expanded as (
    select
        feeds.*,
        json_extract_string(atom_entry.value, '$.id') as source_id,
        json_extract_string(atom_entry.value, '$.url') as article_url,
        json_extract_string(atom_entry.value, '$.title') as title,
        json_extract_string(atom_entry.value, '$.author') as author,
        try_cast(json_extract_string(atom_entry.value, '$.published_at') as timestamptz) as published_at,
        try_cast(json_extract_string(atom_entry.value, '$.updated_at') as timestamptz) as updated_at,
        json_extract_string(atom_entry.value, '$.feed_content') as feed_content,
        json_extract_string(atom_entry.value, '$.entry_sha256') as entry_sha256
    from feeds
    cross join lateral json_each(json_extract(feeds.payload, '$.items')) as atom_entry
)
select
    'qiita_advent_calendar:' || calendar_id || ':' || source_id as record_key,
    schema_version,
    source_name,
    calendar_id,
    calendar_title,
    feed_url,
    calendar_url,
    scope,
    retrieved_at,
    feed_updated_at,
    feed_record_count,
    feed_sha256,
    source_id,
    article_url,
    title,
    author,
    published_at,
    updated_at,
    feed_content,
    entry_sha256,
    source_path
from expanded
