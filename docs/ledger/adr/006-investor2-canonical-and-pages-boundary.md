# ADR 006: investor2 を正本にし、investor を読み取り専用の保管先とし、Pages は investor に残す

- Status: Accepted（正本の境界）。2026-12-27 に investor の archive を実施（オーナー承認）。
- Date: 2026-12-27
- Related: Item 465（代替のない検査の移行）、PR #488 / #489 / #490 / #491 / #492、Issue #479、Issue #485

## Context

investor と investor2 で同じ検査とデータ更新が二重に動いていた。investor2 で既に同じ検査が走る分は investor の移行候補から外し、代替のない 5 件だけを移した。移行後も、正本の所在、Pages の所在、データ更新の所在を固定しておく必要がある。

## Decision

1. **investor2 を正本とする。** 新しい検査、データ更新、ADR は investor2 に置く。
2. **investor は読み取り専用の保管先とする。** archive は 2026-12-27 にオーナー承認のもとで実施した（公開範囲は public のまま）。本 ADR では可視性の変更と workflow の停止を行わない。
3. **Pages（investor の `Deploy Dashboard to GitHub Pages`）は investor に残す。** 理由: investor 側の workflow が公開 URL を検証し、結果を investor の issue #8 に記録する既存の証跡を持つため。Pages を移すと公開 URL と検証の連鎖が変わる。

## Migration record

| Gap | 内容 | PR | squash | main run（結果） |
| --- | --- | --- | --- | --- |
| 1 | DB platform contract（同一 DB 再適用、coexistence SQL） | #488 | 008332d | 51989191063（success） |
| 2 | Interest-rate DB（compose、002 loader、seed、900 smoke） | #489 | 7a32cfe | 51989595756（success） |
| 3 | Company intelligence（service、test、API smoke） | #490 | 42b32e6 | 51990835419（success） |
| 4 | Dashboard CI（install、copy check、build、headless render、artifact） | #491 | 5ef0832 | 51991757485（success） |
| 5 | Smoke（ts-agent typecheck、lint、test） | #492 | b1653a6 | 51992817417（success） |

- Gap 1 の 900 smoke は seed が必要なため #489 に入れた（#488 ではない）。
- Gap 3 の second apply は #488 の再適用 step が既に行うため、重複させていない。
- Gap 5 の `validate:runtime` は移していない。`UQTL_*_ROOT` 6 つがこの機器のディレクトリとして存在し、読み書きできるかを確認するもので、repo の静的検査ではないため。
- Gap 5 の CI では `UQTL_*_ROOT` を runner 内の空ディレクトリに向けている。既定の `/mnt/d` path は `src/config/default.yaml` に残ったままで、Issue #485 で扱う。

## Data areas

時刻は、cron の定時と、main 上の最終成功 run の時刻を示す。JST は UTC+9 で換算した。「不明」は本 ADR の作成時に検証できなかった項目。

| データ領域 | 更新者（workflow） | 更新経路 | 上流 source | 定時（UTC / JST） | 最終成功 run（UTC / JST、run ID） |
| --- | --- | --- | --- | --- | --- |
| FactSet Insight RSS | investor2 `factset-insight.yml`（Collect investment research RSS） | schedule（毎日）、push、dispatch。commit `data: refresh FactSet Insight RSS` | `https://insight.factset.com/rss.xml` | 00:00 UTC / 09:00 JST（毎日） | 2026-12-26T04:59:57Z / 2026-12-26 13:59:57 JST（51900005417） |
| U.S. Treasury yield curves | investor2 `treasury-rates.yml`（Collect U.S. Treasury yield curves） | schedule（毎日）、push、dispatch。commit `data: refresh U.S. Treasury yield curves` | home.treasury.gov の par yield / par real yield CSV | 22:17 UTC / 07:17 JST 翌日（毎日） | 2026-12-26T02:22:07Z / 2026-12-26 11:22:07 JST（51883355224） |
| AI economics source health | investor2 `ai-economics-source-health.yml` | schedule（平日）、push、dispatch。hash が変わった時だけ commit | 不明（finAnalist の canonical authority。公開 URL は未確認） | 21:37 UTC（月〜金）/ 06:37 JST（火〜土） | 2026-12-25T01:40:19Z / 2026-12-25 10:40:19 JST（51703396767） |
| ARK Big Ideas evidence | investor2 `ark-big-ideas-source-health.yml`（ARK Big Ideas evidence） | schedule（平日）、push、dispatch。commit `data: update ARK Big Ideas evidence` | 不明（上流 ARK の URL は未確認。canonical は GitHub 上の `KAFKA2306` 配下の URL で検査） | 14:40 UTC（月〜金）/ 23:40 JST（月〜金） | 2026-12-25T20:05:45Z / 2026-12-26 05:05:45 JST（51840897872） |
| J-Quants canonical sync、Hugging Face publish | investor2 `jquants-hf-publish.yml` | schedule（平日）、push、dispatch。publish は authorization が無いと fail-closed で止まる | J-Quants API（`jquants-api-client`）。publish 先は Hugging Face dataset | 11:00 UTC（月〜金）/ 20:00 JST（月〜金） | 2026-12-08T10:17:30Z / 2026-12-08 19:17:30 JST（48038165713）。publish の実績は不明 |
| Weekly Repository Research | investor2 `weekly-repo-research.yml` | schedule（土）、dispatch | 不明 | 03:35 UTC（土）/ 12:35 JST（土） | 2026-12-26T10:32:48Z / 2026-12-26 19:32:48 JST（51935210783） |
| 金利 seed（`db/interest_rates/seeds`） | workflow なし。commit と PR merge で更新。investor 側の `interest-rate-db` は push と PR のみ | 手動 commit、PR merge | `sources.csv`: US Treasury、MOF、JSDA、BOJ、DERIVED_OFFICIAL | なし | 最終変更は 7a32cfe（2026-12-26T18:25:42Z / 2026-12-27 03:25:42 JST） |
| Company intelligence | investor2 `company-intelligence.yml`。定時の取り込みは無し | PR、dispatch | EDINET API（`api.edinet-fsa.go.jp`）、the-shashi.com API（第三者。利用条件は不明） | なし | 最終変更は 42b32e6（2026-12-26T18:35:51Z / 2026-12-27 03:35:51 JST）。DB への投入者は不明 |
| 投資 dashboard の公開データ（investor `logs/daily`、`logs/unified`） | 不明 | 不明 | 不明 | 不明 | 不明 |
| investor Pages（`/investor/`） | investor `pages-dashboard.yml` | push（main、`ts-agent/src/dashboard/**` など）、dispatch。定時なし | checkout 上の `logs/daily/*.json` と `logs/unified/*.json`。定時の外部取得なし | なし | 2026-11-01T12:09:27Z / 2026-11-01 21:09:27 JST（41305115367） |
| investor2 Pages（evidence browser） | investor2 `pages.yml` | push（main、`pages/**` など）、dispatch。定時なし | investor2 の commit 内容 | なし | 2026-12-25T10:32:36Z / 2026-12-25 19:32:36 JST（51771080358） |

## Pages check

- investor `pages-dashboard.yml`（Deploy Dashboard to GitHub Pages）の trigger は `push`（main、paths: `ts-agent/src/dashboard/**` と workflow 自身）と `workflow_dispatch`。**定時実行（schedule）は無い。**
- データ元は checkout 上の `logs/daily/*.json` と `logs/unified/*.json`。build 時に dashboard の `dist` へコピーする。定時の外部 fetch は無い。
- 公開確認: deploy 後に `AAARTS Research Console` の title を確認し、investor の issue #8 に `pages-public-verification` の comment を更新する。最終更新は 2026-11-01T12:09:51Z（21:09:51 JST）。
- **未決（オーナー確認）:** investor2 にも `pages.yml`（Build and deploy modular evidence browser）があり、main への push ごとに別の Pages site（investor2）を deploy する。Pages の正本が investor にあることと、investor2 側の Pages をどう扱うかは、この ADR では決めていない。

## Consequences

- 新しい検査、データ更新、ADR は investor2 に置く。investor 側で新規に追加しない。
- investor 側の active workflow は次の 6 件。移行済みの 5 件（interest-rate-db、company-intelligence、database-platform-contract、dashboard-ci、smoke）は、停止の判断を待つ。Pages の `pages-dashboard` は残す。
- investor 側の定時実行は無い（`weekly-repo-research` と `gemini-scheduled-triage` は disabled）。
- 不明な項目（上表の「不明」）は、確認するまで正本として扱わない。
