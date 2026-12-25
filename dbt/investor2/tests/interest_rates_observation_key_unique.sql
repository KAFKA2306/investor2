-- Each series, date and revision must appear once.
select series_key, observed_on, revision, count(*) as row_count
from {{ ref('stg_interest_rates__observations') }}
group by series_key, observed_on, revision
having count(*) > 1
