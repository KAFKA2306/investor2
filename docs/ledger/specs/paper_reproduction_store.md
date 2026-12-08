# 論文の再現に使ったデータと結果を残す

**後から同じ版・入力・手順で研究を再開できるようにする。** GitHubには索引と来歴、大きい成果物はHugging Face Storage Bucketに置く。バケットだけでは過去の内容を固定できないため、採用したファイルのSHA-256と来歴はGitHubに残す。

<a id="役割分離"></a>
<a id="github"></a>
<a id="hugging-face-storage-bucket"></a>
## 何をどこに置くか

| 場所 | 保存するもの |
| --- | --- |
| GitHub | 書誌・一次URL、主張と実装対象、公開コード・データの取得状況、来歴とハッシュ、実装コミット、判定、Pages向け公開目録 |
| Hugging Face | 再配布できる取得原本・コード・データ、整形済み入力、特徴量、モデル、予測、取引・ポートフォリオの記録、評価結果 |

論文PDFや大きな計算結果は原則Gitに置かない。再配布権を確認できないデータはバケットに入れず、元URL・入手手順・ハッシュと、必要に応じてローカル限定であることを索引に残す。

```text
hf://buckets/${HF_RESEARCH_BUCKET}/investor2/research/papers/{year}/{arxiv_id}/{sha256}/{filename}
```

<a id="2021-正準索引"></a>
## 取得したファイルを登録する

[2021年の再現索引](../../research/2021_arxiv_finance_registry.json)を先に開く。同じ取得元の版・SHA-256の記録があれば再利用する。`materialized_artifacts` には、実際に保存したファイルだけ追記する。

```json
{
  "paper_id": "pigorsch_schaefer_2112_04755",
  "kind": "public_data",
  "filename": "us_stock_panel.parquet",
  "sha256": "...",
  "bytes": 123,
  "observed_at": "2026-08-13T18:00:00+09:00",
  "source_url": "https://...",
  "source_revision": "...",
  "license": "...",
  "hf_uri": "hf://buckets/.../2112.04755/<sha256>/us_stock_panel.parquet"
}
```

<a id="状態機械"></a>
<a id="chatgpt--agent-の標準手順"></a>
## どこまで再現したか

前の段階の根拠が揃ったものだけ先へ進める。

| 状態 | 進める条件 |
| --- | --- |
| `INDEXED` | arXivの書誌と出典を確定 |
| `SOURCE_DISCOVERED` | 公開コード・データの一次URLと利用条件を確定 |
| `MATERIALIZED` | 再配布可能なファイルをバケットに保存し、GitHubにSHA-256と来歴を記録 |
| `METHOD_IMPLEMENTED` | 論文の方法を実装し、計算の契約を確認 |
| `EMPIRICALLY_TESTED` | 元論文に十分近いデータ・期間分割・比較対象で実行 |
| `VERIFIED` / `NOT_CONFIRMED` | 事前に決めた条件を満たした／実行したが満たさなかった |

<a id="ci"></a>
CIは、arXiv ID・一次URL・初回投稿年、論文IDの一意性、方法の実装と既存テスト、実証前に判定を付けていないこと、SHA-256の64桁・パスとの対応・来歴の必須項目を監査する。Pagesには公開できる要約目録だけを渡し、内部目録やバケットをブラウザから直接読ませない。
