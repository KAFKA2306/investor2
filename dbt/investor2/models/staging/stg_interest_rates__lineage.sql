select
    cast(derived_series_key as varchar) as derived_series_key,
    cast(derived_observed_on as date) as derived_observed_on,
    cast(input_series_key as varchar) as input_series_key,
    cast(input_observed_on as date) as input_observed_on,
    cast(relation as varchar) as relation,
    cast(weight as double) as weight
from {{ ref('interest_rates_lineage') }}
