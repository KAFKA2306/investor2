<a id="aaarts-scientific-rigor--narrative-to-financial-verification-framework"></a>
# AAARTS｜開示の主張を財務で確かめ、予測を反証する

論文を書く担当、売買シグナルを作る担当、成績を測る処理を分ける。開示の文章は財務上の条件で照合し、残ったシグナルを未使用のデータで評価する。ここでは評価手順を定める。

<a id="1-paradigm-shift-truth-seeking-vs-success-reporting"></a>
## 評価する前にデータを分ける

- 論文執筆・シグナル生成・成績評価は独立した実行環境で行い、記憶を共有しない。成績が良く見える比較対象やデータだけを抜き出さない。
- 評価担当は、生成された投資仮説を棄却できる根拠を先に探す。誤りの内訳と統計的な検定の両方を残す。
- テストデータは読み取り専用にする。プロンプト・設定値の調整には学習・検証データだけを使う。「F1 = 0.9」などの目標に合わせてテスト結果から調整を繰り返さない。

<a id="2-narrative-to-financial-consistency-verification-nfcv"></a>
## 開示の文章と財務の整合を採点する（NFCV）

<a id="21-mathematical-formulation-of-claims"></a>
### 主張を四つの項目に分ける

MD&A（経営者による分析）の主張 $C_k$ を、種類・方向・大きさ・期間で表す。

$$C_k = \langle \text{Type}, \text{Direction}, \delta, \tau \rangle$$

| 項目 | 値 |
| --- | --- |
| 種類 | 成長、効率化、投資、事業再編、リスク |
| 方向 | 拡大 $+1$、縮小 $-1$ |
| 大きさ | $\delta \in (0, 1]$ |
| 予測期間 | $\tau \in \{T+1, T+2\}$（会計年度） |

<a id="22-the-accounting-constraint-graph-acg"></a>
### 関係する財務項目の変化を照合する

会計制約グラフ（ACG）は、貸借対照表（BS）・損益計算書（PL）・キャッシュフロー計算書（CF）の指標を点、複式簿記などの会計関係を辺とする有向グラフ $G = (V, E)$。主張ごとに関連指標 $V(C_k) \subset V$ を選び、前期からの変化を見る。

$$\Delta M_i = M_i(T) - M_i(T-1)$$

<a id="constraint-rules-examples"></a>
#### 照合の例

- **強い売上成長の主張**：売上が増えても、営業CFが増えず、売掛金の増加が売上の増加を上回る場合は矛盾候補（Speculative Noise）とし、仮説を減点する。成長の整合スコア $S_{\text{growth}}$ は、売掛金と営業CFの変化で評価する。
- **設備購入による能力増強の主張**：有形固定資産（PP&E）の増減と設備投資（CapEx）の増減を使い、次の条件を照合する。

$$\Delta \text{Property, Plant, and Equipment (PP\&E)} + \Delta \text{Capital Expenditures (CapEx)} > 0$$

PP&Eが横ばいでCapExが減少する場合、この手順では能力増強の主張を棄却する。

<a id="23-the-consistency-score"></a>
### 主張ごとの点を平均する

$\Phi$ は会計上の条件を満たした主張を $+1$、矛盾する主張を $-1$ とする。全主張の平均が $0.2$ 未満なら、そのシグナルをポートフォリオの候補から外す。

$$S_{\text{NFCV}} = \frac{1}{|C|} \sum_{C_k \in C} \Phi(C_k, G(T))$$

<a id="3-strict-evaluation-protocol--statistical-significance"></a>
## 予測力を未使用のデータで評価する

<a id="31-bootstrap-confidence-intervals"></a>
### 信頼区間で数値のみのモデルと比べる

Accuracy（正解率）、Precision（適合率）、Recall（再現率）、F1に、2,000回の再標本化で求めた95%ブートストラップ信頼区間を付ける。

$$CI_{95\%} = \left[ q_{2.5\%}(\Theta^*), q_{97.5\%}(\Theta^*) \right]$$

文章と数値を使う統合モデルと、数値のみの比較モデルで信頼区間の幅の50%を超えて重なる場合、この手順では文章の寄与を「統計的に限定的」と扱う。

<a id="32-hypothesis-refutation-via-permutation-testing"></a>
### ラベルを並べ替えたときの成績と比べる

正解ラベル $Y$ を10,000回並べ替えて正解率の分布を作り、元の正解率以上が出る頻度から経験的な $p$ 値を計算する。クラスの偏りだけで得られる成績かを調べる。この検定の通過条件は $p < 0.05$ とする。

$$p = \frac{1 + \sum_{p=1}^{N_p} \mathbb{I}(\text{Acc}(Y^{(p)}, \hat{Y}) \ge \text{Acc}(Y, \hat{Y}))}{1 + N_p}$$

<a id="4-systematic-error-analysis-protocol"></a>
## 誤りの種類から次の改善を決める

| 誤り | 確認すること | 改善候補 |
| --- | --- | --- |
| 偽陽性（第I種） | 営業CFが悪化しているのに、成長をうたう文章を運転資本と照合せず採用していないか | キャッシュフローに関わる $S_{\text{NFCV}}$ の閾値を厳しくする |
| 偽陰性（第II種） | 慎重な日本語表現だけを根拠に、研究開発の高い成果を見落としていないか | 「検討を進める」など、敬語や留保表現の重みを調整する |
| 業種による偏り | 設備投資・在庫など、一般企業向けの制約をそのまま金融機関に当てていないか | 銀行の純金利マージンなど、業種別の会計制約を使う |
