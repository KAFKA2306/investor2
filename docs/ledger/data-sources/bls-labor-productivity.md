# 米国の労働生産性を年次で見る

米労働統計局（BLS）の非農業企業部門について、1時間あたりの産出がどう変わったかを[年次データ](../../../data/bls_labor_productivity/latest.json)で読めます。収録範囲は1948〜2025年。各行は年（`year`）、前年比（`percent_change`、%）、指数（`index`）です。

## どの数字を使うか

[BLS Series Report](https://data.bls.gov/series-report)の年平均欄から、[前年比 `PRS85006091`](https://data.bls.gov/timeseries/PRS85006091)と[指数 `PRS85006093`](https://data.bls.gov/timeseries/PRS85006093)を取得します。元の系列は四半期ですが、このデータでは両系列の年平均欄をそのまま使います。年平均が未公表の年は補完しません。

[収集スクリプト](../../../scripts/bls_labor_productivity_snapshot.py)は系列ID、部門、指標、表の項目と数値を照合し、両系列に1948年から同じ年が欠けずに揃ったものを出力します。スクリプトは取得済みのHTMLをPython標準ライブラリで読み、APIキーを必要としません。

## 使った版をたどる

- [保存済みスナップショット](../../../data/snapshots/bls_labor_productivity/)は内容ごとに固定し、[入力台帳](../../../data/input_ledger/snapshot_catalog.ndjson)にSHA-256・取得時刻・出典URL・スキーマ版・件数・取得範囲を記録します。
- 公開元で更新を追うなら、BLSの[生産性統計表](https://www.bls.gov/productivity/tables/home.htm)と[最新リリース](https://www.bls.gov/news.release/prod2.htm)を参照してください。このリポジトリの専用定期ワークフローは[廃止済み](https://github.com/KAFKA2306/investor2/commit/bcfddf1ed85ac320bec5dcb6efaba7e5a53e5980)です。
