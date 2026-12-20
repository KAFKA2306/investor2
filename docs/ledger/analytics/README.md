# 研究の結果をSparkとIcebergで横断する

仮説、取得時点のデータ、未使用期間での成績、比較条件をSQLで横断できます。正本はリポジトリのJSON・NDJSONです。Spark 4.1.3とIceberg 1.12.0で作る分析表は、正本から作り直せる一時的なコピーです。

| 元データ | Icebergの表（`research.evidence`） |
| --- | --- |
| [入力スナップショット台帳](../../../data/input_ledger/snapshot_catalog.ndjson) | `input_snapshots` |
| [仮説](../../../data/hypothesis_lab/hypotheses/) の `*.json` | `hypotheses` |
| [研究結果](../../research/results/) の `**/summary.json` | `oos_results` |
| [比較条件](../../../data/benchmarks/) の `*.json` | `benchmark_contracts` |

<a id="authority-boundary"></a>
## 何を揃えるか

[Dockerの構成](../../../compose.analytics.yaml)では、先にPython 3.12で正本のスナップショットを点検し、成功後だけSparkが読み込みます。欠損・改変・来歴不正、同じ取得時点のキーの重複、未受理のスナップショットがあれば止まります。

仮説・未使用期間の結果・比較条件は元のJSONとハッシュを、入力スナップショットは来歴のJSONを保持します。連結された旧形式の結果は1件1行に分け、判定の保存位置が違っても同じ列で読めるようにします。作成した表は読み戻し、行とキーの一致、全表のIcebergスナップショット情報を確かめます。

<a id="run"></a>
## 手元で再生成する

```bash
task analytics:check
```

`task analytics:check` は検証用です。終了時に分析表を入れた一時ボリュームも削除します。**生成した表を手元で使うなら、下の1行目だけを先に実行**し、使い終わってから2行目で片づけます。どちらもクラウドのストレージや有料APIは不要です。

```bash
docker compose -f compose.analytics.yaml run --rm spark
docker compose -f compose.analytics.yaml down -v
```

成功時の表示は `RESEARCH_PROJECTION_OK` です。
