{{ config(materialized='table') }}

-- Latest annual actual financials per company. Replaces company_intelligence.v_latest_financials.
-- facts_json keeps every concept of the latest period with its unit, source and dimensions.
with ranked as (
    select
        h.*,
        dense_rank() over (
            partition by h.sec_code
            order by coalesce(h.period_end, h.instant_date) desc
        ) as period_rank
    from {{ ref('int_company_fact_history') }} h
    where h.consolidated is distinct from false
      and coalesce(json_extract_string(h.dimensions_json, '$.scenario'), 'actual') = 'actual'
),
latest as (
    select * from ranked where period_rank = 1
),
agg as (
    select
        sec_code,
        edinet_code,
        legal_name_ja,
        max(coalesce(period_end, instant_date)) as period_end,
        max(value_numeric) filter (where concept_key = 'revenue') as revenue,
        max(value_numeric) filter (where concept_key = 'operating_profit') as operating_profit,
        max(value_numeric) filter (where concept_key = 'profit_attributable_to_owners') as profit_attributable_to_owners,
        max(value_numeric) filter (where concept_key = 'total_assets') as total_assets,
        max(value_numeric) filter (where concept_key = 'equity_attributable_to_owners') as equity_attributable_to_owners,
        max(value_numeric) filter (where concept_key = 'cash_and_cash_equivalents') as cash_and_cash_equivalents,
        max(value_numeric) filter (where concept_key = 'operating_cash_flow') as operating_cash_flow,
        max(value_numeric) filter (where concept_key = 'investing_cash_flow') as investing_cash_flow,
        max(value_numeric) filter (where concept_key = 'financing_cash_flow') as financing_cash_flow,
        max(value_numeric) filter (where concept_key = 'business_profit') as business_profit,
        max(value_numeric) filter (where concept_key = 'profit_before_tax') as profit_before_tax,
        max(value_numeric) filter (where concept_key = 'profit_for_period') as profit_for_period,
        max(value_numeric) filter (where concept_key = 'order_intake') as order_intake,
        max(value_numeric) filter (where concept_key = 'order_backlog') as order_backlog,
        max(value_numeric) filter (where concept_key = 'basic_eps') as basic_eps,
        max(value_numeric) filter (where concept_key = 'owners_equity_ratio') as owners_equity_ratio,
        max(value_numeric) filter (where concept_key = 'accounts_receivable') as accounts_receivable,
        max(value_numeric) filter (where concept_key = 'contract_assets') as contract_assets,
        max(value_numeric) filter (where concept_key = 'contract_liabilities') as contract_liabilities,
        max(value_numeric) filter (where concept_key = 'net_interest_bearing_debt') as net_interest_bearing_debt
    from latest
    group by sec_code, edinet_code, legal_name_ja
),
facts_agg as (
    select
        sec_code,
        json_group_object(concept_key, json_object(
            'value', value_numeric,
            'unit', unit,
            'source', source_key,
            'fact_id', fact_id,
            'element_id', element_id,
            'context_id', context_id,
            'dimensions', json(dimensions_json)
        )) as facts_json
    from latest
    where concept_key is not null
    group by sec_code
)
select
    agg.*,
    facts_agg.facts_json
from agg
left join facts_agg using (sec_code)
