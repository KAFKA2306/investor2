select
    cast(company_id as bigint) as company_id,
    cast(edinet_code as varchar) as edinet_code,
    cast(sec_code as varchar) as sec_code,
    cast(jcn as varchar) as jcn,
    cast(legal_name_ja as varchar) as legal_name_ja,
    cast(legal_name_en as varchar) as legal_name_en,
    cast(industry_code as varchar) as industry_code,
    cast(fiscal_year_end_month as smallint) as fiscal_year_end_month,
    cast(fiscal_year_end_day as smallint) as fiscal_year_end_day,
    cast(listed_market as varchar) as listed_market,
    cast(active as boolean) as active,
    cast(metadata as varchar) as metadata_json
from {{ ref('company_intelligence_company') }}
