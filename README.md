# AAARTS — 投資仮説を反証可能にする研究基盤

投資仮説を立て、何が起きたら棄却するかを先に決める研究基盤です。その判断時点で使えたデータだけで、比較対象・取引コスト・未使用期間での成績を確かめ、採否の根拠をたどれるようにします。

研究結果は[公開ダッシュボード](https://kafka2306.github.io/investor2/)、調査を始めるなら[仮説探索](docs/ledger/research/hypothesis-lab.md)、仕様を探すなら[文書台帳](docs/ledger/README.md)を開いてください。研究データと実行結果はそれぞれの正本に残します。

## 迷わず開く入口マップ

| 目的 | 最初に開く場所 | 実行コマンド |
| --- | --- | --- |
| 日次の仮説・鮮度・スナップショット確認 | `dbt/investor2/models/marts/`（`mart_human_daily_digest`, `mart_snapshot_freshness`, `mart_snapshot_coverage`） | `task analytics:dbt` |
| 仮説・判断履歴の正本 | `data/hypothesis_lab/` / [判断台帳](docs/ledger/decision-ledger/README.md) | `task run:newalphasearch` |
| 外部データの来歴・再利用確認 | `data/input_ledger/snapshot_catalog.ndjson` / [外部スナップショット](docs/ledger/specs/external_snapshot_store.md) | `task data:snapshots:audit` |
| 研究結果・論文再現の正本 | `docs/research/results/` / [文書台帳](docs/ledger/README.md) | `task research:catalog:validate` |
| 公開ダッシュボード確認 | `pages/` / `api/v1/` | `task dashboard:dev` |
| 品質ゲート（変更ファイル） | `Taskfile.yml` | `task check` |

```text
investor2/
├── dbt/investor2/   # 分析SQL正本（staging → intermediate → marts + tests）
├── data/            # 原本データ・スナップショット・入力台帳（snapshot_catalog.ndjson）
├── docs/ledger/     # 文書台帳（設計・仕様・ADR・判断記録の唯一の入口）
├── docs/research/   # 凍結済み研究結果・再現証拠（JSON/CSV）
├── src/             # TypeScript CLI / ダッシュボード / IO
├── scripts/         # Python 収集・検証・再現スクリプト
├── api/v1/ pages/   # 公開API・GitHub Pages 出力
└── Taskfile.yml     # すべての標準実行入口
```

[![Quality Gates](https://github.com/KAFKA2306/investor2/actions/workflows/quality.yml/badge.svg)](https://github.com/KAFKA2306/investor2/actions/workflows/quality.yml)
[![Validate and deploy dashboard](https://github.com/KAFKA2306/investor2/actions/workflows/pages.yml/badge.svg)](https://github.com/KAFKA2306/investor2/actions/workflows/pages.yml)
[![Verify deployed GitHub Pages](https://github.com/KAFKA2306/investor2/actions/workflows/live-pages-smoke.yml/badge.svg)](https://github.com/KAFKA2306/investor2/actions/workflows/live-pages-smoke.yml)

<!-- paper-family-frontier:start -->
## Paper-family frontier

**BEAT 0 / TIE 0 / LOSE 0 / BLOCKED 34**

全familyを同じcanonical registryから表示します。個別family専用のREADMEロジックは持ちません。直接head-to-headが未完了なら `BLOCKED` であり、CI成功や実装完了は勝利ではありません。

| Family | 強み | Benchmark | Representative | Head-to-head state | Verdict | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| [Adaptive BTC Multi-Agent Trading](docs/ledger/paper/adaptive_btc_multiagent.md) | verbal-feedback adaptive multi-agent Bitcoin trading | buy-and-hold and paper trading baselines | paper method | NOT_RUN | **BLOCKED** | [evidence](docs/ledger/paper/adaptive_btc_multiagent.md) |
| [AlphaAgent](docs/ledger/paper/AlphaAgent.md) | originality-regularized alpha discovery | untouched-OOS survivor quality under fixed compute | paper method | NOT_RUN | **BLOCKED** | [evidence](docs/ledger/paper/AlphaAgent.md) |
| [AlphaAgentEvo](docs/ledger/paper/AlphaAgentEvo.md) | self-evolving agentic reinforcement learning for alpha mining | untouched-OOS survivor quality under fixed compute | paper method | NOT_RUN | **BLOCKED** | [evidence](docs/ledger/paper/AlphaAgentEvo.md) |
| [AlphaCrafter](docs/ledger/paper/AlphaCrafter.md) | full-stack factor discovery, screening, and cross-sectional execution | paper cross-sectional backtest/live evaluation; repository head-to-head uses shared J-Quants 256 PIT contract | deterministic public-policy representative pinned to arXiv v2 / upstream commit c6dbc1b | RUNNING | **BLOCKED** | [evidence](docs/research/contracts/alphacrafter_jquants_256.json) |
| [AlphaEvolve](docs/ledger/paper/AlphaEvolve.md) | evolutionary code discovery with executable evaluation | task-native executable objective improvement under fixed evaluator | paper method | NOT_RUN | **BLOCKED** | [evidence](docs/ledger/paper/AlphaEvolve.md) |
| [AlphaForgeBench](docs/ledger/paper/AlphaForgeBench.md) | reproducible executable factor research by LLM agents | reproducible valid-strategy rate plus downstream OOS | paper benchmark | NOT_RUN | **BLOCKED** | [evidence](docs/ledger/paper/AlphaForgeBench.md) |
| [AlphaPROBE](docs/ledger/paper/AlphaPROBE.md) | principled retrieval and lineage-aware graph evolution | untouched-OOS survivor quality and compute per survivor | paper method | NOT_RUN | **BLOCKED** | [evidence](docs/ledger/paper/AlphaPROBE.md) |
| [AlphaSchema](docs/ledger/paper/AlphaSchema.md) | structured trading-semantics search | surviving untouched-OOS candidate quality | paper method | NOT_RUN | **BLOCKED** | [evidence](docs/ledger/paper/AlphaSchema.md) |
| [AlphaSharpe](docs/ledger/paper/AlphaSharpe.md) | evolved risk-adjusted metrics that select robust strategies | future-OOS quality of selected strategies | paper method | NOT_RUN | **BLOCKED** | [evidence](docs/ledger/paper/AlphaSharpe.md) |
| [CAMEF / CausalAlpha](docs/ledger/paper/causalalpha.md) | causal-augmented multimodal event-driven financial forecasting | paper-native forecasting metric on frozen split | paper method | NOT_RUN | **BLOCKED** | [evidence](docs/ledger/paper/causalalpha.md) |
| [CogAlpha](docs/ledger/paper/CogAlpha.md) | LLM-driven code-based alpha evolution | paper alpha-mining baselines | paper method | NOT_RUN | **BLOCKED** | [evidence](docs/ledger/paper/CogAlpha.md) |
| [CryptoTrade](docs/ledger/paper/cryptotrade.md) | reflective on-chain/off-chain zero-shot cryptocurrency trading | traditional trading strategies and time-series baselines | paper method | NOT_RUN | **BLOCKED** | [evidence](docs/ledger/paper/cryptotrade.md) |
| [Deep Hedging with Reinforcement Learning](docs/ledger/paper/deephedging.md) | cost-aware dynamic hedging of equity-index option exposure | no-hedge, momentum, volatility-targeting, long-SPY comparators | paper method | NOT_RUN | **BLOCKED** | [evidence](docs/ledger/paper/deephedging.md) |
| [EDINET-Bench](docs/ledger/paper/edinet_bench.md) | Japanese filing NLP benchmark for fraud, earnings forecast, and industry prediction | Fraud Detection, Earnings Forecast, Industry Prediction | official summary-only logistic baseline pinned to SakanaAI/EDINET-Bench commit 797fbb5 and dataset revision cf0bc74 | NOT_RUN | **BLOCKED** | [evidence](docs/research/results/edinet_bench_logistic/summary.json) |
| [FactorMiner](docs/ledger/paper/FactorMiner.md) | symbolic failure memory and self-evolving alpha discovery | untouched-OOS survivor quality and compute per survivor | paper method | NOT_RUN | **BLOCKED** | [evidence](docs/ledger/paper/FactorMiner.md) |
| [FinanceHarness](docs/ledger/paper/FinanceHarness.md) | finance-specific PIT research harness separated from the model | native rubric score with PIT/provenance hard gates | paper benchmark | NOT_RUN | **BLOCKED** | [evidence](docs/ledger/paper/FinanceHarness.md) |
| [Financial Statement Analysis with Large Language Models](docs/ledger/paper/fsa_gpt4.md) | LLM forecasting from anonymized financial statements | paper-native earnings-direction accuracy/F1 on frozen split | paper GPT-4 protocol | NOT_RUN | **BLOCKED** | [evidence](docs/ledger/paper/fsa_gpt4.md) |
| [FinDeepForecast](docs/ledger/paper/findeepforecast.md) | live evaluation of unresolved financial forecasts | paper-native live forecasting metric | paper protocol | NOT_RUN | **BLOCKED** | [evidence](docs/ledger/paper/findeepforecast.md) |
| [FinGAIA](docs/ledger/paper/fingaia.md) | end-to-end real-world financial agent benchmark | FinGAIA task suite | paper benchmark | NOT_RUN | **BLOCKED** | [evidence](docs/ledger/paper/fingaia.md) |
| [FinMCP-Bench](docs/ledger/paper/finmcp_bench.md) | MCP-based real-world financial tool-use benchmark | FinMCP-Bench | paper benchmark | NOT_RUN | **BLOCKED** | [evidence](docs/ledger/paper/finmcp_bench.md) |
| [FINSABER](docs/ledger/paper/finsaber_long_run.md) | long-horizon multi-regime evaluation of LLM trading | long-horizon after-cost OOS performance plus regime diagnostics | paper benchmark | NOT_RUN | **BLOCKED** | [evidence](docs/ledger/paper/finsaber_long_run.md) |
| [FinSphere](docs/ledger/paper/FinSphere.md) | EDGAR-grounded autonomous financial analysis | paper-native financial analysis benchmark | paper method | NOT_RUN | **BLOCKED** | [evidence](docs/ledger/paper/FinSphere.md) |
| [LongFinanceQA](docs/ledger/paper/longfinanceqa.md) | supervised chain-of-thought for long-context financial document understanding | paper long-context understanding baselines | paper method | NOT_RUN | **BLOCKED** | [evidence](docs/ledger/paper/longfinanceqa.md) |
| [MCP Multi-Agent Systems Framework](docs/ledger/paper/mcp_mas_framework.md) | standardized context sharing and coordination for multi-agent systems | paper multi-agent evaluation methodology | paper method | NOT_RUN | **BLOCKED** | [evidence](docs/ledger/paper/mcp_mas_framework.md) |
| [MCPFM](docs/ledger/paper/mcpfm.md) | multi-scale network systemic-risk early warning with MCP-mediated agents | traditional systemic-risk measures | paper method | NOT_RUN | **BLOCKED** | [evidence](docs/ledger/paper/mcpfm.md) |
| [QuantaAlpha](docs/ledger/paper/quantaalpha.md) | multi-agent trajectory recombination for alpha evolution | untouched-OOS survivor quality under fixed compute | paper method | NOT_RUN | **BLOCKED** | [evidence](docs/ledger/paper/quantaalpha.md) |
| [QuantAgent](docs/ledger/paper/quantagent.md) | price-driven multi-agent LLM high-frequency trading | paper neural and rule-based HFT baselines | paper method | NOT_RUN | **BLOCKED** | [evidence](docs/ledger/paper/quantagent.md) |
| [QuantCode-Bench](docs/ledger/paper/quantcode_bench.md) | executable semantic evaluation of generated trading code | executable and semantic pass rate | paper benchmark | NOT_RUN | **BLOCKED** | [evidence](docs/ledger/paper/quantcode_bench.md) |
| [QuantMCP](docs/ledger/paper/quantmcp.md) | verifiable financial data/tool grounding through MCP | paper tool-grounding baseline | paper method | NOT_RUN | **BLOCKED** | [evidence](docs/ledger/paper/quantmcp.md) |
| [R&D-Agent-Quant](docs/ledger/paper/rd_agent_quant.md) | joint factor/model co-optimization in automated quantitative R&D | classical factor libraries and deep time-series models | paper method | NOT_RUN | **BLOCKED** | [evidence](docs/ledger/paper/rd_agent_quant.md) |
| [TiMi](docs/ledger/paper/TiMi.md) | minute-level strategy development and deployment separation | after-cost risk-adjusted return with execution/risk gates | paper method | NOT_RUN | **BLOCKED** | [evidence](docs/ledger/paper/TiMi.md) |
| [To Trade or Not to Trade](docs/ledger/paper/to_trade_or_not_to_trade.md) | agentic stochastic-model discovery for market-risk-informed trading | standard LLM-based trading agents | paper method | NOT_RUN | **BLOCKED** | [evidence](docs/ledger/paper/to_trade_or_not_to_trade.md) |
| [Trading-R1](docs/ledger/paper/trading_r1.md) | reinforcement-learned financial reasoning for risk-sensitive trading | open/proprietary instruction-following and reasoning models | paper method | NOT_RUN | **BLOCKED** | [evidence](docs/ledger/paper/trading_r1.md) |
| [When Agents Trade](docs/ledger/paper/when_agents_trade.md) | live multi-market benchmark for LLM trading agents | Agent Market Arena agent frameworks | paper benchmark | NOT_RUN | **BLOCKED** | [evidence](docs/ledger/paper/when_agents_trade.md) |

<!-- paper-family-frontier:end -->

## 仮説から投資判断まで

一次資料を使って反証条件を決め、当時のデータで仮説を評価する。判断前の根拠は Decision Snapshot、結果が出た後の振り返りは Decision Review に残す。[投資判断の流れ](docs/ledger/architecture/canonical-investment-flow.md)

## 手元で動かす

```bash
task setup              # 固定された依存関係と prek を導入
task check              # ファイルを変更せずに確認
task analytics:check    # 分析表を再生成できるか検証（終了時に削除）
task analytics:dbt      # 決定論的 dbt ファネルと DuckDB マートを検証
task run:newalphasearch # 固定した実データで仮説を検証
task dashboard:dev      # ローカルでダッシュボードを開く
```

実行入口は `Taskfile.yml` にまとめる。

### Spark / Iceberg analytical projection

保存版・仮説・未使用期間の成績・比較条件をSQLで比べるなら、[分析表を残す手順](docs/ledger/analytics/README.md#run)を使う。`task analytics:check` は再生成の検証用で、終了時に分析表を削除する。Spark が JSON/NDJSON から Iceberg の `research.evidence.*` を生成し、正本へは書き戻さない。

## 採用を判断する条件

- **評価前**：その時点で入手できた情報を使い、仮説・比較対象・棄却条件を先に決める。出典の版・取得条件・対象期間・単位・ハッシュを残す。
- **評価時**：未使用の期間（OOS）で、基準との比較、要素を外した比較、売買コスト込みの成績を確かめる。該当する戦略では、損益・シャープレシオ・最大下落率・ベータと相関・回転率とエクスポージャー・ベンチマークとの差・検証した資金規模も見る。
- **評価後**：棄却した仮説も残す。`candidate` や Decision Snapshot の対象になったことは、売買推奨を意味しない。

## 目的別の入口

| やりたいこと | 開く場所 |
| --- | --- |
| 研究結果を読む | [公開ダッシュボード](https://kafka2306.github.io/investor2/) |
| 仮説を探す | [仮説探索](docs/ledger/research/hypothesis-lab.md) |
| 入力から判断までの正本を探す | [投資判断の流れ](docs/ledger/architecture/canonical-investment-flow.md) |
| 判断時点の根拠を残す | [判断台帳](docs/ledger/decision-ledger/README.md) |
| 超過収益の候補を探す | [探索手順](docs/ledger/specs/alpha_discovery_runbook.md) |
| 未使用期間で判定する | [OOS判定の方針](docs/ledger/specs/time_tested_alpha_policy.md) |
| 外部データの取得時点を固定する | [外部スナップショット](docs/ledger/specs/external_snapshot_store.md) |
| リポジトリの作業規約を読む | [AGENTS.md](AGENTS.md) |

## EDINET-Bench

`industry_prediction` の公式公開版にはテスト用の分割がない。正式評価は `data/benchmarks/industry_prediction_frozen_split.json` でデータの版・Parquet の SHA-256・行数を固定し、開発用と評価用を決まった手順で分ける。出典や分割の定義が一致しなければ評価を止める。

## Ontology

- [Shared causal-evidence core](https://raw.githubusercontent.com/KAFKA2306/know/main/ontology/causal-evidence-core.yaml)
- [Project ontology manifest](ontology/project.yaml)
