# JR西日本「うれしート」利益・EPS寄与モデル基礎台帳

対象：西日本旅客鉄道（9021 / EDINET E04148）。観測基準日：2026年8月11日。

## 結論

**「うれしート」の利益・EPS寄与は推計する。** 2026年8月11日までに確認した公開一次資料では、サービス単体の売上高・営業利益・純利益・EPSは非開示。年間運行本数、1本あたりの設定席数、実乗車率、指定席の平均単価から売上を積み上げ、利益率・税率・株式数を使ってEPSへの寄与を求める。

## うれしートの確認済み仕様

既存の新快速・快速・普通列車の一部を有料エリアにし、座席を指定席として販売する。[サービスの説明](https://faq-support.westjr.co.jp/hc/ja/articles/8881269142159--%E3%81%86%E3%82%8C%E3%81%97%E3%83%BC%E3%83%88-%E3%81%A8%E3%81%AF%E3%81%A9%E3%81%AE%E3%82%88%E3%81%86%E3%81%AA%E3%82%B5%E3%83%BC%E3%83%93%E3%82%B9%E3%81%A7%E3%81%99%E3%81%8B)・[列車の運行資料](https://www.westjr.co.jp/press/article/items/241213_00_press_2025harudaiyakaisei5_1.pdf)。

| 指定席券 | 料金 |
| --- | ---: |
| 通常期 | 530円 |
| 閑散期 | 330円 |
| e5489専用 チケットレス指定席券 | 300円 |

出典：[JR西日本公式FAQ（2026年2月5日更新）](https://faq-support.westjr.co.jp/hc/ja/articles/8881253459471--%E5%BF%AB%E9%80%9F-%E3%81%86%E3%82%8C%E3%81%97%E3%83%BC%E3%83%88-%E3%81%AE%E6%8C%87%E5%AE%9A%E5%B8%AD%E6%96%99%E9%87%91%E3%82%84%E8%B3%BC%E5%85%A5%E6%96%B9%E6%B3%95%E3%82%92%E7%9F%A5%E3%82%8A%E3%81%9F%E3%81%84)。

## EPS寄与モデル

```text
annual_seat_capacity
  = annual_train_runs * seats_per_run

gross_incremental_revenue
  = annual_seat_capacity * load_factor * average_seat_fee

incremental_operating_profit
  = gross_incremental_revenue * contribution_margin

incremental_net_income
  = incremental_operating_profit * (1 - effective_tax_rate)

incremental_eps
  = incremental_net_income / weighted_average_shares
```

2027年3月期第1四半期の試算には期中平均455,083,782株を使える。通期EPSは、対象通期の期中平均株式数が確定した時点で差し替える。

## 公式確認済みのJR西日本基準値

| 項目 | 2026年3月期 通期実績 | 2027年3月期 第1四半期実績 |
| --- | ---: | ---: |
| 売上高（百万円） | 1,845,840 | 424,403 |
| 営業利益（百万円） | 198,081 | 55,989 |
| 親会社株主に帰属する純利益（百万円） | 127,499 | 39,046 |
| EPS（円） | 277.73 | 85.80 |
| ROE（%） | 10.8 | — |
| 期中平均株式数（株） | — | 455,083,782 |

2027年3月期の**通期会社予想**は純利益100,000百万円、EPS219.74円。

- 2026年3月期：[決算短信](https://www.westjr.co.jp/press/article/2026/04/30/items/20260430_00_press_kessantanshin.pdf)・[有価証券報告書（2026年6月16日提出）](https://www.westjr.co.jp/company/ir/library/securities-report/pdf/report39_01.pdf)
- 2027年3月期第1四半期：[決算資料](https://www.westjr.co.jp/company/ir/financial/pdf/27/01.pdf)・[発表ページ](https://www.westjr.co.jp/press/article/2026/08/05/page_30903.html)

## データ分類ルール

実績と推計は別欄に置く。

| 区分 | 例 |
| --- | --- |
| `observed`：一次資料から直接取得 | 連結売上高・営業利益・EPS、うれしート料金 |
| `derived`：開示値から計算 | 営業利益率、EPS感応度 |
| `assumption`：推計に置く前提 | 乗車率、限界利益率、実効税率 |
| `unavailable`：単体の開示なし | うれしート単体売上・営業利益・純利益・EPS |

## 関係会社母集団の訂正

| 区分 | 社数 |
| --- | ---: |
| 連結子会社 | 58 |
| 持分法適用関連会社 | 5 |
| 非連結子会社 | 81 |
| 持分法非適用の関連会社 | 18 |

出典：[2026年3月期有価証券報告書](https://www.westjr.co.jp/company/ir/library/securities-report/pdf/report39_01.pdf)の連結範囲の注記。「関係会社の状況」には連結子会社と持分法適用関連会社を掲載。MCPから得た21社は、抽出条件・ページング・重要会社フィルタなどの影響を受け得る取得分として、出典とともに母集団から分ける。

## 比較50社データの扱い

陸運業50社は会計年度が揃わないため、`fiscal_year_end` と `period_type` を保持する。順位はその集合内の参考値とする。

取得結果は、会社名、EDINETコード、証券コード、会計年度、財務指標、取得時刻、取得元エンドポイントを持つ機械可読データとして保存する。50社の順位と14項目の網羅性は、そのデータをGitHubで確認できた時点で確定する。
