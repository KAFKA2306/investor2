{{ config(materialized='table') }}

-- U.S.-Japan real yield spread by tenor. Replaces market_data.v_us_japan_real_spread.
select
    observed_on,
    tenor_years,
    tenor_label,
    value as us_minus_japan_percentage_points,
    quality_flag,
    methodology
from {{ ref('int_interest_rates_curve_observation') }}
where curve_family = 'US_JP_REAL_SPREAD'
order by observed_on, tenor_years
