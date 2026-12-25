{{ config(materialized='table') }}

-- Joins each observation to its series and source. Replaces the PostgreSQL view
-- market_data.v_curve_observation from db/interest_rates/003_views.sql.
select
    s.series_key,
    s.series_name,
    s.country_code,
    s.currency_code,
    s.measure,
    s.curve_family,
    s.tenor_years,
    s.tenor_label,
    s.unit,
    s.frequency,
    s.quote_type,
    s.methodology,
    s.is_derived,
    o.observed_on,
    o.observed_at,
    o.value,
    o.revision,
    o.quality_flag,
    src.source_key,
    src.source_name,
    src.authority,
    src.source_url,
    s.metadata_json as series_metadata_json
from {{ ref('stg_interest_rates__observations') }} o
join {{ ref('stg_interest_rates__series') }} s using (series_key)
join {{ ref('stg_interest_rates__sources') }} src using (source_key)
