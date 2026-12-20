# arXiv金融論文のメタデータ

**論文の候補集合を年ごとに保存し、選定・実装・実証は同じ版から始める。** 検索を毎回やり直すと候補が変わり、何をもとに選んだか再現できなくなる。候補集合は論文の重要度ランキングでも、戦略が有効だという証拠でもない。

## 取得する範囲

取得先は [arXiv API](https://export.arxiv.org/api/query)。`submittedDate` でUTCの暦年を固定し、1回の取得は最大2,000件、連続する呼び出しは3秒以上空ける。[APIの仕様](https://info.arxiv.org/help/api/user-manual.html)

対象は[arXivのQuantitative Finance分類](https://arxiv.org/category_taxonomy)の8区分（`q-fin.CP`、`q-fin.GN`、`q-fin.MF`、`q-fin.PM`、`q-fin.PR`、`q-fin.RM`、`q-fin.ST`、`q-fin.TR`）。`q-fin.EC` は `econ.GN` の別名なので、経済学の論文を探す場合は候補集合を別にする。

arXiv ID、題名、著者、要旨、公開・更新日時、分類、リンク、公表されている場合はDOIと掲載誌情報を保存する。[arXiv API利用規約](https://info.arxiv.org/help/api/tou.html)では書誌メタデータをCC0で扱える。論文本文とソースには各投稿のライセンスが適用されるため、PDFは既定で複製せずリンクを残す。

## 保存先

- **GitHub**：年別メタデータ、取得クエリ・取得日時・出典URL、スナップショット台帳とSHA-256、採否と理由、実装・テスト用データ・検証手順・結果の要約。Pages、CI、ChatGPTのGitHub接続が同じ版を読む。
- **Hugging Face Dataset**：Gitに置くには大きく、再配布できるデータだけ。GitHubの台帳にデータセットID、固定リビジョン、ファイルハッシュ、スキーマ、ライセンス・出典、使った実行を残す。
- **Google Drive**：人の作業用・非公開バックアップ用。検証の入力はスナップショット台帳か、版を固定した外部データから取る。

## Run

2021年分を取得して登録する。

```bash
python scripts/fetch_arxiv_finance_metadata.py \
  --year 2021 \
  --output docs/research/data/arxiv_qfin_2021.json \
  --register

python tests/test_fetch_arxiv_finance_metadata.py
python scripts/snapshot_store.py audit
```

保存した同じ範囲を探す。

```bash
python scripts/snapshot_store.py latest \
  --reuse-key arxiv/q-fin/2021/metadata
```

## 選定から実証へ

実装する論文は、公開コード・データによる再現性、引用・掲載先、投資仮説との直接の関係など、採用基準を選定記録に残してから決める。[2021年分の選定仕様](arxiv_qfin_selection_gate.md)の一次選定はメタデータだけで行う。実証では試行集合を固定し、選定と最終テストを分け、当時入手できた入力だけを使う。売買を伴う場合は摩擦コストを含め、結果は `PASS`、`FAIL`、`UNKNOWN` を区別する。
