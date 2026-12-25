select
    cast(fact_concept_id as bigint) as fact_concept_id,
    cast(concept_key as varchar) as concept_key,
    cast(statement_type as varchar) as statement_type,
    cast(label_ja as varchar) as label_ja,
    cast(label_en as varchar) as label_en,
    cast(value_type as varchar) as value_type,
    cast(canonical_unit as varchar) as canonical_unit,
    cast(instant_or_duration as varchar) as instant_or_duration,
    cast(aggregation_rule as varchar) as aggregation_rule
from {{ ref('company_intelligence_fact_concept') }}
