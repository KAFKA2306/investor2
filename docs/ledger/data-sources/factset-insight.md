# FactSet Insightの新着を読む

<a id="purpose"></a>
<a id="新着記事だけを日本語で読む"></a>

[Issue #242](https://github.com/KAFKA2306/investor2/issues/242)に、FactSet Insightの新着を日本語3〜5文で届ける。毎日09:00 JST（00:00 UTC）にRSSを確認し、新着があるときだけ本文を取得して要約する。

<a id="source"></a>
<a id="ownership-boundaries"></a>
<a id="github--canonical-source-layer"></a>

## 記事の観測と配信の記録

| 何を確認するか | 記録 |
| --- | --- |
| 配信元 | [FactSet Insight RSS](https://insight.factset.com/rss.xml)：登録ID `factset_insight_rss`、再利用キー `factset/insight/rss` |
| いつ何を観測したか | `data/factset_insight/latest_feed.json` と `data/snapshots/factset_insight/`。スキーマは `investor2.factset-insight-feed.v1` |
| どこまで配信したか | `data/factset_insight/delivery_state.json`。使い捨てのGitHubホストランナーでも、確認済みの記事を再送しないために使う |

[取得ワークフロー](../../../.github/workflows/factset-insight.yml)はRSSを厳密に解析し、メタデータを内容のハッシュで固定する。`snapshot_store` に登録して監査し、前回採用した内容から変わった場合だけコミットする。

保存するRSS項目は `article_id`、`guid`、`article_url`、`title`、`author`、`published_at`。`article_id` はRSSのGUID、GUIDがなければ記事URLを使う。RSSの公開時刻はタイムゾーン付きの値をUTCへ正規化する。

<a id="delivery-runtime"></a>

## 新着だけを要約する

```bash
python scripts/factset_insight_monitor.py monitor \
  --feed-json data/factset_insight/latest_feed.json \
  --state data/factset_insight/delivery_state.json
```

新着なし：

```text
[SILENT]
```

新着あり：

```text
NEW_ARTICLE\t{"article_id":"...","article_url":"...","author":"...","guid":"...","published_at":"...","title":"..."}
```

`[SILENT]` のときはOllamaの導入・モデル取得、本文取得、LLM推論を行わない。`NEW_ARTICLE` が出たときだけ、ワークフローの `LOCAL_MODEL` をローカルのOllamaで起動し、`scripts/factset_insight_delivery.py` に渡す。

<a id="downstream-delivery-contract"></a>

1. 新着を古い順に1件ずつ処理する。`article_url` は `https://insight.factset.com` に限定し、リダイレクト後も同じドメインであることを確認する。
2. サイズ上限を設けてHTMLを一時取得する。本文は `<article>`、`<main>`、body相当の順に探す。不足なら配信も配信済みの記録もしない。
3. 本文と題名をモデルに渡し、JSON Schemaで日本語3〜5文に揃える。数値、比較条件、一時要因、会計上の特殊要因を優先し、原文にない因果・数値・投資推奨は足さない。原文URLと公開時刻のJST・元のUTCを残す。
4. Issue #242への投稿を確認した記事だけを配信済み（ack）として保存する。各投稿にはSHA-256由来の確認印があり、投稿後に状態を保存できなかったときは、次回その印を照合して再投稿せず記録する。一部だけ成功した場合は、失敗分だけを次回に再試行する。

<a id="failure-contract"></a>

## 停止する条件

- RSSの取得失敗、不正なXML、空のRSS、記事IDの重複、題名・リンク・公開時刻の欠落は「新着なし」にしない。
- 配信状態がない、スキーマが不一致、記事取得や本文抽出・要約が失敗、同じドメイン外へ転送された、Issue投稿が失敗した場合は配信済みにしない。

<a id="deployment-canary"></a>

## 導入時の検証

過去9件は初期状態で処理済みとし、最新1件だけで全経路を試した。2026-09-01の本番検証で、本文取得、ローカルOllamaの要約、Issue #242への配信、配信済み記録のコミットまで確認した。以降は初期10件を配信対象から外し、新着だけを扱う。

<a id="copyright--storage-boundary"></a>
<a id="relationship-to-gdelt"></a>

## 原文の保存範囲と重複防止

GitHubに残すのはメタデータ・ハッシュ・時刻・来歴・記事URL・配信状態・自分たちの要約と主張の範囲。記事全文や長い逐語引用は保存せず、本文は要約時だけ一時取得する。

`gdelt_news_discovery` は広く企業ニュースの候補を探すために使う。重複した記事は、FactSet自身のURLを識別子・出典にして配信を1回にする。

<a id="operational-metrics"></a>

## 運用を確認する指標

`new_article_count` が0でOllamaが未起動なら、新着のない日の正常動作。収集・要約・配信は `fetch_failure`、`parse_failure`、`article_extract_failure`、`summarization_failure`、`delivery_failure`、`delivered_count`、`reused_delivery_count`、`runtime_seconds` で確認する。
