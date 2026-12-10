# 米国株ファクター7件の公表後検証：採用条件を満たしたものは0件

2026年6月までのKenneth French公式データで、論文公表後の成績を検証した。年率平均は7件中6件がプラスだったが、統計的な強さを測るt値は最高でも0.91で、7件とも採用基準の1.96に届かなかった。

<a id="authority"></a>

## 使用データ

[データライブラリ](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/Data_Library.html)から2026年8月16日に取得し、観測を2026年6月で区切った。米国株リターンは2024年12月公表分まで旧CRSP形式（FIZ）、2025年1月公表分から新形式（CIZ）。この取得版はCIZ、2020年7月時点を再現するアーカイブはFIZとして分けた。

- FF3：[定義](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/Data_Library/f-f_factors.html)・[履歴](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/Data_Library/f-f_factors_archive.html)
- FF5：[定義](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/Data_Library/f-f_5_factors_2x3.html)・[履歴](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/Data_Library/f-f_5_factors_2x3_archive.html)

<a id="verified-data-delta"></a>

## データの追加分

| データ | 旧期間 | 旧件数 | 公式データの固定期間 | 現件数 | 増分 |
|---|---|---:|---|---:|---:|
| FF3 SMB/HML input | 1992-07–2020-02 | 332 | 1992-07–2026-06 | 408 | +76 |
| FF5 RMW/CMA input | 2015-05–2020-02 | 58 | 2015-05–2026-06 | 134 | +76 |
| **Total factor-month records** |  | **390** |  | **542** | **+152** |

[取得記録](../../research/kenneth_french_current_snapshot_2026-06.json)で元ZIP・展開CSV・正規化ファイルのSHA-256、件数、観測期間を、[検証結果](../../research/official_current_paper_factor_suite.json)で各評価の内訳を確認できる。

<a id="post-publication-oos-result"></a>

## 公表後の成績

| 検証対象 | 期間 | 月数 | 年率平均 | Newey-West t値 | 判定 |
|---|---|---:|---:|---:|---|
| Banz 1981 size proxy | 1992-07–2026-06 | 408 | 0.73% | 0.44 | `proxy_not_confirmed` |
| Fama-French 1992 size proxy | 1992-07–2026-06 | 408 | 0.73% | 0.44 | `proxy_not_confirmed` |
| Fama-French 1992 value proxy | 1992-07–2026-06 | 408 | 2.13% | 0.91 | `proxy_not_confirmed` |
| Fama-French 1993 SMB | 1993-03–2026-06 | 400 | 0.57% | 0.34 | `not_confirmed` |
| Fama-French 1993 HML | 1993-03–2026-06 | 400 | 1.88% | 0.80 | `not_confirmed` |
| Fama-French 2015 RMW | 2015-05–2026-06 | 134 | 1.73% | 0.68 | `not_confirmed` |
| Fama-French 2015 CMA | 2015-05–2026-06 | 134 | -0.49% | -0.19 | `not_confirmed` |

採用条件は、Newey-West t値1.96以上、移動ブロック・ブートストラップによる平均の区間下限がプラス、後半の年率算術平均がプラス、全期間の年率算術平均が月25bpを差し引いてもプラス。月25bpはコストに対する感度を見る仮定で、実際の取引費用の測定値ではない。

<a id="reproduction"></a>

## 再現する

```bash
python scripts/verify_paper_factor_suite.py \
  --registry docs/research/paper_factor_registry.json \
  --json-output /tmp/official-current-paper-factor-suite.json
```

`Research PIT vintage audit` はこの結果を確認し、2020年7月時点の公式データは保存済みのポートフォリオ明細から別に再構成する。

<a id="interpretation-boundary"></a>

## 何を判断できるか

ここで見ているのは、ファクターのリターンが公表後も続いたか。BanzとFama–French 1992は代用系列であり、元論文の銘柄単位の再現や、完全なリスク調整後の超過リターンとは区別する。
