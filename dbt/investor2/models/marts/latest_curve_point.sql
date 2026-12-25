{{ config(materialized='table') }}

-- Latest observation per curve series. Replaces market_data.v_latest_curve_point.
select distinct on (series_key)
    series_key,
    series_name,
    country_code,
    measure,
    curve_family,
    tenor_years,
    tenor_label,
    unit,
    observed_on,
    observed_at,
    value,
    quality_flag,
    methodology
from {{ ref('int_interest_rates_curve_observation') }}
where measure in ('nominal_yield', 'real_yield', 'yield_spread')
order by series_key, observed_on desc, revision desc
