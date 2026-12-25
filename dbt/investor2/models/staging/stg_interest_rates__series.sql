select
    cast(series_key as varchar) as series_key,
    cast(series_name as varchar) as series_name,
    cast(country_code as varchar) as country_code,
    cast(currency_code as varchar) as currency_code,
    cast(measure as varchar) as measure,
    cast(curve_family as varchar) as curve_family,
    cast(instrument_type as varchar) as instrument_type,
    cast(tenor_years as double) as tenor_years,
    cast(tenor_label as varchar) as tenor_label,
    cast(unit as varchar) as unit,
    cast(frequency as varchar) as frequency,
    cast(quote_type as varchar) as quote_type,
    cast(source_key as varchar) as source_key,
    cast(methodology as varchar) as methodology,
    cast(is_derived as boolean) as is_derived,
    cast(metadata as varchar) as metadata_json
from {{ ref('interest_rates_series') }}
