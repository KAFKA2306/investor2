select
    cast(source_key as varchar) as source_key,
    cast(source_name as varchar) as source_name,
    cast(authority as varchar) as authority,
    cast(source_url as varchar) as source_url,
    cast(access_method as varchar) as access_method,
    cast(metadata as varchar) as metadata_json
from {{ ref('interest_rates_sources') }}
