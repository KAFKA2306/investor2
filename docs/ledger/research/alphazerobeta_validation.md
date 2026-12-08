<a id="alphazerobeta--aaarts-independent-validation-contract"></a>
# AlphaZeroBeta｜相関ペナルティの効果を独立に確かめる

<a id="decision"></a>
**2024年の固定銘柄・未使用2区間では仮説を棄却。** 相関ペナルティを入れても、費用控除後のSharpeは改善せず、相関の絶対値も採用基準を超えました。[検証結果](results/alphazerobeta_2024/SUMMARY.md)はこの銘柄・期間での結論です。[論文と同じデータでの再現](alphazerobeta-paper-reproduction.md)とは分けます。

## 採用を決める条件

<a id="evidence-boundary"></a>
[事前登録](../../../data/hypothesis_lab/hypotheses/alphazerobeta_market_neutral_v1.json)に従い、相関ペナルティ `lambda_corr=0.5` と、外した `lambda_corr=0` を、同じ銘柄・期間・モデル・シード・費用で比較します。

- 学習・調整に使っていない6か月区間が2つ以上必要です。未使用区間が重なる、または比較する日付が違う場合は停止します。GPUで1区間を実行できても、実行可能性の確認までです。
- 費用は片道15 bps・借株料年100 bpsを主条件とし、事前に定めた費用の幅でも結果を見ます。リターンは凍結した入力と保存した重みからCPUで再計算します。
- 相関の絶対値が0.15以下で、ペナルティなしより小さく、費用控除後Sharpeが高いことが採用条件です。ネットの絶対値は1e-6以下、グロスは数値誤差を除き1以下。全条件を通れば `confirm`、2区間未満なら `feasibility_only`。
- 当時の指数構成を確認できなければ、固定した銘柄だけの結果と明示し、その条件も満たせなければ実行可能性の確認に留めます。

<a id="verified-source-facts"></a>
## 原著で固定した設定

[Belyakov, arXiv:2607.18001v1](https://arxiv.org/abs/2607.18001v1) はネット投資額をゼロ、グロスを1以下にし、報酬にリスク調整後の超過収益、ベンチマーク相関、L1売買回転を使います。

| 項目 | 設定 |
| --- | --- |
| 報酬 | 相関の係数0.5、回転の係数0.001。ボラティリティと相関は60営業日 |
| 学習 | CNN–GRU、Recurrent PPO。gamma 0.99、GAE 0.95、clip 0.20、学習率3e-4、10エポック、観測窓100 |
| 時系列 | 学習36か月、検証6か月、未使用の評価6か月。6か月ずつ進め、区間ごとに重みを初期化。原著の2014〜2024年は22区間、各9初期化 |

原著の全コードや契約データは再配布されません。使えるデータで仕組みを確かめる範囲は[出典と利用条件の記録](../../research/data/alphazerobeta_arxiv_2607_18001_2026-08-22.json)に残しています。

<a id="aaarts-implementation"></a>
<a id="local-commands"></a>
## 手元のデータで実行する

GPUを使うのはPPOの学習だけです。入力の固定、区間の設定、モデル構築、集計はCPU。ポジション制約と報酬は [alphazerobeta.py](../../../src/research/alphazerobeta.py) にあり、`numpy`、`pandas`、`torch` を使います。

1. 手元の価格・指数CSVから分析用入力を固定します。

```bash
PYTHONPATH=. uv run python scripts/alphazerobeta_prepare.py \
  --prices-csv /path/to/prices.csv \
  --benchmark-csv /path/to/benchmark.csv \
  --universe-cutoff YYYY-MM-DD \
  --max-assets 32 \
  --output cache/alphazerobeta/jp32.npz
```

2. 1区間のGPU学習を実行します。対照は同じコマンドに `--lambda-corr 0` を加え、出力先を分けます。

```bash
PYTHONPATH=. uv run python scripts/alphazerobeta_train.py \
  --dataset cache/alphazerobeta/jp32.npz \
  --test-start YYYY-MM-DD \
  --test-end YYYY-MM-DD \
  --fold-index 0 \
  --device cuda \
  --output docs/research/results/alphazerobeta_gpu_fold0.json
```

3. 各重みの成績をCPUで再計算します。

```bash
PYTHONPATH=. uv run python scripts/alphazerobeta_evaluate.py \
  --dataset cache/alphazerobeta/jp32.npz \
  --weights docs/research/results/alphazerobeta_gpu_fold0.weights.npz \
  --output docs/research/results/alphazerobeta_gpu_fold0.audit.json
```

4. 未使用の2区間以上で、主設定と対照がそろってから比較します。

```bash
PYTHONPATH=. uv run python scripts/alphazerobeta_compare.py \
  --dataset cache/alphazerobeta/jp32.npz \
  --primary-weights primary_fold0.weights.npz primary_fold1.weights.npz \
  --ablation-weights ablation_fold0.weights.npz ablation_fold1.weights.npz \
  --output docs/research/results/alphazerobeta_comparison.json
```

<a id="openclaw-boundary"></a>
実行には固定した市場データが必要です。見つからなければ停止し、代替データや変更した採用条件で同じ検証として扱いません。旧OpenClaw経路は[廃止済み](https://github.com/KAFKA2306/agent-resources/commit/28c05dfabf624a7796b1bead2c0fde7436a8409e)。データやGitHub権限は実行側の既存契約に従い、実証結果の統合と本番公開は別に扱います。
