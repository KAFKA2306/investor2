<a id="j-quants--hugging-face-canonical-pipeline"></a>
# J-Quantsの取得とHugging Faceへの配布

<a id="purpose"></a>
<a id="official-constraints"></a>

**J-Quantsから取得して内容を確かめるところまでが既定。取得データの外部配布は、別途許諾がある場合だけ行う。** 個人向けJ-Quants APIは私的利用向けで、取得データを第三者が閲覧できる形で配ることや、そのデータを使うアプリを提供することには制限がある。[個人向け利用規約](https://jpx-jquants.com/ja/termsofservice)・[FAQ](https://jpx-jquants.com/ja)・[J-Quants Proの利用条件](https://pro.jpx-jquants.com/termsofservice)

外部配布の正本は [`.github/workflows/jquants-hf-publish.yml`](../../../.github/workflows/jquants-hf-publish.yml)。[本人だけが使う暗号化キャッシュ](jquants-personal-hf-cache.md)は別経路。

<a id="data-flow"></a>
<a id="acquisition-contract"></a>

## 最新の取引日を選ぶ

[`scripts/jquants_hf_pipeline.py`](../../../scripts/jquants_hf_pipeline.py) は[公式Pythonクライアント](https://github.com/J-Quants/jquants-api-client-python)の `ClientV2` を使う。狭い期間の日足から最新の取引日を選び、その日の銘柄一覧と財務開示を取得する。取引日の選択に別の休場日カレンダーを持たない。

| データ | メソッド | 取得時に必要な項目 |
| --- | --- | --- |
| 日足 | `get_eq_bars_daily(from_yyyymmdd=..., to_yyyymmdd=...)` | `Code`・`Date` があり、組が一意 |
| 銘柄一覧 | `get_eq_master(date=...)` | `Code` があり、一意 |
| 財務開示 | `get_fin_summary_cursor(date_yyyymmdd=...)` | 行がある場合は `Code`・`DiscDate`。開示0件は有効 |

日足と銘柄一覧は0件を認めない。必須項目の欠損・指定キーの重複があれば配布前に止まる。

<a id="github-configuration"></a>
<a id="run-modes"></a>
<a id="pull-request--push-contract-ci"></a>
<a id="manual-live-run"></a>
<a id="scheduled-live-run"></a>

## 実行方法

| 起動 | 動作 |
| --- | --- |
| PR・`main` へのpush | Ruffと単体テストのみ。APIキーを使わず、データも取得しない |
| 手動 `workflow_dispatch` | `end_date` を指定可能。`lookback_days` の既定は7 |
| 定期 | 平日20:00 JST（11:00 UTC）。`JQUANTS_CANONICAL_SYNC_ENABLED=true` のときだけ取得 |

取得はGitHubのシークレット `JQUANTS_API_KEY` を使う。`end_date` を指定しなければ、実行日から `JQUANTS_DATA_DELAY_DAYS`（暦日、既定0）を引く。遅延のある契約は日数を合わせる。

<a id="hugging-face-one-time-configuration"></a>

## 外部配布の許諾がある場合だけ設定する

1. 配布先Datasetを選び、[Hugging Face Trusted Publishers](https://huggingface.co/docs/hub/en/trusted-publishers) を `KAFKA2306/investor2`、`main`、`jquants-hf-publish.yml` に限定する。
2. GitHubのリポジトリ変数 `HF_DATASET_REPO` に `owner/repository` 形式で配布先を書く。
3. 許諾が対象データ・配布先・配布方法をカバーすると確認してから `JQUANTS_EXTERNAL_DISTRIBUTION_ALLOWED=true` にする。既定は未設定または `false`。

`hf upload` は `permissions: id-token: write` と `HF_OIDC_RESOURCE=datasets/<HF_DATASET_REPO>` で、指定した配布先に限る短命トークンを使う。長期の `HF_TOKEN` は不要。

<a id="security-and-retention"></a>

取得結果はGitHub Actionsの一時領域 `.jquants-staging/` に置く。GitへのコミットやActions成果物への保存は行わない。許諾フラグが無効なら配布せず、成功・失敗にかかわらず `if: always()` で一時データを消す。APIキーはマニフェストや出力に含めない。
