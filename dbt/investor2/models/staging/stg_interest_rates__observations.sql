select
    cast(series_key as varchar) as series_key,
    cast(observed_on as date) as observed_on,
    try_cast(observed_at as timestamp) as observed_at,
    cast(value as double) as value,
    cast(revision as integer) as revision,
    cast(quality_flag as varchar) as quality_flag
from {{ ref('interest_rates_observations') }}
