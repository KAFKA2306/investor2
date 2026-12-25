# Investor2 research funnel (dbt-duckdb)

This disposable, read-only projection uses canonical JSON from `docs/research/results/**/summary.json` and `data/hypothesis_lab/hypotheses/*.json`. It adapts the note article's deterministic screening, retained negative knowledge, pre-review denylist, stale-knowledge review, resource visibility, and human digest to long-horizon investment research. It never submits trades or writes canonical ledgers.

Run from the repository root:

```bash
task analytics:dbt
```

For discovery, first run `UV_PROJECT_ENVIRONMENT=.venv/dbt uv sync --locked --python 3.12 --only-group analytics --no-install-project`. Then use the same `uv run` prefix as the task command with `dbt parse`, `dbt ls`, or `dbt deps` and the same `--project-dir` / `--profiles-dir` arguments. No dbt packages are currently required. The local DuckDB file and dbt artifacts live under `dbt/investor2/target/`, ignored by Git.

Research result statuses `CONDITION` and `USE` map to `alive`; `REJECT` is retained as `disproved`; explicit `RETIRED` remains retired. Active findings become `stale` after 90 days from an explicit source date. Missing or invalid dates, missing or unknown statuses, and conflicting duplicate identities are quarantined with reason codes. The 90-day window is a review policy, not a source fact. Unverified and unmapped outcomes do not enter the review queue. The queue includes only fresh, mapped `CONDITION` records with a source-provided capital-allocation materiality statement or `USE` records with a source-provided follow-up.

The registry and guardrail stages use keyed incremental merges over the canonical input set; daily marts persist snapshots by date. Run `task analytics:dbt` daily for funnel and knowledge-state deltas. The first run has no prior snapshot, so transition deltas remain null.

There is no comparable return/risk metric or per-record LLM token, API, or compute-cost telemetry across these heterogeneous artifacts. Token and cost fields are explicitly null and tagged `uninstrumented`; `tokens_avoided` remains null while deterministic record reduction is reported. The former per-record unit-economics mart (`mart_ppt_unit_economics`) was removed because every cost and performance field in it was a null placeholder, and it had no downstream consumer. All screening is DuckDB SQL; no LLM is called.

## Qiita Advent Calendar article inventory

The analytics:advent-calendar task retrieves the public Qiita Atom feed (default 2026/market-api) and refreshes `advent_calendar_articles` with every published calendar entry. The build reads the materialized feed at `data/research/advent_calendar/*.json`; if that feed has not been synced, the advent-calendar models fail closed on the missing input rather than building an empty table. These two models carry the `advent_calendar` tag, and the default `analytics:dbt` build excludes that tag, so the public build does not depend on the ignored feed; run `analytics:advent-calendar` to build them. It preserves the article URL, title, author, feed excerpt, source timestamps, feed scope, and hashes. Qiita marks externally hosted posts as External article; the task does not fetch or copy full article bodies.

This catalogue is separate from the validated-research and hypothesis tables. It records what was published but does not treat article claims as evidence, create signals, or change investment policy. The sync and DuckDB model run use no LLM or model API tokens.

## Migrated investor assets (interest rates and company intelligence)

The seeds below were moved from `KAFKA2306/investor` at commit `b6ed3353b2bc4a77be4a8a4253ebeb68188dc445`. Their SHA-256 hashes are listed in the migration pull request.

- `interest_rates_*.csv` are the CSV seeds in `db/interest_rates/seeds/` (sources, series, observations, lineage), copied byte for byte. Observations cover 2025-08-01 to 2026-07-31 and do not overlap the U.S. Treasury archive under `data/archives/us_treasury/`, which starts in 2026-10. The source does not carry per-row retrieval time or file hashes, so none are invented here.
- `company_intelligence_*.csv` were produced by applying `db/company_intelligence/001_schema.sql`, `003_seed.sql` and `004`-`007` to PostgreSQL 18.4 (`postgres:18.4-bookworm`) and exporting the populated tables with `COPY ... CSV HEADER`. `timeline_event` and `reconciliation_issue` have no rows and are header-only seeds with declared column types. The `company_alias`, `executive_snapshot`, `fact_lineage` and `shareholder_snapshot` tables have no rows and are not migrated.
- Views are rebuilt as models: `int_interest_rates_curve_observation`, `latest_curve_point`, `us_japan_real_spread`, `usdjpy_monthly_spread` (interest rates); `int_company_fact_best`, `int_company_fact_history`, `company_profile`, `company_latest_financials`, `company_source_conflict`, `company_api_manifest` (company intelligence). Each keeps the PostgreSQL view's logic. The PostgreSQL schema constraints (identity, `UNIQUE NULLS NOT DISTINCT`, check constraints) are represented as `schema.yml` tests and singular tests in `tests/`.
- The PostgreSQL `company_intelligence` schema is not deleted or changed by this migration. Its database-platform ADR (`docs/adr/database-platform-boundaries.md` in the investor repo) still names PostgreSQL as the canonical store. Whether DuckDB seeds replace that store is an owner decision.

The source `THE_SHASHI` is marked `redistribution_allowed = false`; no migrated row references it. Raw document payloads hold structured metadata and extracted facts, not full article or document text.
