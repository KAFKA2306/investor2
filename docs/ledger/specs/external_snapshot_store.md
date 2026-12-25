# 外部データのスナップショット

同じ調査を再開するときは、APIやMCPを呼び直す前に台帳を開く。取得元とハッシュが残っていれば、保存したJSON・NDJSONから同じ入力を再現できる。

## 再利用

```bash
python scripts/snapshot_store.py latest --reuse-key jr_west/ureshito/eps-baseline
```

`reuse_key` は取得範囲を識別する固定キー。上の例は台帳にあるJR西日本のEPS基準値を返す。`observed_at` が目的に合えば `artifact_path` のファイルを読む。検索は保存済みの記録を読むだけで、外部への取得は行わない。

**過去の判断を再現する場合は、最新ではなく当時の記録を選ぶ。** `latest` は判断時点で絞れないので、[台帳](../../../data/input_ledger/snapshot_catalog.ndjson)から当時までに観測した入力を選ぶ。当時の記録がなければ未観測とする。

## 保存単位

1回に取得した結果は、次の分析でも一緒に使うデータセット単位で保存する。企業の関連会社一覧とEPS基準値のように、調査目的と更新条件が異なるものは分ける。

## 登録

取得した作業中にデータ本体を保存し、取得元・操作またはエンドポイント・取得範囲・取得日時・一次資料URLを添えて登録する。実測値、算定値、仮定は分ける。登録後の監査と再利用は、同じ保存ファイルを使う。

```bash
python scripts/snapshot_store.py register --help
```

登録に必要な引数は上のヘルプで確認する。登録済みの例は [JR西日本のEPS基準値](../../research/data/jr_west_ureshito_eps_baseline.json) と台帳の対応行を参照。登録済みのファイルをもう一度登録する必要はない。

登録時にSHA-256と件数を数え、`snapshot_id` を生成する。再取得したら、古い行を残して新しい `observed_at` とハッシュの行を加える。

## 正準ファイル

| 何を探すか | 場所 |
| :--- | :--- |
| 取得元の定義と必須項目 | `data/input_ledger/source_registry.json` |
| 保存先・取得時点・ハッシュ | `data/input_ledger/snapshot_catalog.ndjson` |
| データ本体 | `data/**` または `docs/research/data/**` |
| 登録・検索・監査のCLI | `scripts/snapshot_store.py` |

## 監査

```bash
python scripts/snapshot_store.py audit
```

CIも同じコマンドを使う。本体の欠落、ハッシュ・件数の不一致、未登録・無効な取得元、取得元の厳格なエラー処理設定（fail-closed）や必須出典の不足、再計算した `snapshot_id` との不一致、同じ `reuse_key + observed_at` の重複で止まる。

## 供給元リポジトリの成果物（pinned repository artifact）

別リポジトリが版付きで公開する成果物を取り込むときは、専用の台帳を作らず、上記の正準カタログに同じ形式で登録する。

- 登録元: `data/input_ledger/source_registry.d/external_repository_artifact.json`（source `external_repository_artifact`、fail-closed）。
- `provenance.source_repository`（供給元リポジトリ）、`provenance.source_commit_sha`（完全な 40 桁の hex）、`provenance.source_path`（供給元内のファイル）、`provenance.query_or_scope`、`provenance.retrieved_at`（取得時刻）、`provenance.source_urls`（https のみ）を必須とする。
- ファイルは `artifact_path` と `artifact_sha256`、件数は `record_count`、スキーマ版は `schema_version` で固定する。`source_kind` は `api` を使う。
- 取得に失敗した場合は差分なしとして扱わない。commit が変わるまで既存の受理済みエントリを置き換えない。
- 対応表は `ontology/project.yaml` の `finance_map.external_import_contracts` に持ち、`task ontology:map:check` が登録内容と一致することを確認する。
- commit SHA の形式検査は現行の `snapshot_store` には未実装である。投入する取り込み実装が受理前に検査する。
- 現時点では実データを登録していない。投入は取り込み先の担当が元データの完了報告を受けてから行う。
