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

短期の判断は価格形成の原因、現在価格に織り込まれた期待、実行可能な費用控除後の期待収益、下落リスクから行う。実証されていない方向予測は採用しない。原典は次に絞る。

- [Campbell・A Variance Decomposition for Stock Returns（1991）](https://www.nber.org/papers/w3246)：予想外の株価変動を将来の配当期待と要求収益率の変化に分ける。実際の原因の識別は別途証拠を要する。
- [MacKinlay・Event Studies in Economics and Finance（1997）](https://ideas.repec.org/a/aea/jeclit/v35y1997i1p13-39.html)：公表時点を固定し、イベントの価格反応を事前推定した正常収益と比較する。
- [Nagel・Evaporating Liquidity（2012）](https://doi.org/10.1093/rfs/hhs066)：市場混乱時の流動性供給の対価と資金制約。VIXはリスク状態の観測に使い、上昇・下落の方向を単独で予測しない。
- [Frazzini・Israel・Moskowitz・Trading Costs of Asset Pricing Anomalies（2012）](https://www.aqr.com/Insights/Research/Working-Paper/Trading-Costs-of-Asset-Pricing-Anomalies)：実売買データから費用・市場インパクトを評価する。対象の短期反転戦略は合理的な規模で費用控除後の利益を維持できなかった。
- [Harvey・Liu・Zhu（2016）](https://doi.org/10.1093/rfs/hhv059)・[Sullivan・Timmermann・White（1999）](https://doi.org/10.1111/0022-1082.00163)：多数の候補からの事後選択を補正し、偶然の優位性を排除する。
- [Welch・Goyal（2008）](https://doi.org/10.1093/rfs/hhm014)・[Goyalほか（2024）](https://doi.org/10.1093/rfs/hhae044)：市場予測モデルを過去平均等の単純な基準と期間外で比較する。月次等の検証結果を日次の方向予測に流用しない。

判断契約：

- 価格形成：決算・業績予想・需要供給・政策・金利などの公表済みの変化を従来予想と比較し、将来利益・割引率・リスクへの影響を評価する。流動性・ポジションの説明には独立した観測を要する。
- 観測：同一時点の価格・総収益・対市場収益・変動率・流動性を記述する。相対収益は過去の成績であり、資金流入、先行反転、将来の超過収益の証明ではない。日中速報と確定終値を分離する。
- 採用：予測対象・期間・データ・費用・比較基準・棄却条件を評価前に固定し、取引可能時点からの費用控除後期待収益と下落リスクを評価する。学習・選択・未使用期間を時系列で分け、重複窓の依存性と多重検定を扱う。現実に購入できる指数商品で、保有継続・無条件基準を上回る経済的に有意な利益を独立期間で再現できた場合に限り採用する。証拠不足なら方向判断を保留する。
- 廃止：曜日・月・祝日などの経験則、裁量的なチャート形状、固定閾値のテクニカル売買、個別株のアノマリーをETFへ移植した規則は判断基準から除く。反証済みの仮説は既存判断履歴に残し、現行ルールに残さない。
- 責務：指数・ETF価格は [etf](https://github.com/KAFKA2306/etf/blob/main/AGENTS.md) の版付き成果物、マクロ系列は [econalert](https://github.com/KAFKA2306/econalert) を参照する。仮説・採否・判断履歴は本リポジトリを正本とする。長期の期待資産額と短期予測を区別し、売買執行を自動化しない。

## Canonical execution

Reuse the existing `Taskfile.yml` surface and canonical ledger/pipeline/config.

## Release boundary

Repository checks prove only the exact revision they executed. Dataset, model, dashboard, or public release requires direct verification of the actual merged artifact or surface. CI success does not prove deployment, and merge does not prove release.
