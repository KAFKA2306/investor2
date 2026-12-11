<a id="canonical-investment-flow"></a>
# 投資判断を、判断当時の証拠から追う

結果を知る前に仮説・評価条件・判断材料を固定する。結果が出たら元の記録を変えず、レビューを足す。これで「当時の情報で何を判断できたか」を再現できる。[Issue #31](https://github.com/KAFKA2306/investor2/issues/31)

<a id="source-of-truth"></a>
## 各工程の正本

| 工程 | 保存先と記録 |
| --- | --- |
| 一次資料・版を固定した外部データを受け入れる | `data/input_ledger/`：採否、監査結果、来歴 |
| 仮説を登録し、調べる | `data/hypothesis_lab/`：`hypotheses/` は事前登録、`captures/` は時点を固定した取得結果、`deep_dives/` は絞り込み後の実体・価格圧力・イベントの証拠 |
| 当時のデータで仮説を評価する | `data/benchmarks/*_frozen_split.json` と対応するマニフェスト。未使用期間での評価（OOS）・要素を外した比較・再現可能な証拠は既存の hypothesis / run / evidence の定義に従う |
| 研究結果を読む | `docs/` と公開の [Evidence & Evolution Dashboard](https://kafka2306.github.io/investor2/)。監査済みの証拠から再生成する |
| 判断材料を固定し、後で振り返る | `data/decision_ledger/snapshots/` は判断前、`data/decision_ledger/reviews/` は結果判明後 |

公開用に同じ事実の正本を増やさない。取得できない値や未検証の値は、入力台帳の採否・監査または `unknown` で扱う。

<a id="hypothesis-generation-rule"></a>
## 仮説と反証条件を先に決める

観察や過去の判断から、測れる仮説を立てる。広く数値で絞り込み、想定した仕組みを裏づける証拠を調べて、候補に残すか決める。閾値・必要な特徴量・反証条件は結果を見る前に `hypothesis_id` に結びつける。結果を見て条件を変えるなら新しい版を作る。

MCPで取得した記録には、ツール名・引数・取得時刻・利用可能な情報の締切を付け、可能なら元のEDINET文書IDや出典URLに結ぶ。外部の定期研究が出した無関係な提案、固定の `Rank(CLOSE)`、模擬バックテストは正本の探索に混ぜない。[Hypothesis Lab](../research/hypothesis-lab.md)

<a id="human-decision-rule"></a>
## 買い・買い増しの判断材料を固定する

事業の実体、観測できる売り圧力、弱気の前提でも検討を続ける余地の3項目を判定する。売りフローだけでは追証や強制清算と判定しない。未観測・未証明は `unknown`。すべて `pass` の場合だけ [判断前の記録（Decision Snapshot）](../decision-ledger/README.md#entry--add-gate) の候補とし、注文は本人が判断する。

<a id="three-kpis"></a>
## 研究基盤の成果を測る

- **更新成功率（update success）**：正本への入力更新のうち監査が `PASS` になった割合。
- **鮮度（freshness）**：判断に使う正本のデータ時点と公開物の生成時刻。
- **判断に使える証拠（usable evidence outputs）**：固定した未使用期間、出典、再現条件を満たす成果物の数。

<a id="non-goals"></a>
測れないものは未計測とする。ワークフロー・図・コピーの数は成果に数えず、利用経路が一つなら新しい抽象層を増やさない。

## 実行する検証

- 開発時：`task check`。Bunの判断系テストと、外部入力・Pages生成の重点Pythonテストを実行する。
- 入力台帳：`python scripts/audit_input_ledger.py` と `python scripts/snapshot_store.py audit`。改ざん、出典ID重複、schema不一致、未固定revisionは `tests/test_snapshot_store.py` の反例で検査する。
- 仮説・判断の実行入口：[Hypothesis Labの実行手順](../research/hypothesis-lab.md#実行)。
- 公開結果：`.github/workflows/pages.yml` と `.github/workflows/live-pages-smoke.yml`。CIと公開サイトの操作結果をそれぞれ確認する。
