# 日本企業・開示・ニュース・市場価格の取得境界

日本株を「業種 → 企業 → 開示・ニュース候補・市場観測」の順に探せる索引。企業の同定にはEDINETコードを使い、取得元・取得時刻・原本のハッシュをたどれるデータを正本とする。

## 一次情報と発見層

| 知りたいこと | 取得先 | 扱い |
| --- | --- | --- |
| 企業・証券・業種の対応 | 金融庁の[EDINETコードリスト](https://disclosure2dl.edinet-fsa.go.jp/searchdocument/codelist/Edinetcode.zip) | 企業・証券の基準データ |
| 日本企業が法定開示した事実 | [EDINET API v2](https://disclosure2dl.edinet-fsa.go.jp/guide/static/disclosure/download/ESE140206.pdf)（仕様書 Version 2、2026年6月） | 一次資料 |
| 米国企業が法定開示した事実 | SEC EDGAR | 一次資料（別リポジトリ） |
| 関連ニュースの手がかり | [GDELT 2.0 GKG](https://www.gdeltproject.org/data.html) | 企業との対応は `candidate`。投資判断にはEDINET・TDnet・SEC・企業IR等まで遡る |
| 市場価格の候補 | Alpha Vantage | 提供元の利用条件と対象銘柄を確認してから採用 |

GDELTのデータ利用と、リンク先の報道記事本文の利用は別の権利として扱う。[GDELTの利用条件](https://www.gdeltproject.org/about.html)

## 実行

```bash
python scripts/build_edinet_issuer_master.py
EDINET_API_KEY=... python scripts/fetch_edinet_filings.py --date 2026-08-20 --download-documents
python scripts/ingest_gdelt_news.py
python scripts/query_market_news.py data/market/gdelt_company_news_latest.json --industry 電気機器
ALPHA_VANTAGE_API_KEY=... python scripts/verify_alpha_vantage.py \
  --qualification-status unresolved \
  --symbol-template '{security_code}'
```

EDINETの書類一覧は `GET /api/v2/documents.json?date=YYYY-MM-DD&type=2&Subscription-Key=...`、原本は `GET /api/v2/documents/{docID}?type=1&Subscription-Key=...`。キーは環境変数 `EDINET_API_KEY` から読み、書類種別は仕様書のコードで判定する。訂正や変更のつながりは `parentDocID` を `parent_doc_id` として保存する。

Alpha Vantageは通常の無料枠と、対象として認められたOSS・教育プロジェクトで条件が異なる。`ALPHA_VANTAGE_API_KEY` で取得できることと、提供元が利用を認める根拠が揃うまで、登録上は無効とする。日本株の銘柄記号は、提供元で確認した書式だけを `--symbol-template` に指定する。上の `'{security_code}'` は引数の例。[利用条件の確認先](https://www.alphavantage.co/support/) · [API仕様](https://www.alphavantage.co/documentation/)

<a id="fail-close"></a>

## 取得を止める・採用を見送る条件

- EDINETコードリストが空、必須列が欠ける、証券コード・EDINETコードが重複する場合は停止する。
- EDINET APIキーがなければ取得を止める。取得済みの書類IDは飛ばし、429なら時間を置いて再試行する。
- GDELTと企業の対応が曖昧なら `candidate` のまま保持する。
- Alpha Vantageの利用上限・非対応銘柄・提供元からの案内は、価格の取得成功に数えない。利用条件が確認できるまで公開正本への採用を保留する。
