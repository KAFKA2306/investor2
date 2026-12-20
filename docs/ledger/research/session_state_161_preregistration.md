# 寄り付き前後の値動きで翌日の値動きを読めるか

[Issue #161](https://github.com/KAFKA2306/investor2/issues/161)の事前登録。米国株の23/5取引導入前の日足で、**前日までの時間帯別リターンが、翌日の夜間と日中の強弱を予測できるか**を調べる。始値までのリターンが過去に大きかっただけでは採用しない。

<a id="decision"></a>
<a id="frozen-pre-launch-decision-rule"></a>

## 採否を決める

調整済み価格のSessionTilt 126日版を次の四条件で判定する。23/5取引導入後の効果は別の研究として扱う。

| 条件 | 合格ライン |
| --- | --- |
| `predictive_pass` | 未使用期間（OOS）で予測値と実績の相関（IC）が正。OLSの平均二乗誤差は、学習期平均だけの予測と前日の時間帯差を使う予測の両方より小さい |
| `breadth_pass` | 6銘柄中4銘柄以上でOOSのICが正 |
| `primary_cost_pass` | 片道1 bp控除後、均等配分の符号戦略の年率算術リターンとSharpeがどちらも正 |
| `five_bps_pass` | 片道5 bpでも同じ二指標が正 |

4条件すべてを満たせば `USE`。満たさなくても、予測条件に合格するか、ICが正かつ1 bp控除後の経済性が正なら `CONDITION`。それ以外は `REJECT`。

<a id="design-rule-no-research-defaults-in-code"></a>
<a id="issue-161-pre-launch-experiment-specification"></a>
<a id="data-contract"></a>

## 入力を固定する

実行ごとに、固定済みスナップショットの置き場（複数可）、市場・地域、銘柄、開始日・終了日（両端を含む）、価格調整方式、EWMAの半減期と最小観測数、年率換算の取引日数、出力先を指定する。結果に指定値と出典マニフェストを残す。

| 今回の米国株実験 | 指定 |
| --- | --- |
| 情報の締切 | 2026-08-21（着手前に終了した通常取引日） |
| 入力期間 | `2000-01-01..2026-08-22`、終了日は含まない |
| 銘柄 | 指数等の代理：`SPY`・`QQQ`・`IWM`・`DIA`。記事の事例：`MU`・`COST` |
| SessionTilt | 半減期126観測、最小126有効観測。感度：半減期63・252観測 |
| 価格と年率 | 主分析は調整済み、未調整は別の感度分析。年率換算は252取引日 |

分析は保存済み入力を読み、途中で取得先へ問い合わせない。提供元・地域・対象期間・格納先・来歴はマニフェストを使う。`--market-snapshot-dir` を複数渡しても欠落や `Ticker/Date` の重複があれば止める。指定の6銘柄は欠けたら止め、別地域・別提供元のキャッシュや今の指数採用銘柄で置き換えない。条件を変えたら別の実験として記録する。

<a id="corporate-action-modes"></a>

## 日足を夜間と日中に分ける

### adjusted

`AdjClose` が必要。始値と終値に同じ調整係数を適用する。

```text
AdjustmentFactor_t = AdjClose_t / Close_t
AdjustedOpen_t     = Open_t * AdjustmentFactor_t
AdjustedClose_t    = AdjClose_t
```

### raw

`AdjClose` は不要。株式分割などで生じる不連続を残し、調整済みの結果と区別する。

```text
AdjustmentFactor_t = 1
AdjustedOpen_t     = Open_t
AdjustedClose_t    = Close_t
```

<a id="return-definitions"></a>

銘柄 `i`・取引日 `t` の夜間（前日終値→当日始値）、日中（始値→終値）、終値間のリターン：

```text
r_ON(i,t) = AdjustedOpen(i,t) / AdjustedClose(i,t-1) - 1
r_ID(i,t) = AdjustedClose(i,t) / AdjustedOpen(i,t) - 1
r_CC(i,t) = AdjustedClose(i,t) / AdjustedClose(i,t-1) - 1
```

対数リターンは浮動小数点の誤差を除き、次を満たす。

```text
log_r_ON + log_r_ID = log_r_CC
```

日足の始値・終値をオークションだけの価格とはみなさない。オークション、気配の中央値、VWAP、時間外取引を使う場合は別の入力を固定する。

<a id="sessiontilt-family"></a>

## 当日までの時間帯差を指標にする

半減期 `h` と最小観測数 `m` を指定し、翌日のデータを使わずに計算する。

```text
spread(i,t) = r_ON(i,t) - r_ID(i,t)
num(i,t)    = EWMA(spread, half-life=h, adjust=False, min_periods=m)
den(i,t)    = EWMA_STD(log_r_CC, half-life=h, adjust=False, min_periods=m)
SessionTilt_h(i,t) = num(i,t) / den(i,t)
```

分母の推定法はinvestor2の定義。記事の `sigma(r_CC)` だけでは同じ推定器と確定できない。

<a id="frozen-historical-oos-test"></a>

## 翌日を予測し、費用を引く

```text
feature available: close(t)
target:            r_ON(t+1) - r_ID(t+1)
training window:   2021-01-01 through 2024-12-31
strict test:       2025-01-01 through 2026-08-21
primary feature:   adjusted SessionTilt_126
simple baselines:  training-mean/intercept and lagged session spread
```

2025〜2026年の評価対象は回帰の学習に使わない。符号戦略は `sign(SessionTilt_t)` の方向で翌日の夜間、その逆方向で同日の日中を取る。取引のあった1銘柄・1日あたり片道4回分の想定取引額で費用を計算する。片道1 bpを主分析、0・5 bpを感度分析とする。運用可能額は `NOT_TESTED_DAILY_BARS`。

<a id="annualization"></a>

## 年率換算

年率換算に使う取引日数 `D` は実行時に指定する。

```text
annualized arithmetic component = mean(daily component) * D
annualized log-compound component = exp(mean(log component) * D) - 1
```

時間帯別の記述統計と、費用・執行を含む戦略の成績は分ける。

<a id="article-claim-audit"></a>

## 記事と再現結果を区別する

銘柄、期間、データの定義、推定法が揃い、掲載精度で一致した場合だけ `REPRODUCED`。米国10銘柄の中央値、日本株のペア相関、日米の先行・遅行は、未指定の銘柄・取得元・推定法が判明するまで `NOT_REPRODUCIBLE_FROM_PUBLISHED_SPEC`。MUとCOSTのYahoo調整済み価格による近似は別に示す。

<a id="evidence-tests"></a>
<a id="acceptance-criteria-for-predictive-use"></a>
<a id="capability-delta"></a>

## 結果を使える条件

調整済み・未調整の分解、対数恒等式、先の観測を追加しても過去の指標が変わらないことを確認する。指定した半減期・最小観測数・年率係数を使い、列・銘柄・分割・期間の不足や重複で止まること、指定値と出典を保存すること、学習に評価対象を使わず1取引日先を予測することを確かめる。

後続研究では、逐次更新または未使用期間の評価で、モメンタム・ボラティリティ・単純な時間帯別指標と比較する。売買戦略は、費用控除後リターン・損益、Sharpe、最大下落、ベータ・相関、回転率・エクスポージャー、ベンチマークとの差、試した運用規模を示す。

市場・銘柄・期間・価格調整・指標の期間を変える場合も、同じ実装に別の実験仕様を渡す。
