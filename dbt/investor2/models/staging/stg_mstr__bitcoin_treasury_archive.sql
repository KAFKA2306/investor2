-- One row per archived live JSON file of KAFKA2306/mstr api/v1/bitcoin-treasury. source_path is the file
-- path at the pinned commit; payload_json is the parsed object as JSON text.
select
    cast(artifact_path as varchar) as artifact_path,
    cast(source_sha256 as varchar) as source_sha256,
    cast(provenance as varchar) as provenance,
    cast(regexp_extract(artifact_path, '(api/v1/bitcoin-treasury/[^/]+[.]json)$', 1) as varchar) as source_path,
    cast(payload as varchar) as payload_json
from {{ source('canonical', 'mstr_bitcoin_treasury_archive') }}
