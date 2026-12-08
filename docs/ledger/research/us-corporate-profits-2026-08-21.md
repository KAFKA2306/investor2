# 米国の所得に占める企業利益はなぜ大きいか

**2026年8月21日時点。** 2026年1〜3月期の企業利益は国内総所得（GDI）の14.02%。前年同四半期から利益が12.84%増え、GDIの5.61%増を上回った。4〜6月期には付加価値価格が単位労働費用より速く上がり、労働分配率が52.9%に下がった。企業の単位利益も増えたが、どの程度がAIによるものか、この利益率が続くかは別の問いだ。

![米国企業利益の定量分析](../../research/assets/us-corporate-profits-2026-08-21.svg)

図はこの文書の観測値から生成したSVG。SHA-256：`8e28cc02d77464f9c3c5ee8c9469fa20ca7a3f0e1f79d3898c7fae66e7cb918f`。

<a id="question"></a>
<a id="1-corporate-profits--gdi"></a>
## 企業利益：国内総所得より速く増えた

単位は10億米ドル、季節調整済み年率。

| 系列 | 2025年1〜3月 | 2025年10〜12月 | 2026年1〜3月 |
|---|---:|---:|---:|
| 企業利益（在庫評価・資本消耗調整後、`CPROFIT`） | 3,922.871 | 4,352.096 | 4,426.485 |
| 国内総所得（`GDI`） | 29,895.650 | 31,199.940 | 31,574.222 |

出典：[BEA企業利益](https://www.bea.gov/data/income-saving/corporate-profits)、[BEA国内総所得](https://www.bea.gov/data/income-saving/gross-domestic-income)、[FRED CPROFIT](https://fred.stlouisfed.org/series/CPROFIT)、[FRED GDI](https://fred.stlouisfed.org/series/GDI)。

```text
corporate profits / GDI
= 4,426.485 / 31,574.222 × 100
= 14.019300%
```

前年同期比は利益+12.837893%、GDI+5.614770%。差は約7.22ポイント。[リッチモンド連銀](https://www.richmondfed.org/research/national_economy/macro_minute/2026/profits_without_peril_record_earnings_dont_necessarily_mean_overheating)は2025年10〜12月期と2026年1〜3月期をともに13.9%と報告し、1947年以降の最高とした。上表から求めた14.019300%を小数第1位に丸めても13.9%にはならない。図の丸め値ではなく、各取得版の元の値とハッシュを保存する。

<a id="2-distribution-mechanism"></a>
## 分配：値上がりが単位労働費用の上昇を上回った

| 非農業事業部門 | 2026年4〜6月期・前年比 |
|---|---:|
| 労働生産性 | +2.2% |
| 時間当たり報酬 | +3.7% |
| 単位労働費用 | +1.4% |
| 付加価値価格デフレーター | +4.9% |

出典：[BLS生産性・費用速報](https://www.bls.gov/news.release/prod2.nr0.htm)、[BLS系列データ](https://download.bls.gov/pub/time.series/pr/)。

労働分配率は単位労働費用を付加価値価格で割った比率に比例する。上表から求めた前年比は、対数近似で1.4% − 4.9% ≈ −3.5ポイント、比率で計算すると ((1 + 0.014) / (1 + 0.049) − 1) × 100 = −3.336511%。[BLSの当時の発表](https://www.bls.gov/news.release/archives/prod2_08062026.htm)では、実際の**水準は52.9%**で1947年以降最低だった。労働以外に回った分には、企業利益のほか減価償却、生産・輸入にかかる税から補助金を引いた額、純利子、賃貸所得なども含まれる。

<a id="3-direct-profit-evidence-inside-the-bls-productivity-accounts"></a>
### 単位利益も直接増えている

| 非金融法人部門 | 2026年1〜3月期・前期比年率 | 前年同期比 |
|---|---:|---:|
| 単位利益 | +18.6% | +6.8% |
| 単位労働費用 | +0.7% | — |
| 付加価値価格デフレーター | +3.7% | — |

出典：[BLS表6](https://www.bls.gov/news.release/prod2.t06.htm)。単位利益には在庫評価・資本消耗調整後の税引前利益が含まれる。労働分配率からの推測とは別に、実質付加価値1単位当たりの企業利益が増えたことを示す。

<a id="4-productivity-improved-but-not-yet-a-historically-unique-regime"></a>
<a id="5-ai-hypothesis-what-is-observed-and-what-is-not-identified"></a>
<a id="7-current-interpretation"></a>
## 生産性は前の景気循環を上回る。AIの寄与は切り分けられない

[BLS](https://www.bls.gov/news.release/prod2.nr0.htm)によると、非農業事業部門の生産性は2019年10〜12月期から2026年4〜6月期まで年率+2.1%。前の景気循環（2007年10〜12月期から2019年10〜12月期）の+1.5%を上回るが、1947年以降の長期平均+2.1%と同じだ。

[ARKの2026年8月の見解](https://www.ark-invest.com/videos/market-commentary/august-2026-in-the-know-cathie-wood)は、推論費用が年99.99%低下し、生産性の伸びが3%に向かうというもの。BEA・BLSの集計値からは、AIと、その他の資本装備の増加、自動化、コロナ禍後の資源再配分、労働者・業種構成、財政・税制、需要・価格、その他の全要素生産性の変化を切り分けられない。

<a id="6-cbo-benchmark"></a>
### AIが生産性を上げても利益率は下がりうる

[CBOの2026年2月の基準予測](https://www.cbo.gov/publication/62105)では、生成AIの追加普及により2026〜2036年の全要素生産性の年平均伸び率が+0.1ポイント、2036年の非農業事業部門の生産が+1%。一方、国内企業利益の**GDP比**は2025年末の11.2%から2030年末に9.9%へ下がり、2036年に10.1%へ戻る見通し。純支払利子や減価償却が増え、競争や分配の変化もあるため、生産性の上昇と利益率の低下は両立する。GDP比を上のGDI比に接続しない。

<a id="8-canonical-update-path"></a>
## 更新：収集はeconalert、判断はinvestor2

[econalertの収集Issue #20](https://github.com/KAFKA2306/econalert/issues/20)・[実装PR #21](https://github.com/KAFKA2306/econalert/pull/21)が原データと配布を持つ。この文書は同じ系列を複製せず、次の版が出たときに解釈を更新する。

```text
api/v1/profit-distribution/latest.json
api/v1/profit-distribution/summary.json
api/v1/profit-distribution/corporate-profit-share.csv
api/v1/profit-distribution/productivity-distribution.csv
api/v1/profit-distribution/manifest.json
```

更新するのは `corporate_profits_gdi_pct`、`corporate_profits_yoy_pct` と `gdi_yoy_pct`、非農業事業部門の表の4系列とそこから求めた労働分配率の伸び、非金融法人の単位利益（前年比・前期比年率）。労働分配率の**水準**はBLSの当該発表に数値があるときだけ載せ、公開の指数から逆算しない。CBO・ARKは原資料が変わったときに更新する。
