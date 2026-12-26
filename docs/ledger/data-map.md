<!-- 生成物。手で編集しない。ontology/project.yaml の data_map を直し、`task ontology:map` で再生成する。 -->

# データの地図

投資 repo（investor2）で扱うデータ領域ごとの、場所、更新者、更新経路、定時、出典、再構築手順を示す。
各項目の正本は `ontology/project.yaml` の `data_map`。「不明」は未確認の項目で、確認するまで正本として扱わない。
スキーマの確認時点: 2026-12-27。時刻は cron の定時（UTC と JST）で、実際の最終実行時刻は含めない。

| 領域 | 場所 | 更新者 | 更新経路 | 定時（UTC / JST） | 上流 source | 再構築 |
| --- | --- | --- | --- | --- | --- | --- |
| FactSet Insight RSS | repo: `data/factset_insight` | `factset-insight.yml` | 定時、push（main）、dispatch。取得結果に変更があった時だけ commit する | 00:00 UTC（毎日） / 09:00 JST（毎日） | https://insight.factset.com/rss.xml | `gh workflow run factset-insight.yml` |
| U.S. Treasury yield curves | repo: `data/treasury_rates` | `treasury-rates.yml` | 定時、push（main）、dispatch。変更があった時だけ commit する | 22:17 UTC（毎日） / 07:17 JST（毎日） | home.treasury.gov の年次 par yield curve CSV（名目と実質） | `gh workflow run treasury-rates.yml` |
| ARK Big Ideas evidence | repo: `data/ark-big-ideas` | `ark-big-ideas-source-health.yml`、`ai-economics-source-health.yml` | 定時（平日）、push（main）、dispatch。main 上で commit する | 14:40 UTC（月〜金） / 23:40 JST（月〜金） | 不明（上流 ARK の URL は未確認。canonical_url は GitHub の KAFKA2306 配下に限る） | `gh workflow run ark-big-ideas-source-health.yml` |
| AI economics source health | repo: `data/ark-big-ideas/ai-economics-source.json` | `ai-economics-source-health.yml` | 定時（平日）、push（main）、dispatch。hash が変わった時だけ commit する | 21:37 UTC（月〜金） / 06:37 JST（火〜土） | 不明（finAnalist の canonical authority。公開 URL は未確認） | `gh workflow run ai-economics-source-health.yml` |
| ARK Big Ideas の公開 API | repo: `api/v1/ark-big-ideas` | `ark-big-ideas-source-health.yml`、`ai-economics-source-health.yml` | data/ark-big-ideas と同じ workflow が生成する | 14:40 UTC（月〜金） / 23:40 JST（月〜金） | data/ark-big-ideas と同じ（上流は不明） | `gh workflow run ark-big-ideas-source-health.yml` |
| 外部 snapshot の台帳（input ledger） | repo: `data/input_ledger` | `factset-insight.yml`、`treasury-rates.yml`、`ark-big-ideas-source-health.yml` | 上の各 workflow が scripts/snapshot_store.py で登録する。定時の独立 run はない | 定時なし | 登録された各 snapshot の出典（data/input_ledger/source_registry.json を参照） | `task data:snapshots:audit` |
| 外部 snapshot の月次アーカイブ | repo: `data/archives` | `factset-insight.yml`、`treasury-rates.yml`、`ark-big-ideas-source-health.yml` | 上の各 workflow が scripts/snapshot_archive.py で圧縮する | 定時なし | 上の各 snapshot の複製 | 不明 |
| 外部 snapshot の本体 | repo: `data/snapshots` | `factset-insight.yml`、`treasury-rates.yml`、`scripts/japan_equity_monitor.py` | 上の各 workflow と script が登録する | 定時なし | 各 snapshot の出典（data/input_ledger を参照） | 不明 |
| 市場データ（EDINET、GDELT、Alpha Vantage など） | repo: `data/market` | `scripts/fetch_edinet_filings.py`、`scripts/ingest_gdelt_news.py`、`scripts/verify_alpha_vantage.py`、`scripts/build_edinet_issuer_master.py` | script を手動で実行する。定時の workflow はない | 定時なし | EDINET、GDELT、Alpha Vantage（取得時点は不明） | 不明 |
| 市場データの snapshot | repo: `data/market_snapshots` | `input-ledger-integrity.yml` | 不明（書き込み元は未確認。workflow は検査のみ） | 定時なし | 不明 | 不明 |
| 仮説台帳（hypothesis lab） | repo: `data/hypothesis_lab` | `src/commands/hypothesis_lab_run.ts` | 手動の command で更新する。hypothesis-lab-integrity.yml が検査する | 定時なし | 研究の出力（各仮説の記録に従う） | 不明 |
| ベンチマーク | repo: `data/benchmarks` | 不明 | 書き込み元は未確認。src/io/frozen_split.py が読む | 定時なし | 不明 | 不明 |
| 研究の中間データ | repo: `data/research` | `scripts/verify_memenote_research.py` | 手動の script。書き込み元は一部のみ確認 | 定時なし | 不明 | 不明 |
| 家計消費の公開データ | repo: `data/wealth-consumption` | 不明 | 書き込み元は未確認。scripts/verify_wealth_pages_ui.py が参照する | 定時なし | 不明 | 不明 |
| BLS 労働生産性 | repo: `data/bls_labor_productivity` | 不明 | 書き込み元は未確認 | 定時なし | U.S. Bureau of Labor Statistics（docs/ledger/data-sources/bls-labor-productivity.md を参照） | 不明 |
| 公開 API の portfolio（fx overlay） | repo: `api/v1/portfolio` | 不明 | 書き込み元は未確認 | 定時なし | 不明 | 不明 |
| dbt の seed（CSV） | repo: `dbt/investor2/seeds` | manual | PR で commit する | 定時なし | seed ごとに異なる（不明。項目別に確認が必要） | `task analytics:dbt` |
| 金利 database（seed と 002 loader） | repo: `db/interest_rates` | manual | PR で commit する。sql-and-script-check.yml が検査する | 定時なし | US Treasury、MOF、JSDA、BOJ、DERIVED_OFFICIAL（db/interest_rates/seeds/sources.csv を参照） | `compose.interest-rates.yaml で PostgreSQL を起動し、db/interest_rates/002_load_seed.sh を実行する` |
| 企業情報の database（schema と migration） | repo: `db/company_intelligence` | manual | PR で commit する。投入経路は不明 | 定時なし | 不明（投入元は未確認） | `compose.company-intelligence.yaml で起動し、001〜007 を順に適用する` |
| 企業情報の API service | repo: `services/company-intelligence` | `company-intelligence.yml` | CI は検査のみ。取り込みは手動の CLI。定時の取り込みはない | 定時なし | EDINET API（api.edinet-fsa.go.jp）と the-shashi.com API（第三者。利用条件は不明） | `services/company-intelligence/README.md の手順で起動する` |
| 財務マップ（生成物） | repo: `generated/finance-map` | `scripts/build_finance_map.py` | ontology/project.yaml から生成する | 定時なし | ontology/project.yaml の finance_map | `task ontology:map` |
| データの地図（生成物） | repo: `docs/ledger/data-map.md` | `scripts/build_data_map.py` | ontology/project.yaml の data_map から生成する | 定時なし | ontology/project.yaml の data_map | `task ontology:map` |
| 研究の結果（summary や manifest） | repo: `docs/research/results` | `scripts/alphazerobeta_empirical_run.py`、`scripts/verify_memenote_research.py` | 研究ごとの script を手動で実行する | 定時なし | 研究ごとに異なる（各 summary.json を参照） | 不明 |
| 日次チャートの生成物 | repo: `generated/trump-daily-chart` | `scripts/daily_trump_chart.py` | 手動の script。定時の workflow はない | 定時なし | 不明 | 不明 |
| Qiita Advent Calendar の記事一覧（ローカルのみ） | ローカルのみ（gitignore 済み） | `task analytics:advent-calendar` | 手動の task で同期する | 定時なし | Qiita Advent Calendar の公開 feed | `task analytics:advent-calendar` |
| Weekly Repository Research | repo: `.github/workflows/weekly-repo-research.yml` | `weekly-repo-research.yml` | 定時（土）と dispatch。出力先は不明 | 03:35 UTC（土曜） / 12:35 JST（土曜） | 不明（上流は未確認） | `gh workflow run weekly-repo-research.yml` |
| J-Quants の Hugging Face 公開 | Hugging Face dataset（外部） | `jquants-hf-publish.yml` | 定時（平日）、push、dispatch。authorization が無いと fail-closed で止まる | 11:00 UTC（月〜金） / 20:00 JST（月〜金） | J-Quants API（jquants-api-client） | `gh workflow run jquants-hf-publish.yml` |
| investor2 の Pages（evidence browser） | GitHub Pages（kafka2306.github.io/investor2） | `pages.yml` | push（main）、dispatch。定時はない | 定時なし | investor2 の commit 内容 | `gh workflow run pages.yml` |
| investor の Pages（dashboard、archive 済み） | GitHub Pages（kafka2306.github.io/investor、investor は 2026-12-27 に archive 済み） | manual | investor の pages-dashboard.yml（push と dispatch。定時はない） | 定時なし | investor の committed logs（logs/daily、logs/unified）。両 manifest は空の配列 | 不明 |
| オーナー保管の非公開データ | 非公開・オーナー保管 | 非公開 | 非公開 | 非公開 | 非公開 | 不明（オーナー確認） |

## 補足

- FactSet Insight RSS: 受理された snapshot は data/input_ledger に登録する
- 外部 snapshot の台帳（input ledger）: task は監査のみ。再取得は上の各 workflow を gh workflow run で起動する
- 市場データ（EDINET、GDELT、Alpha Vantage など）: input-ledger-integrity.yml が検査する
- Qiita Advent Calendar の記事一覧（ローカルのみ）: 内容は本 map に含めない
- J-Quants の Hugging Face 公開: 公開の実績は不明
