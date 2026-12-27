-- One row per data row of the frozen KAFKA2306/nonfarmpayroll payroll-revisions CSV (BLS release-to-release
-- revisions of total nonfarm). observation_month is the YYYY-MM key. Every value stays as the text in the file.
select
    cast(observation_month as varchar) as observation_month,
    cast(from_stage as varchar) as from_stage,
    cast(to_stage as varchar) as to_stage,
    cast(from_value_thousands as varchar) as from_value_thousands,
    cast(to_value_thousands as varchar) as to_value_thousands,
    cast(revision_thousands as varchar) as revision_thousands,
    cast(release_date as varchar) as release_date,
    cast(source_document_id as varchar) as source_document_id,
    cast(source_url as varchar) as source_url,
    cast(source_snapshot_sha256 as varchar) as source_snapshot_sha256
from {{ source('canonical', 'nonfarmpayroll_payroll_revisions_archive') }}
