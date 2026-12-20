<a id="decision-ledger-contract"></a>
# 投資判断台帳の仕様

判断した時点の根拠と採点基準を固定し、結果は後から別の記録に足す。こうすると、何を根拠に決め、基準をどれだけ上回ったかを同じ条件で振り返れる。

| 記録 | 固定する内容 |
| --- | --- |
| `DecisionSnapshot` | 判断時点の研究資料。後から書き換えない |
| `HumanDecisionRecord` | 本人の操作（`buy \| add \| abstain`）、判断に使った40桁のスナップショットコミット、判断時までに固定した評価計画。内容の違う記録に同じ判断IDは使えない |
| `OutcomeEvaluationPlan` | 比較対象、取引費用、主要指標、下振れ指標、未確定への対応、対象の重複処理、集計の重み、必要な評価件数、判定基準。結果を観測する前に固定する |
| `DecisionReview` | 判断ID・スナップショットコミット・評価計画を引き継ぐ。結果の証拠は判断からレビューまでの期間に限る。差分は `primary_outcome - benchmark_outcome - transaction_cost` で照合する |

個別表と集計表は、この台帳から生成する。集計対象は実際の判断。未確定の結果も未確定のまま総件数に含め、合成データは除く。実際の判断が0件か、結果が出た件数が計画の下限を下回る場合は `INSUFFICIENT_EVIDENCE`。稼働率などの運用指標は別集計にし、投資成果（`investment_outcome`）には含めない。

## 確認する

台帳の確認：

```sh
bun test tests/decision_snapshot.test.ts tests/decision_ledger.test.ts
```

リポジトリ全体の確認：

```sh
task check
```
