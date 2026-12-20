# キオクシアの財務をEDINET DBの共有データで照合する

**一次資料は金融庁EDINET、数値の照合には半導体リポジトリの共有データを使う。** `investor2` がEDINET DBに取りに行く必要はありません。

| 使い道 | 取得先 |
| --- | --- |
| 提出時点の開示・XBRLを保存する | [金融庁 EDINET API v2](https://disclosure2.edinet-fsa.go.jp/)。既存の `src/io/sync_edinet.ts` を使う |
| キオクシア（`E35948`）の年次財務を照合する | [investor2向けの共有JSON](https://github.com/KAFKA2306/semiconductor-earnings-model/blob/main/data/edinetdb_projections/KAFKA2306__investor2/investor2-kioxia-financials.json) |

半導体リポジトリが取得を担当し、照合に必要な項目だけを共有します。共有JSONが使えない場合は照合を保留します。生の全応答やAPIキーを保持したり、公開用に元のデータを丸ごと複製したりしません。

## 取得回数が増えない仕組み

取得担当は、HTTPメソッド・パス・引数が同じ要求を `request_fingerprint` でまとめます。初期計画の3要求は、トヨタ・キオクシアの企業情報をまとめて1回、年次財務を各1回。半導体リポジトリと同じ取得済みデータを使うので、`investor2` を加えても3回のままです。

## 照合に使える条件

| 確認する項目 | 期待値 |
| --- | --- |
| スキーマ | `edinetdb.consumer-projection.v1` |
| 利用先 | `KAFKA2306/investor2` |
| 提供元・出典表示 | `EDINET DB`、`Powered by EDINET DB` |
| 取得の識別と来歴 | `request_fingerprint`、提供元の応答と共有JSONの転送時のSHA-256、取得時刻 `fetched_at` |

モデルの推計や投資判断は、提出資料とも照合用データとも別に扱います。[EDINET DB API仕様](https://edinetdb.jp/docs/api) · [MCPガイド](https://edinetdb.jp/docs/mcp-guide) · [利用条件](https://edinetdb.jp/legal/terms)
