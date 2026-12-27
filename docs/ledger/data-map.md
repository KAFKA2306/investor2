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
| econalert の BLS 公式ファイルの pinned アーカイブ | repo: `data/archives/econalert-bls` | `scripts/econalert_archive.py` | 手動の script（fetch --group bls）が GitHub API で読み、月次 JSONL と registry fragment を書く | 定時なし | KAFKA2306/econalert の data/official（BLS 24 ファイル。commit ae0ea9a56d0a9de9d90decbf7e03d3019520ba5a に固定） | `python scripts/econalert_archive.py fetch --group bls --sha ae0ea9a56d0a9de9d90decbf7e03d3019520ba5a（同じ pin でのみ再実行する。別 commit は新しい月の archive にする）` |
| EIA 電力データの pinned 月次アーカイブ | repo: `data/archives/electricity-eia` | `scripts/electricity_eia_archive.py` | 手動の script（fetch）が GitHub API で読み、各ファイルの retrieved_at（UTC）の年月で月次 JSONL と registry fragment を書く。別 commit の再取得は拒否する | 定時なし | KAFKA2306/Electricity の data/electricity/official（EIA の電力ファイル 131 件。commit 640757600f34b7e04c36549d38ee031cc06179f5 に固定） | `python scripts/electricity_eia_archive.py fetch --sha 640757600f34b7e04c36549d38ee031cc06179f5（同じ pin でのみ再実行する）` |
| econalert の FRED 流動性系列ファイルの pinned アーカイブ | repo: `data/archives/econalert-fred` | `scripts/econalert_archive.py` | 手動の script（fetch --group fred）が GitHub API で読み、月次 JSONL と registry fragment を書く | 定時なし | KAFKA2306/econalert の data/official/fred-liquidity（FRED 系列 26 ファイル。commit ae0ea9a56d0a9de9d90decbf7e03d3019520ba5a に固定） | `python scripts/econalert_archive.py fetch --group fred --sha ae0ea9a56d0a9de9d90decbf7e03d3019520ba5a（同じ pin でのみ再実行する。別 commit は新しい月の archive にする）` |
| econalert の米国企業利益分配の pinned アーカイブ | repo: `data/archives/econalert-us-profit-distribution` | `scripts/econalert_archive.py` | 手動の script（fetch --group us-profit-distribution）が GitHub API で読み、月次 JSONL と registry fragment を書く | 定時なし | KAFKA2306/econalert の data/official/us-profit-distribution-current（18 ファイル。BEA/FRED の利益系列と BLS の生産性系列を含む複合データ。commit ae0ea9a56d0a9de9d90decbf7e03d3019520ba5a に固定） | `python scripts/econalert_archive.py fetch --group us-profit-distribution --sha ae0ea9a56d0a9de9d90decbf7e03d3019520ba5a（同じ pin でのみ再実行する。別 commit は新しい月の archive にする）` |
| econalert の World Bank 世界 GDP 成長率の pinned アーカイブ | repo: `data/archives/econalert-world-bank` | `scripts/econalert_archive.py` | 手動の script（fetch --group world-bank）が GitHub API で読み、月次 JSONL と registry fragment を書く | 定時なし | KAFKA2306/econalert の data/official（World Bank WDI 2 ファイル。commit ae0ea9a56d0a9de9d90decbf7e03d3019520ba5a に固定） | `python scripts/econalert_archive.py fetch --group world-bank --sha ae0ea9a56d0a9de9d90decbf7e03d3019520ba5a（同じ pin でのみ再実行する。別 commit は新しい月の archive にする）` |
| IAEA PRIS の原子炉ファイルの pinned 月次アーカイブ | repo: `data/archives/uranium-pris` | `scripts/econalert_archive.py` | 手動の script（fetch --group pris）が GitHub API で読み、各ファイルの <YYYY-MM-DD> フォルダの年月で月次 JSONL と registry fragment を書く | 定時なし | KAFKA2306/uranium の data/official/pris-reactors（IAEA PRIS の原子炉ファイル 22 件。commit f5391db56d617a086744e69b92484c72a789336e に固定） | `python scripts/econalert_archive.py fetch --group pris --sha f5391db56d617a086744e69b92484c72a789336e（同じ pin でのみ再実行する）` |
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
| Qiita Advent Calendar の記事一覧（ローカルのみ） | ローカルのみ: `data/research/advent_calendar`（gitignore 済み。旧コピーは `<backup-root>` にある） | `task analytics:advent-calendar` | 手動の task で同期する | 定時なし | Qiita Advent Calendar の公開 feed | `task analytics:advent-calendar` |
| Weekly Repository Research | repo: `.github/workflows/weekly-repo-research.yml` | `weekly-repo-research.yml` | 定時（土）と dispatch。出力先は不明 | 03:35 UTC（土曜） / 12:35 JST（土曜） | 不明（上流は未確認） | `gh workflow run weekly-repo-research.yml` |
| J-Quants の Hugging Face 公開 | Hugging Face dataset（外部） | `jquants-hf-publish.yml` | 定時（平日）、push、dispatch。authorization が無いと fail-closed で止まる | 11:00 UTC（月〜金） / 20:00 JST（月〜金） | J-Quants API（jquants-api-client） | `gh workflow run jquants-hf-publish.yml` |
| investor2 の Pages（evidence browser） | GitHub Pages（kafka2306.github.io/investor2） | `pages.yml` | push（main）、dispatch。定時はない | 定時なし | investor2 の commit 内容 | `gh workflow run pages.yml` |
| investor の Pages（dashboard、archive 済み） | GitHub Pages（kafka2306.github.io/investor、investor は 2026-12-27 に archive 済み） | manual | investor の pages-dashboard.yml（push と dispatch。定時はない） | 定時なし | investor の committed logs（logs/daily、logs/unified）。両 manifest は空の配列 | 不明 |
| オーナー保管の非公開データ | 非公開・オーナー保管（非公開。オーナー管理。この repo の外） | 非公開 | 非公開 | 非公開 | 非公開 | 不明（オーナー確認） |
| 非公開の個人記録（保管領域） | 非公開・オーナー保管: `<private-store>`（`<finance-root>` 直下の非 git 領域（約 3.8 MB）。現状のまま保持（オーナー判断）。旧原本 3 系統（docs 系、個人記録系、dashboard 系）は docs 領域へ移し、SHA-256 で一致を確認済み。Item 444 で移した固有データも、フォルダごとの MANIFEST 付きでここにある。内容は記載しない） | 非公開 | 非公開 | 非公開 | 非公開 | 再構築不可（原本の保管） |
| 個人データ（非公開の地図で管理） | 非公開・オーナー保管（非公開。リポジトリの外で管理する。場所・名称・件数は本 map に載せない） | 非公開 | 非公開 | 非公開 | 非公開 | 非公開の地図の手順による（本 map には載せない） |
| 市場データのキャッシュ（SQLite） | ローカルのみ: `<finance-root>/logs/cache/marketdata.sqlite`（`<finance-root>` 直下、リポジトリ外・非 git。約 143 KB） | 不明 | 不明（書き込み元は未確認） | 定時なし | 不明 | 不明 |
| logs（finance 直下。ログファイルは無く、cache/ のみ） | ローカルのみ: `<finance-root>/logs`（リポジトリ外・非 git。約 151 KB） | 不明 | 不明 | 定時なし | 不明 | 不明 |
| expense（GitHub の KAFKA2306/expense、archived） | ローカルのみ: `<finance-root>/expense`（clone は削除済み（Item 440）。残るのは .venv/ の残骸（bin と lib64。Windows の Python リンクが壊れていて削除できなかった）。非 git。Orca の登録は非表示） | 不明 | ローカルの clone は削除済み。未 commit の変更とデータはリポジトリ外に退避済み（SHA-256 で検証） | 定時なし | 個人データ（家計の取引データ）。リポジトリ外の退避先にのみ存在し、内容は記載しない | `https://github.com/KAFKA2306/expense から clone する（既定ブランチは develop）。main（a3f6e60）は退避用の git bundle から取り出す。個人データは退避先から戻す` |
| mitsui-commodity-prediction-challenge（Kaggle の競技リポ、非 git） | ローカルのみ: `<finance-root>/mitsui-commodity-prediction-challenge`（clone は削除済み（Item 441）。残るのは .venv/（約 1.3 GB）。再取得の費用が大きいため意図して残す。非 git） | 不明 | ローカルの clone は削除済み。未 commit の変更と .claude/ はリポジトリ外に退避済み（SHA-256 で検証） | 定時なし | Kaggle の競技（処分表の記録による） | `KAFKA2306/mitsuikaggle（public）を clone し、HEAD db82900 に切り替える。uv sync は未確認。db82900 の直下に pyproject.toml と lockfile が無いため` |
| 退避原本（finance の外の退避先） | ローカルのみ: `<backup-root>`（どの repo の外にもある。worktree 退避（finance-dbt-host の feed JSON、無視ファイル一覧、SHA256SUMS）、2026-12-27 の snapshot 原本 3 件（SHA256SUMS 付き）、未 merge の tokenized 作業ブランチの退避（manifest 付き）、古い処分の控え、Item 440・441 の未 commit の変更（mitsui は .claude/ を含む）） | 不明 | 不明 | 定時なし | 各退避元（各フォルダの記録を参照） | `再構築不可（退避原本）` |
| EDINET-Bench データセット（cache/benchmarks） | ローカルのみ: `cache/benchmarks`（gitignore 済み（cache/）。約 113 MB） | `task bench:edinet:download` | 手動の task で取得する（Hugging Face の SakanaAI/EDINET-Bench）。読み手は src/io/edinet_bench.py と src/io/frozen_split.py | 定時なし | Hugging Face の SakanaAI/EDINET-Bench（dataset） | `task bench:edinet:download` |
| EDINET-Bench の評価リポジトリ（docs/bench） | ローカルのみ: `docs/bench`（gitignore 済み。約 669 MB。中に .venv を含む） | `task bench:edinet:clone` | 手動の task で clone する。task bench:sakana:run はこの中で動く | 定時なし | GitHub の SakanaAI/EDINET-Bench（git clone） | `task bench:edinet:clone` |
| dbt の成果物（DuckDB と artifacts） | ローカルのみ: `dbt/investor2/target`（gitignore 済み。target は約 6.7 MB、同じ層の dbt/investor2/logs は約 2.8 MB） | `task analytics:dbt` | task analytics:dbt で作る（CI の dbt-build も同じ task を実行する） | 定時なし | investor2 の dbt モデルと seeds（repo 内） | `task analytics:dbt` |
| Python の仮想環境（.venv） | ローカルのみ: `.venv`（gitignore 済み。約 445 MB） | manual | 手動（uv sync） | 定時なし | pyproject.toml と uv.lock（repo 内） | `uv sync --locked` |
| Node の依存（node_modules） | ローカルのみ: `node_modules`（gitignore 済み（repo 直下）） | manual | 手動（bun install） | 定時なし | bun.lock（repo 直下） | `bun install --frozen-lockfile` |
| ツールの作業状態（.serena、.claude、.pytest_cache） | ローカルのみ: `.serena、.claude、.pytest_cache`（gitignore 済み） | manual | ツールが作る | 定時なし | ツールの作業状態 | `ツールが再生成する` |
| ローカル設定（.env） | ローカルのみ: `.env`（gitignore 済み。存在のみ記録） | 非公開 | 非公開 | 非公開 | 非公開 | secret 値は再生成できない。失われた場合は、各サービスのコンソールで各キーを再発行し、ファイルを作り直す |

## 補足

- FactSet Insight RSS: 受理された snapshot は data/input_ledger に登録する
- 外部 snapshot の台帳（input ledger）: task は監査のみ。再取得は上の各 workflow を gh workflow run で起動する
- econalert の BLS 公式ファイルの pinned アーカイブ: 検査は python scripts/econalert_archive.py verify --group bls（input-ledger-integrity.yml と task test が実行）。dbt の stg_econalert__bls_archive が読む
- EIA 電力データの pinned 月次アーカイブ: 検査は python scripts/electricity_eia_archive.py verify（input-ledger-integrity.yml と task test が実行）。原典との照合は verify-source（network）。dbt の stg_electricity__eia_archive が読む。data/oil.csv と output/ は対象外
- econalert の FRED 流動性系列ファイルの pinned アーカイブ: 検査は python scripts/econalert_archive.py verify --group fred（--source で pin 先の全ファイルを再読込して照合）。dbt の stg_econalert__fred_archive が読む
- econalert の米国企業利益分配の pinned アーカイブ: 検査は python scripts/econalert_archive.py verify --group us-profit-distribution（--source で pin 先の全ファイルを再読込して照合）。dbt の stg_econalert__us_profit_distribution_archive が読む
- econalert の World Bank 世界 GDP 成長率の pinned アーカイブ: 検査は python scripts/econalert_archive.py verify --group world-bank（--source で pin 先の全ファイルを再読込して照合）。dbt の stg_econalert__world_bank_archive が読む
- IAEA PRIS の原子炉ファイルの pinned 月次アーカイブ: 検査は python scripts/econalert_archive.py verify --group pris（input-ledger-integrity.yml と task test が実行）。dbt の stg_uranium__pris_archive が読む。利用条件は確認していない（オーナー判断で取り込み）。uranium の data/official と api/v1 は変更しない
- 市場データ（EDINET、GDELT、Alpha Vantage など）: input-ledger-integrity.yml が検査する
- Qiita Advent Calendar の記事一覧（ローカルのみ）: 内容は本 map に含めない
- J-Quants の Hugging Face 公開: 公開の実績は不明
- 市場データのキャッシュ（SQLite）: 読み手は ts-agent/src/config/default.yaml（cacheMarketdataSqlite）と ts-agent/src/system/runtime_config.ts（marketdataSqlite）。writer は未発見。ts-agent/src/providers/cache_providers.ts の MarketdataDbCache は md_unified を読むだけで、作成や書込みの処理は無い。読み取りのみの検索（marketdata.sqlite、md_unified、UQTL_CACHE_ROOT、paths.cache）は、finance 直下の local repo 群と investor2 を対象に行った。cache root は環境変数 UQTL_CACHE_ROOT で変わり、プロセス環境では未設定（.env は読んでいない）。既定の paths.cache（ts-agent/src/config/default.yaml の絶対パス）はこの機に存在しないため、既定の解決先は `<finance-root>/logs/cache` ではない。この配置の経緯は未確認
- logs（finance 直下。ログファイルは無く、cache/ のみ）: 直下にログファイルは無く、ファイルは cache/marketdata.sqlite（143,360 バイト、最終更新 2026-02-23）だけ。ファイル名で検索した範囲（finance 直下の local repo 群と investor2 の ts-agent・scripts・.github・Taskfile.yml）では writer を見つけなかった。詳細は市場データのキャッシュの項
- expense（GitHub の KAFKA2306/expense、archived）: 処分は Item 440（Done）。GitHub の確認（2026-12-27）: 既定ブランチは develop のみで main は無い。リポジトリは archived、最終 push は 2026-08-08。main が消えた時期と理由は未確認。退避用の git bundle（リポジトリの外。git bundle verify で完全な履歴を確認）は refs/heads/main として a3f6e60 を含む。GitHub 側は復元しない（archived のため、変更にはオーナーの承認が必要）
- mitsui-commodity-prediction-challenge（Kaggle の競技リポ、非 git）: 処分は Item 441（Done）。HEAD db82900 は KAFKA2306/mitsuikaggle の履歴に含まれる（SHA の一致による対応付け。2026-12-27 確認）。同リポジトリの main の現在の head は 8c0620d。lockfile 名は db82900 の直下に無いため確認できなかった
- 退避原本（finance の外の退避先）: 各フォルダの SHA256SUMS で検証する。manifest の内容は本 map に載せない
- dbt の成果物（DuckDB と artifacts）: dbt/investor2/logs も同じ task で作られる。直接 dbt build を実行する場合も --exclude tag:advent_calendar を付ける（CI と同じ）
- Python の仮想環境（.venv）: analytics 系の task は UV_PROJECT_ENVIRONMENT=.venv/dbt を使う。既定の .venv の作成元は CI では確認していない
- Node の依存（node_modules）: 他の場所の依存は、その場所の lockfile で再構築する（bun.lock は bun、package-lock.json は npm）。作業時点で node_modules があるのは repo 直下のみ
