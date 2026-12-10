# 日本企業・開示・ニュース・市場価格の取得境界

業種から日本企業を探し、開示・ニュース候補・価格をたどる索引です。企業はEDINETコードで結び、取得元・取得時刻・原本のハッシュを持つデータを正本とします。

## 一次情報と発見層

| 知りたいこと | 取得先 | 扱い |
| --- | --- | --- |
| 企業・証券・業種の対応 | 金融庁の[EDINETコードリスト](https://disclosure2dl.edinet-fsa.go.jp/searchdocument/codelist/Edinetcode.zip) | 企業・証券の基準データ |
| 日本企業が法定開示した事実 | [EDINET API v2](https://disclosure2dl.edinet-fsa.go.jp/guide/static/disclosure/download/ESE140206.pdf)（仕様書 Version 2、2026年6月） | 一次資料 |
| 米国企業が法定開示した事実 | SEC EDGAR | 一次資料（別リポジトリ） |
| 関連ニュースの手がかり | [GDELT 2.0 GKG](https://www.gdeltproject.org/data.html) | 企業との対応は `candidate`。投資判断にはEDINET・TDnet・SEC・企業IR等まで遡る |
| 市場価格の候補 | Alpha Vantage | 採用保留。下の利用条件を満たした場合だけ採用 |

GDELTのデータと、リンク先の記事本文には別の利用条件があります。[GDELTの利用条件](https://www.gdeltproject.org/about.html)

## 実行

Python 3.12以降で、リポジトリのルートから実行します。EDINETの企業一覧はAPIキー不要で、`data/market/edinet_issuer_master.json` に保存されます。書類を取得する場合だけ `EDINET_API_KEY` を設定します。

```bash
export PYTHONPATH="$PWD${PYTHONPATH:+:$PYTHONPATH}"
python scripts/build_edinet_issuer_master.py
EDINET_API_KEY=... python scripts/fetch_edinet_filings.py --date 2026-08-20 --download-documents
python scripts/ingest_gdelt_news.py
python scripts/query_market_news.py data/market/gdelt_company_news_latest.json --industry 電気機器
ALPHA_VANTAGE_API_KEY=... python scripts/verify_alpha_vantage.py \
  --qualification-status unresolved \
  --symbol-template '{security_code}'
```

EDINETの書類一覧は `GET /api/v2/documents.json?date=YYYY-MM-DD&type=2&Subscription-Key=...`、原本は `GET /api/v2/documents/{docID}?type=1&Subscription-Key=...`。キーは環境変数 `EDINET_API_KEY` から読み、書類種別は仕様書のコードで判定する。訂正や変更のつながりは `parentDocID` を `parent_doc_id` として保存する。

<a id="fail-close"></a>

## 取得を止める・採用を見送る条件

- EDINETコードリストが空、必須列が欠ける、証券コード・EDINETコードが重複する場合は停止する。
- EDINET APIキーがなければ取得を止める。取得済みの書類IDは飛ばし、429なら時間を置いて再試行する。
- GDELTと企業の対応が曖昧なら `candidate` のまま保持する。
- **Alpha Vantage**：通常の無料枠と、提供元が認めたOSS・教育プロジェクトでは利用条件が異なります。`ALPHA_VANTAGE_API_KEY` で対象銘柄の価格が取れ、提供元の利用許可を確認できた場合だけ採用します。利用上限や非対応銘柄のエラー、提供元からの案内は価格データではありません。`--symbol-template` には確認済みの銘柄記号の書式を指定します。上の `'{security_code}'` は引数の例です。[利用条件](https://www.alphavantage.co/support/) · [API仕様](https://www.alphavantage.co/documentation/)
