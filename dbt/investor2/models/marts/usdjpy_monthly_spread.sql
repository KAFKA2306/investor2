{{ config(materialized='table') }}

-- Monthly USD/JPY average with the matching 2Y and 10Y nominal spreads on the same date.
-- Replaces market_data.v_monthly_usdjpy_rate_spreads.
with obs as (
    select series_key, observed_on, value from {{ ref('stg_interest_rates__observations') }}
)
select
    fx.observed_on as month,
    fx.value as usdjpy_monthly_average,
    spread_2y.value as nominal_spread_2y_percentage_points,
    spread_10y.value as nominal_spread_10y_percentage_points
from obs fx
join obs spread_2y
  on spread_2y.series_key = 'USJP_NOMINAL_SPREAD_2Y_MONTHLY'
 and spread_2y.observed_on = fx.observed_on
join obs spread_10y
  on spread_10y.series_key = 'USJP_NOMINAL_SPREAD_10Y_MONTHLY'
 and spread_10y.observed_on = fx.observed_on
where fx.series_key = 'USDJPY_MONTHLY_AVG'
order by fx.observed_on
