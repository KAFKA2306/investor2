-- Fails (returns a row) unless each legacy mstr CSV has exactly its pinned number of data rows in the archive,
-- and no other source file appears. The expected counts are the data rows of the CSVs at the pinned commit.
with expected(source_file, expected_count) as (
    values
        ('data/btcholdings.csv', 42),
        ('output/mstr_btc_metrics_daily.csv', 1680),
        ('output/mstr_btc_metrics_monthly_avg.csv', 56),
        ('output/sp500_data.csv', 1680),
        ('data/mstr_financial_data.csv', 18)
),
actual as (
    select source_file, count(*) as actual_count
    from {{ source('canonical', 'mstr_legacy_archive') }}
    group by 1
)
select
    coalesce(expected.source_file, actual.source_file) as source_file,
    expected.expected_count,
    actual.actual_count
from expected
full outer join actual on expected.source_file = actual.source_file
where expected.expected_count is distinct from actual.actual_count
