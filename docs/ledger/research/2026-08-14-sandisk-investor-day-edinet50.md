# Sandiskの長期計画と国内半導体50社の比較データ

**Sandiskの会社計画と、キオクシアを含む国内企業の実績を分けて読む。** 国内50社の財務は半導体リポジトリで取得・保存し、investor2はそのデータを投資分析に使う。観測時点は2026年8月14日 10:07 JST。

<a id="sandisk一次情報で固定する仮説入力"></a>

## Sandiskの会社計画とHBFの仕様

[2026年8月13日のInvestor Day](https://investor.sandisk.com/news-releases/news-release-details/sandisk-details-growth-strategy-and-long-term-financial-model)で、SandiskはFY2028〜FY2030の長期モデルを発表した。売上成長はビット数量の伸びに沿って10%台半ば〜後半、非GAAP粗利益率は約80%、非GAAP営業利益率は約75%、調整後FCF率は約50%。事業への投資後に残る余剰現金の100%を株主に還元する方針。新しい取引契約（NBM）は8顧客と締結し、FY2027のビット出荷の約50%、FY2028の約3分の2に相当する見通し。[FY2026第4四半期決算の実績](https://investor.sandisk.com/news-releases/news-release-details/sandisk-reports-fiscal-fourth-quarter-2026-financial-results)とは別に扱う。

[SK hynixの2026年8月4日発表](https://news.skhynix.com/en/hbf-at-fms-2026/)では、HBFの初の標準仕様として最大512 GB、最大3.0 TB/s、UCIeを示した。GoogleとTenstorrentも標準化に参加。

<a id="kioxia-anchor"></a>

## キオクシアのFY2026実績（E35948）

| 項目 | 値 |
| --- | ---: |
| 売上高（円） | 2,337,628,000,000 |
| 営業利益（円） | 870,369,000,000 |
| 純利益（円） | 554,490,000,000 |
| 営業CF（円） | 616,540,000,000 |
| 設備投資（円） | 283,700,000,000 |
| ROE（比率） | 0.519 |
| 自己資本比率 | 0.379 |
| EPS（円） | 1,024.07 |
| DPS | null |

<a id="入力境界"></a>
<a id="再現条件"></a>

## 国内50社の選び方と出典

EDINET DB MCPの `screen_companies` で `business_tags=[semiconductor]`、`revenue > 0`、上場廃止を除外。売上高順の上位50社について、`compare_companies` で最新通期の11指標を取得し、欠損は `null` のまま保持した。対象51社のうち、上位50社は2026年8月12日版と一致。51位のQDレーザ（E35542）は集計外。

[元データ](https://github.com/KAFKA2306/semiconductor-earnings-model/blob/data/sandisk-investor-day-edinet50-20260814/data/financial_analysis/sandisk-investor-day-2026-edinet-semiconductor-50.json)・[元レポート](https://github.com/KAFKA2306/semiconductor-earnings-model/blob/data/sandisk-investor-day-edinet50-20260814/docs/reports/semiconductor/2026-08-14-sandisk-investor-day-edinet50.md)・[取得の記録](https://github.com/KAFKA2306/semiconductor-earnings-model/issues/106)・[利用側の契約](https://github.com/KAFKA2306/investor2/issues/19)。株価と同日の騰落率はこの比較の対象外。
