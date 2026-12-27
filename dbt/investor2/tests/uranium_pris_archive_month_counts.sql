-- Fails (returns a row) unless each archive month holds exactly the pinned number of PRIS files, and no other month exists.
with expected(archive_month, expected_count) as (
    values ('2026-08', 5), ('2026-09', 5), ('2026-10', 4), ('2026-11', 4), ('2026-12', 4)
),
actual as (
    select regexp_extract(source_path, '/([0-9]{4}-[0-9]{2})-[0-9]{2}/', 1) as archive_month, count(*) as actual_count
    from {{ source('canonical', 'uranium_pris_archive') }}
    group by 1
)
select
    coalesce(expected.archive_month, actual.archive_month) as archive_month,
    expected.expected_count,
    actual.actual_count
from expected
full outer join actual on expected.archive_month = actual.archive_month
where expected.expected_count is distinct from actual.actual_count
