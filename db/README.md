# PostgreSQL SQL (migrated from KAFKA2306/investor)

This directory holds the PostgreSQL DDL, views, seed data and smoke tests for the company-intelligence and interest-rate stores. The files were copied byte-for-byte from `KAFKA2306/investor` at commit `b6ed3353` (`db/company_intelligence/` and `db/interest_rates/`). Each file was read before copying and contains only company, filing, and market aggregates, source metadata, and test assertions. It holds no personal data and no credentials.

Canonical location is still open. The ADR `database-platform-boundaries` (Accepted, Resolves #2) and `dbt/investor2/README.md` both record PostgreSQL versus dbt as an owner decision. The dbt models under `dbt/investor2` read the same data from seeds, so this copy is not yet the source of truth.

## Apply order

Run in this order against a fresh database.

1. `company_intelligence/001_schema.sql`
2. `company_intelligence/002_views.sql`
3. `company_intelligence/003_seed.sql`
4. `company_intelligence/004_mhi_fy2026_q1.sql`
5. `company_intelligence/005_mhi_company_profile_20260331.sql`
6. `company_intelligence/006_mhi_workforce_20260331.sql`
7. `company_intelligence/007_food_workforce_20260331.sql`
8. `interest_rates/001_schema.sql`
9. `interest_rates/003_views.sql`

Smoke tests (`900`–`903`, run after their data load):

- `company_intelligence/900_smoke_test.sql` through `903_*` assert the MHI and food-company facts (for example, 70 facts and 67 segment facts for sec_code 7011).
- `interest_rates/900_smoke_test.sql` asserts at least 6 sources, 53 series and 86 observations. These rows come from ingestion, not from this directory, so on an empty database this test fails by design.

## Verification

On a fresh `postgres:18.4-bookworm` container, files 001–007 and the company smoke tests (900–903) apply with `ON_ERROR_STOP` and no errors. The company fact count after the load is 70. The interest-rate DDL and views (001, 003) also apply without error.

## Excluded

The source's tables `company_alias`, `executive_snapshot`, `fact_lineage` and `shareholder_snapshot` have no rows and no dbt references. This directory includes their DDL only as part of `001_schema.sql`. No data from `THE_SHASHI` (`redistribution_allowed = false`) is included.
