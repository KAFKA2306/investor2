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

The analytics:advent-calendar task retrieves the public Qiita Atom feed (default 2026/market-api) and refreshes `advent_calendar_articles` with every published calendar entry. The build reads the materialized feed at `data/research/advent_calendar/*.json`; if that feed has not been synced, `dbt build` fails closed on the missing input rather than building an empty table. It preserves the article URL, title, author, feed excerpt, source timestamps, feed scope, and hashes. Qiita marks externally hosted posts as External article; the task does not fetch or copy full article bodies.

This catalogue is separate from the validated-research and hypothesis tables. It records what was published but does not treat article claims as evidence, create signals, or change investment policy. The sync and DuckDB model run use no LLM or model API tokens.
