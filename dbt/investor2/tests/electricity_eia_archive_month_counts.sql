-- Fails (returns a row) unless each archive month holds exactly the pinned number of EIA files, and no other month exists.
with expected(archive_month, expected_count) as (
    values ('2026-08', 16), ('2026-09', 31), ('2026-10', 29), ('2026-11', 29), ('2026-12', 26)
),
actual as (
    select substr(captured_at, 1, 7) as archive_month, count(*) as actual_count
    from {{ source('canonical', 'electricity_eia_archive') }}
    group by 1
)
select
    coalesce(expected.archive_month, actual.archive_month) as archive_month,
    expected.expected_count,
    actual.actual_count
from expected
full outer join actual on expected.archive_month = actual.archive_month
where expected.expected_count is distinct from actual.actual_count
