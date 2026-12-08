# arXiv金融論文を読む順番を決める

2021年に投稿された1,132件から、本文を先に確認する候補を選ぶ。ここで決まるのは読む順番で、論文の重要度や戦略の有効性ではない。

<a id="purpose"></a>
<a id="deterministic-inputs"></a>
## 入力を固定する

- [候補集合](../../research/data/arxiv_qfin_2021.json)：再利用キー `arxiv/q-fin/2021/metadata`、1,132件、SHA-256 `a1ebbbd25ae65b5bce391ccb8ded1a27fa7c013102581251cc1f6ee4e73a948c`。選定処理は `scripts/snapshot_store.py` でファイルを特定し、ハッシュを照合してから読む。
- [選定ルール](../../research/arxiv_qfin_selector_rules_v1.json)と既存の選定処理：必須項目、語句、閾値、重み、対象外の入力、版、同点時の順序を固定する。語句は大文字・小文字を区別せず境界で照合するため、`data` は `metadata` に一致しない。

ネット検索、引用数、後年の掲載・運用成績、LLM、乱数、実行時刻、再現台帳への登録有無は選定に使わない。この段階の `research_importance` は `UNASSESSED`。

<a id="decisions"></a>
<a id="output-contract"></a>
## 結果を読む

| 判定 | 次にすること |
| --- | --- |
| `SELECT` | 論文の本文・版を優先して確認する |
| `REVIEW` | 関連しそうだが、メタデータだけでは優先できない |
| `REJECT` | メタデータからは優先しない。必須項目の欠損も採用しない |

[選定結果](../../research/arxiv_qfin_2021_selection_manifest.json)には、論文ID・分類、重要度の状態、投資・手法・データ・PIT・OOS・取引コストに関する手掛かり、先読みの注意、実装コストの状態、判定・優先点・理由コード・該当語句を残す。選定処理の版、元データの識別子とSHA-256、ルールのSHA-256、判定別・分類別の件数、判定と先読みの定義を併記する。同じ入力とルールから同じ出力を作るため、実行日時は入れない。

<a id="time-semantics"></a>
<a id="relationship-to-the-reproduction-registry"></a>
<a id="promotion-boundary"></a>
## 選定から実証へ進む

メタデータの取得日は `2026-08-13T09:02:34Z`。題名・要旨・版情報には2021年の初回投稿後の変更が入り得る。当時の判断を再現するには、使う論文の版と、その版が公になった時刻を別に確定する。

`SELECT` の後は本文と版を読み、採用理由を示して[再現台帳](../../research/2021_arxiv_finance_registry.json)へ登録する。登録は別の判断で、自動では行わない。[既存の再現手順](paper_reproduction_store.md)に従い、当時入手できたデータを固定して実装・実証し、未使用期間と取引コストで確かめる。公開する主張（`#claims`）の対象になるのは、その後。

<a id="reproduction"></a>
## 同じ候補表を作る

```bash
python scripts/select_arxiv_qfin_papers.py \
  --reuse-key arxiv/q-fin/2021/metadata \
  --rules docs/research/arxiv_qfin_selector_rules_v1.json \
  --output docs/research/arxiv_qfin_2021_selection_manifest.json

python tests/test_arxiv_qfin_selection.py
python scripts/snapshot_store.py audit
```
