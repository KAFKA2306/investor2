# Investor2 Agent Contract

Follow the current [Kafstyler common rules](https://github.com/KAFKA2306/kafstyler/blob/main/AGENTS.md) for shared work practices.

`AGENTS.md` is the repository-wide instruction source. Canonical task-specific skills live in `.agent/skills/`.

## Scope

This repository owns investment hypotheses, point-in-time evidence, out-of-sample validation, and decision records. Optimize decision quality and reproducibility rather than activity volume.

Use current primary data, exact source identity and timestamps, canonical repository state, and direct measurements. Do not infer unavailable values, dates, provenance, model results, or success.

For persisted external data, preserve the provenance fields required by the owning snapshot contract, including source, retrieval time, query/scope, primary URL, schema/version, record count, and hash.

## Research invariants

- A backtest alone is not acceptance evidence. Respect point-in-time data, untouched OOS evaluation, baseline, ablation, costs, reproducibility, and applicable portfolio metrics.
- A failed hypothesis is a valid result.
- Fail closed on missing acceptance-critical provenance, schema, or artifacts.
- Do not substitute mocks, dummy values, cached examples, or silent fallback for acceptance-critical production data.
- AI信用・半導体評価・機関投資家配分・GLDの研究は[5仮説の反証契約](docs/ledger/research/ai-capital-capacity-20261121.md)を使用する。ニュースを実証結果にせず、原データとOOSで判定する。

## 短期の市場判断の準拠資料

長期の企業価値とは別に、1・5・10・20営業日の絶対収益と対市場超過収益を評価する。短期の原典は以下を用いる。

- [Wyckoff Method](https://www.wyckoffanalytics.com/wyckoff-method/)：市場に対する相対強度、高値・安値、抵抗線、出来高を観測し、先行反転の仮説を作る。教科書的な形状は予測力の証明ではない。
- [Lo・Mamaysky・Wang（2000）](https://www.nber.org/papers/w7613)：チャート形状を機械的に定義し、条件付き収益分布を無条件の分布と比較する。
- [Connolly・Stivers（2003）](https://ideas.repec.org/a/bla/jfinan/v58y2003i4p1521-1556.html)：週次の指数収益と異常売買回転率・銘柄間分散の関係。後続週の観測による事後分類を予測に使わない。
- [Medhat・Schmeling（2022）](https://doi.org/10.1093/rfs/hhab055)・[Short-term reversals, short-term momentum, and news-driven trading activity（2021）](https://doi.org/10.1016/j.jbankfin.2021.106068)：個別株の前月収益と回転率・情報到来により継続と反転を識別する仮説。ETFの出来高や日次予測への移植は独立に検証する。
- [Nagel（2012）](https://doi.org/10.1093/rfs/hhs066)・[Jegadeeshほか（2025）](https://doi.org/10.1093/rfs/hhaf057)：流動性供給とVIX、情報・ノイズ取引、短期反転から長期モメンタムへの移行を検証する。
- [Hong・Torous・Valkanov（2007）](https://doi.org/10.1016/j.jfineco.2005.09.010)・[Tse（2015）](https://doi.org/10.1016/j.jempfin.2015.10.003)：業種の月次先行性と追試を対で扱う。予測力の弱さ・逆方向の予測を検証し、日次への一般化を仮定しない。
- [Sullivan・Timmermann・White（1999）](https://doi.org/10.1111/0022-1082.00163)：多数のルールからの事後選択による偏りを補正する。

判定契約：

- 観測：同一市場・同一時点・同一通貨の調整済み価格から対市場相対株価、期間別超過収益、直近の高値・安値を計算する。市場の安値更新と対象の安値切り上げ、戻り高値の突破は別の事象とする。窓幅とピボットの確定時点は事前固定する。日中観測と確定終値、価格・総収益、出来高・回転率・実際の資金フローを区別する。
- 仮説：相対強度の改善が絶対上昇に先行するか、押し目が継続か反転かを区別する。異常回転率・公表済みニュース・VIX・市場の騰落分布は独立した説明変数とし、価格差から資金流入や投資家の意図を断定しない。
- 検証：時系列順に学習・選択・未使用評価を分け、判定時点の情報だけで次の取引可能時点から評価する。重複する将来収益窓の依存性、複数ルールの探索、取引費用、為替、国内投信の約定・公表時差を扱う。無条件保有・単純モメンタム・単純反転を同条件の基準とし、各要素の除去比較を行う。
- 判定：事前指定した主評価期間の費用控除後超過収益、絶対収益、勝率、標本数、信頼区間、最大逆行・順行幅を評価する。基準を上回る再現可能な期間外の証拠がない仮説を確定シグナルとしない。支持・棄却・判定不能と理由を既存の判断台帳に残す。
- 責務：指数・ETF価格と派生指標は [etf](https://github.com/KAFKA2306/etf/blob/main/AGENTS.md) の版付き成果物、マクロ系列は [econalert](https://github.com/KAFKA2306/econalert) を参照する。投資仮説・採否・判断履歴は本リポジトリを正本とする。長期の期待資産額と短期の価格予測を混ぜず、売買執行を自動化しない。

## Canonical execution

Reuse the existing `Taskfile.yml` surface and canonical ledger/pipeline/config.

## Release boundary

Repository checks prove only the exact revision they executed. Dataset, model, dashboard, or public release requires direct verification of the actual merged artifact or surface. CI success does not prove deployment, and merge does not prove release.
