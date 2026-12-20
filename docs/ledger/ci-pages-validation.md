<a id="github-pages-検証境界"></a>
# GitHub Pagesの公開を確認する

PRで分かるのは、変更した版で閲覧サイトを作って読めること。本番でその版が読めるかは、mainの配布後に別の検証で確かめます。

<a id="build-contract"></a>

## Pagesに載るもの

Pagesは研究を実行せず、リポジトリにある証拠を表示します。`scripts/build_pages_site.py` は `docs/`・`data/`・`generated/`・`api/` を走査し、研究ごとの登録なしで `manifest.json` を作ります。各項目にはパス、分類、モジュール、形式、容量、表示方法、対象コミットのGitHub閲覧・Raw URLが入ります。

5 MB以下のファイルはPagesへコピーし、それを超えるファイルは対象コミットの原本へ案内します。

| ファイル | 表示 |
| --- | --- |
| JSON | 整形済みJSON |
| CSV・TSV | 表 |
| Markdown・テキスト・ログ・YAML・TOML・XML・SQL | テキスト |
| 画像 | 画像プレビュー |
| HTML・PDF | 埋め込みプレビュー |
| その他・5 MB超 | 原本またはダウンロードへのリンク |

<a id="pull-request-candidate"></a>

## PRで変更した版を確認する

[Build and deploy modular evidence browser](../../.github/workflows/pages.yml) は対象コミットから `_site` を作ります。

- 新しいモジュールやファイルが、画面やワークフローを変更せず一覧に入ることをテストします。
- `manifest.json` の版が対象コミットと一致し、4つの対象フォルダを含み、パスの重複がなく、コピー対象のファイルがすべて存在することを確かめます。
- 作ったサイトをHTTPで開き、トップ、`manifest.json`、`revision.json`、JS、CSS、代表ファイルを取得します。

結果は `pages-candidate-validation-<commit SHA>` に保存します。PRの合否はこの結果で判断します。

<a id="main-deployment"></a>

## 本番で配布した版を確認する

mainの配布が成功したら、[Verify deployed GitHub Pages](../../.github/workflows/live-pages-smoke.yml) が本番を確認します。`revision.json` と `manifest.json` が配布対象コミットと一致し、画面と代表ファイルを取得できたときに成功とします。

結果は `pages-production-validation-<commit SHA>` に保存します。本番公開を判断するときはこちらを開きます。
