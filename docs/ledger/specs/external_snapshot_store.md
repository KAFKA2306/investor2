# 外部データのスナップショット

同じ調査を再開するときは、APIやMCPを呼び直す前に保存済みのデータを探す。取得結果をJSONまたはNDJSONで残し、取得条件とSHA-256を台帳に登録しておけば、後から同じ入力で分析できる。

## 再利用

```bash
python scripts/snapshot_store.py latest --reuse-key transport/japan-listed/50-financials
```

`reuse_key` は同じ取得範囲を探すための固定キー。`latest` はそのキーの最新の登録を返すので、現在の調査では `artifact_path` と `observed_at` が目的に合うものを使い、なければ取得し直す。

過去の判断を再現するなら、台帳から判断時点までの `observed_at` を選ぶ。その時点の記録がなければ未観測とし、現在取得したデータで埋めない。

## 保存単位

1回のAPI／MCP取得結果を、次の分析でも一緒に使うデータセット単位で保存する。たとえば、日本の陸運50社の比較は `transport_peer_50_financials`、JR西日本の関連会社は `jr_west_related_companies`（`jr_west/group/related-companies`）、同社のEPS基準値は `jr_west_ureshito_eps_baseline`（`jr_west/ureshito/eps-baseline`）として分ける。

## 登録

データ本体を先に保存し、取得元・操作またはエンドポイント・取得範囲・取得日時・一次資料URLを添えて登録する。実測値、算定値、仮定は区別して残す。

```bash
python scripts/snapshot_store.py register \
  --dataset-id transport_peer_50_financials \
  --reuse-key transport/japan-listed/50-financials \
  --artifact-path data/snapshots/transport_peer_50_financials_2026-08-11.json \
  --source external_mcp_snapshot \
  --source-kind mcp \
  --observed-at 2026-08-11T11:00:00+09:00 \
  --schema-version investor2.transport-peer-financials.v1 \
  --provenance-json '{"tool":"EDINET DB MCP","operation":"company comparison","query_or_scope":"50 active listed land-transport peers; 14 financial fields","retrieved_at":"2026-08-11T11:00:00+09:00","source_urls":["https://disclosure2.edinet-fsa.go.jp/"]}'
```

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

## ChatGPT / agent運用

再利用する外部データは、取得した作業中に保存・登録・監査し、分析もその保存ファイルを読む。会話に取得結果が残っているだけでは再利用できない。別の正本に保存した場合は、次回そこから参照できることを確認する。
