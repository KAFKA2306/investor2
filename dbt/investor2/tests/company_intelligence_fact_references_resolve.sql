-- Every fact that names a filing or raw document must reference an existing row.
select f.fact_id
from {{ ref('stg_company_intelligence__fact') }} f
left join {{ ref('stg_company_intelligence__filing') }} fl on fl.filing_id = f.filing_id
left join {{ ref('stg_company_intelligence__raw_document') }} rd on rd.raw_document_id = f.raw_document_id
where (f.filing_id is not null and fl.filing_id is null)
   or (f.raw_document_id is not null and rd.raw_document_id is null)
