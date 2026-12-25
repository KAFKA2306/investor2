{{ config(materialized='table') }}

-- Company identity with fact, filing and timeline counts. Replaces company_intelligence.v_company_profile.
select
    c.company_id,
    c.edinet_code,
    c.sec_code,
    c.jcn,
    c.legal_name_ja,
    c.legal_name_en,
    c.industry_code,
    c.listed_market,
    c.active,
    max(coalesce(f.period_end, f.instant_date)) filter (
        where coalesce(json_extract_string(f.dimensions_json, '$.scenario'), 'actual') = 'actual'
    ) as latest_period_end,
    count(distinct f.filing_id) filter (where f.filing_id is not null) as filing_count,
    count(distinct f.fact_id) as fact_count,
    count(distinct t.timeline_event_id) as timeline_event_count
from {{ ref('stg_company_intelligence__company') }} c
left join {{ ref('stg_company_intelligence__fact') }} f on f.company_id = c.company_id
left join {{ ref('stg_company_intelligence__timeline_event') }} t on t.company_id = c.company_id
group by
    c.company_id,
    c.edinet_code,
    c.sec_code,
    c.jcn,
    c.legal_name_ja,
    c.legal_name_en,
    c.industry_code,
    c.listed_market,
    c.active
