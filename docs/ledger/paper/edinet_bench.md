# EDINET-Bench：有報から不正・増益・業種を判定する

EDINET-Benchは、日本の上場企業の有価証券報告書から不正・増益・業種を別々に判定する。investor2では、不正検出と増益予測の公式ロジスティック回帰を財務要約から再現した。増益の正解率は**公式基準56.8%に対し、全件を増益と答えるだけで65.2%**。AAARTSとの直接比較は未実施。[論文](https://arxiv.org/abs/2506.08762)・[OpenReview](https://openreview.net/forum?id=Dxns0cj15A)

<a id="released-benchmark"></a>

## 公開データの範囲

| 課題 | 学習件数 | テスト件数 |
| :--- | ---: | ---: |
| 会計不正の検出 | 865 | 224 |
| 翌期の増益予測 | 549 | 451 |
| 16業種の分類 | 496 | — |

[公開データ](https://huggingface.co/datasets/SakanaAI/EDINET-Bench/tree/cf0bc74fb85cce99878f15426f8cf3ba750d0cba)は計2,585件。公開版の業種分類は学習データのみ。

investor2で業種分類を比較するときは、[固定分割の定義](../../../data/benchmarks/industry_prediction_frozen_split.json)に従い、その496件を開発用394件と評価用102件に分ける。下表は、不正検出と増益予測の再現結果。データの利用条件は[Public Domain License 1.0](https://huggingface.co/datasets/SakanaAI/EDINET-Bench#license)（2025年6月9日に変更）。

<a id="reproduced-result"></a>

## 再現した結果

| 課題 | 正解率 | F1 | ROC-AUC | 特徴量数 |
| :--- | ---: | ---: | ---: | ---: |
| 会計不正の検出 | 0.5848 | 0.5939 | 0.6761 | 110 |
| 翌期の増益予測 | 0.5676 | 0.6678 | 0.5612 | 105 |

増益のテスト451件のうち、実際に増益だったのは294件。全件を増益と答えると294÷451が正解率になる。モデルは正解率だけでなく、陽性クラスのF1と、判定閾値に依存しないROC-AUCでも比べる。[再現結果のJSON](../../research/results/edinet_bench_logistic/summary.json)

<a id="official-logistic-baseline"></a>

## 比較条件をそろえる

[公式実装](https://github.com/SakanaAI/EDINET-Bench/blob/797fbb50051c14b97ee2fd88595b0a3c12432058/src/edinet_bench/logistic.py)は、`summary` を指標×年度の列に展開する。「－」とnullは学習データの平均で補い、値が1種類以下の学習列を除く。テスト側も列をそろえ、`StandardScaler` で標準化し、既定の `LogisticRegression()` を学習する。出力は正解率・適合率・再現率・F1・ROC-AUC。

[再現スクリプト](../../../scripts/edinet_bench_logistic.py)は、[公式リポジトリ](https://github.com/SakanaAI/EDINET-Bench)のコミット `797fbb50051c14b97ee2fd88595b0a3c12432058`、実装のblob `37184505cd88d4bacdfa8576778da59dd32e434c`、データの版 `cf0bc74fb85cce99878f15426f8cf3ba750d0cba` を使用。

<a id="frontier-boundary"></a>

AAARTSの優劣は、同じ固定データ・課題・事前に定めた指標で直接比較して決める。公式基準の再現だけでは `BEAT`・`TIE`・`LOSE` は付かない。
