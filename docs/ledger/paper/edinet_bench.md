# EDINET-Bench：有価証券報告書で金融AIを比べる

EDINET-Benchは、日本の上場企業の有価証券報告書を使い、**会計不正の検出、翌期の増益予測、業種の分類**を別々に測る。investor2で再現済みなのは、財務要約だけを使う公式のロジスティック回帰。AAARTSとの直接比較は未実施。[論文](https://arxiv.org/abs/2506.08762)・[OpenReview](https://openreview.net/forum?id=Dxns0cj15A)

<a id="released-benchmark"></a>

## 公開データの範囲

| 課題 | 学習件数 | テスト件数 | 判定すること |
| :--- | ---: | ---: | :--- |
| 会計不正の検出 | 865 | 224 | 不正かどうか |
| 翌期の増益予測 | 549 | 451 | 利益が増えるかどうか |
| 業種の分類 | 496 | — | 16業種のどれに当たるか |

[公開データ](https://huggingface.co/datasets/SakanaAI/EDINET-Bench/tree/cf0bc74fb85cce99878f15426f8cf3ba750d0cba)は計2,585件。公開版の業種分類は学習データのみ。業種分類を比較するときは、独自に分けたテスト対象を明示する。データの利用条件は[Public Domain License 1.0](https://huggingface.co/datasets/SakanaAI/EDINET-Bench#license)（2025年6月9日に変更）。

<a id="reproduced-result"></a>

## 再現した結果

| 課題 | 正解率 | F1 | ROC-AUC | 特徴量数 |
| :--- | ---: | ---: | ---: | ---: |
| 会計不正の検出 | 0.5848 | 0.5939 | 0.6761 | 110 |
| 翌期の増益予測 | 0.5676 | 0.6678 | 0.5612 | 105 |

増益予測のテスト451件のうち、増益は294件。全件を「増益」と答えた場合の正解率は65.2%（294÷451）で、公式の比較基準の56.8%を上回る。正解率とあわせて、陽性クラスのF1と、分類の閾値を固定しないROC-AUCも見る。[再現結果のJSON](../../research/results/edinet_bench_logistic/summary.json)

<a id="official-logistic-baseline"></a>

## 比較条件をそろえる

[公式実装](https://github.com/SakanaAI/EDINET-Bench/blob/797fbb50051c14b97ee2fd88595b0a3c12432058/src/edinet_bench/logistic.py)は、`summary` の指標と年度を数値列に展開し、「－」とnullを欠損として扱う。学習側の平均で欠損を埋め、異なる値が1種類以下の学習列を除き、テスト側の列をそろえる。`StandardScaler` で標準化し、既定設定の `LogisticRegression()` を学習する。正解率・適合率・再現率・F1・ROC-AUCを出す。

[再現スクリプト](../../../scripts/edinet_bench_logistic.py)は、[公式リポジトリ](https://github.com/SakanaAI/EDINET-Bench)のコミット `797fbb50051c14b97ee2fd88595b0a3c12432058`、実装のblob `37184505cd88d4bacdfa8576778da59dd32e434c`、データの版 `cf0bc74fb85cce99878f15426f8cf3ba750d0cba` を使用。

<a id="frontier-boundary"></a>

AAARTSの優劣は、同じ固定データ・課題・事前に定めた指標で直接比較して決める。公式基準の再現だけでは `BEAT`・`TIE`・`LOSE` は付かない。
