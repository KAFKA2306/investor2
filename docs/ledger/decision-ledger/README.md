<a id="decision-ledger"></a>
# 投資判断の台帳

結果を知る前に、投資判断に使った根拠を固定します。結果が出たら、当時の記録を残したまま振り返りを追記します。本人が実際に選んだ操作、比較対象、取引費用の記録方法は[台帳の仕様](../specs/decision_ledger.md)を参照してください。

<a id="why"></a>
<a id="structure"></a>
## 判断前と結果判明後

| 記録 | 保存先 |
| --- | --- |
| Decision Snapshot（判断前） | `data/decision_ledger/snapshots/` |
| Decision Review（結果判明後） | `data/decision_ledger/reviews/` |

訂正は新しい `decision_id` のSnapshotに記録し、元のSnapshotとGit履歴を残します。Reviewからは `decision_id` と `original_snapshot_commit` で当時の記録を参照します。

<a id="entry--add-gate"></a>
## 買い・買い増しを検討できる条件

[判定仕様](../../../src/decision/decision_snapshot.ts)では、次の3項目を別々に評価します。

| 項目 | 問い |
| --- | --- |
| `underlying_reality` | 事業の実体は悪化したか |
| `price_pressure_mechanism` | 実体悪化以外に、観測できる売り圧力はあるか |
| `weak_case_margin` | 弱気の前提でも投資を検討する余地はあるか |

判定は `pass / fail / unknown`。3項目すべてが `pass` で `eligible_for_human_review=true` になります。材料が欠けた項目は通過扱いにせず、売買の判断と執行は本人が行います。

<a id="point-in-time-rule"></a>
## その時点で使えた情報を残す

証拠は `information_cutoff` までに入手可能だったものに限ります。観測事実・計算値・モデル推計・予測・前提・仮説を分け、各項目に主張・証拠・反証条件・不明点を記録します。研究コミットと証拠ファイルを参照し、分析対象（`analysis_target`）と売買対象（`execution_target`）は必要に応じて分けます。

<a id="validate"></a>
## 判断前の記録を検証する

手元にSnapshotがある場合は、`<decision>` を `.json` を除いたファイル名に置き換えます。

```bash
bun src/commands/decision_check.ts data/decision_ledger/snapshots/<decision>.json
```

このコマンドが読むのは、指定した判断前の記録（Snapshot）1件です。形式不正や締切後の情報があれば終了コード1、`buy` / `add` で3項目が揃わなければ終了コード2です。本人の判断の記録、結果の追記、集計の更新、注文は行いません。

Snapshotが手元にない場合や、本人の判断から振り返り・集計までを確認したい場合は、[実データなしで動かせるテスト](../specs/decision_ledger.md#確認する)を使います。

<a id="privacy"></a>
公開台帳には、数量・口座残高・口座ID・APIキーを入れません。[設計の出発点となった実例](https://github.com/KAFKA2306/articles/blob/main/articles/why-i-could-buy-the-crash.md)
