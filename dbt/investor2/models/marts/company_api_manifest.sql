{{ config(materialized='table') }}

-- Resource paths per active company. Replaces company_intelligence.v_api_manifest.
select
    c.sec_code,
    c.edinet_code,
    c.legal_name_ja,
    json_object(
        'profile', printf('/v1/companies/%s', c.sec_code),
        'financials', printf('/v1/companies/%s/financials', c.sec_code),
        'facts', printf('/v1/companies/%s/facts', c.sec_code),
        'filings', printf('/v1/companies/%s/filings', c.sec_code),
        'timeline', printf('/v1/companies/%s/timeline', c.sec_code),
        'reconciliation', printf('/v1/companies/%s/reconciliation', c.sec_code),
        'compatibility_manifest', printf('/api/%s/manifest.json', c.sec_code),
        'compatibility_financials', printf('/api/%s/financials.json', c.sec_code),
        'compatibility_timeline', printf('/api/%s/timeline.json', c.sec_code)
    ) as resources_json
from {{ ref('stg_company_intelligence__company') }} c
where c.active
