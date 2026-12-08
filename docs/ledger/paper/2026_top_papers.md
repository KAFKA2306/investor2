<a id="2026年トップ論文--paper-family-frontier-comparison"></a>
# 2026年の投資AI研究｜AAARTSと何を比べるか

2026年8月24日に選んだ9研究について、比較対象と測る成績を定める。[Issue #194](https://github.com/KAFKA2306/investor2/issues/194) に従い、論文の公表値は研究の特徴を知るために使い、勝敗は同じ条件の直接比較で決める。以下は調査時の比較計画。比較の現状は[全研究の比較表](benchmark_comparison.md)に集約する。

<a id="frontier-matrix"></a>
<a id="一次情報"></a>
## 研究ごとの比較

| 研究・公開時期 | 何を比べるか | 主な評価 |
| --- | --- | --- |
| [AlphaCrafter](AlphaCrafter.md)（[arXiv 2026年5月](https://arxiv.org/abs/2605.05580)） | ファクター発見、選別、銘柄横断の取引をつなぐ。AAARTSと再現実装を同じJ-Quants日本株256銘柄で比較する。 | 費用控除後の期間外Sharpe、リターン、ドローダウン、エクスポージャー |
| [AlphaAgentEvo](AlphaAgentEvo.md)（[ICLR 2026](https://iclr.cc/virtual/2026/poster/10007685)） | 探索履歴を使って学習・探索を続ける方式を、AAARTSの既存方式に加える前後で比べる。 | 完全に未使用の期間に残る候補と、その費用控除後成績 |
| [AlphaSchema](AlphaSchema.md)（[arXiv 2026年7月](https://arxiv.org/abs/2607.26642)） | 数式より先に取引の意味を表現する。同じ生成予算で意味の網羅性、重複率、有効なファクターの割合を比べる。 | 未使用期間で残る候補の質 |
| [AlphaForgeBench](AlphaForgeBench.md)（[arXiv 2026年2月](https://arxiv.org/abs/2602.18481)） | LLMに取引させるのでなく、実行可能なファクターを作らせる。同じ課題・プロンプトで複数回実行する。 | 実行可能率、成果物の再現性、試行間のばらつき、期間外成績 |
| [QuantCode-Bench](quantcode_bench.md)（[arXiv 2026年4月](https://arxiv.org/abs/2604.15151)） | 生成した取引コードを動かし、構文、実行、取引、仕様との一致を見る。 | コードの実行率と仕様適合率。投資成績は別に評価 |
| <a id="4-finsaber"></a>[FINSABER](finsaber_long_run.md)（[KDD 2026 Datasets & Benchmarks口頭発表、初版2025年](https://arxiv.org/abs/2505.07078)） | 約20年・100超の銘柄を扱う原著にならい、複数の市況で成績が保たれるかを比べる。 | 長期の費用控除後成績と市況別の偏り |
| [FinDeepForecast](findeepforecast.md)（[arXiv 2026年1月](https://arxiv.org/abs/2601.05039)） | 答えが出る前に予測し、予測時点・情報の版・期間・実績値をそろえる。 | 原著の予測課題での成績 |
| [FinanceHarness](FinanceHarness.md)（[arXiv 2026年7月、v2は8月](https://arxiv.org/abs/2607.27853)） | 同じ基盤モデルで調査の仕組みを比べる。公表前情報の混入、引用、出典も点検する。 | FinanceGymなど原著の採点と情報時点の整合 |
| <a id="6-timi"></a>[TiMi](TiMi.md)（[ICLR 2026](https://openreview.net/forum?id=ROEwZAxqyS)） | 戦略の開発と分足の執行を分ける。分足データ、取引費用、スリッページ、遅延、注文の扱いを固定して比べる。 | 費用控除後のリスク調整成績と執行・リスク条件 |

## 直接比較の優先順位

1. <a id="1-alphacrafter"></a>**AlphaCrafterから始める。** 原著はCSI 300とS&P 500を時系列で学習・検証・バックテスト・実運用に分けている。日足の銘柄横断評価を日本株に移し、銘柄、評価期間、費用、乱数シード、比較対象をそろえる。
2. <a id="2-alphaagentevo--alphaschema--alphaforgebench"></a>**探索3方式は同じ計算予算で比べる。** 生成数より、重複やデータ漏れを除いた有効候補、意味と生成経路の多様性、未使用期間で残った割合を見る。残った候補の費用控除後成績は中央値と最高値を出し、候補1件が残るまでの計算費用も比べる。
3. <a id="3-quantcode-bench"></a>**QuantCode-Benchはコードを比較する。** 実行・仕様適合を通った戦略だけ、別の投資評価に渡す。
4. **FINSABERとTiMiは比較条件の確定待ち。** 前者は20年規模の情報時点を再現できる履歴、後者は分足での執行条件が必要。
5. <a id="5-findeepforecast--financeharness"></a>**FinDeepForecastとFinanceHarnessは元の課題で比べる。** 実時間の予測や調査の質は、売買損益に換算しない。

## 既収録familyとの統合

[AlphaAgent](AlphaAgent.md)、[QuantaAlpha](quantaalpha.md)、[FactorMiner](FactorMiner.md)、[Cognitive Alpha](CogAlpha.md)、[FinMCP-Bench](finmcp_bench.md) は既存の記録を使う。各研究は代表手法、再現状態、直接比較、主指標、判定、根拠を[比較表](benchmark_comparison.md)にそろえる。

<a id="done-condition"></a>
## 判定を更新する条件

比較条件を事前に固定し、対象手法または代表実装をAAARTSと同条件で比べ、根拠を `main` に残す。判定には `BEAT`（勝ち）、`TIE`（同等）、`LOSE`（負け）、`BLOCKED`（比較未成立）を使う。
