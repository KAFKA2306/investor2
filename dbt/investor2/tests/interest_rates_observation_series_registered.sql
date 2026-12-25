-- Every observation must reference a registered series.
select o.series_key
from {{ ref('stg_interest_rates__observations') }} o
left join {{ ref('stg_interest_rates__series') }} s using (series_key)
where s.series_key is null
