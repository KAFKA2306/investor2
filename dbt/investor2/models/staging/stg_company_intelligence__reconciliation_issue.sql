select
    cast(reconciliation_issue_id as bigint) as reconciliation_issue_id,
    cast(company_id as bigint) as company_id,
    cast(fact_concept_id as bigint) as fact_concept_id,
    cast(period_end as date) as period_end,
    cast(official_fact_id as bigint) as official_fact_id,
    cast(comparison_fact_id as bigint) as comparison_fact_id,
    cast(issue_type as varchar) as issue_type,
    cast(absolute_difference as decimal(38, 8)) as absolute_difference,
    cast(relative_difference as decimal(20, 10)) as relative_difference,
    cast(status as varchar) as status,
    cast(resolution_note as varchar) as resolution_note
from {{ ref('company_intelligence_reconciliation_issue') }}
