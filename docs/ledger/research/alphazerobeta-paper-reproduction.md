---
title: AlphaZeroBeta paper reproduction
status: executing
paper: arXiv:2607.18001v1
issue: 154
---

# AlphaZeroBeta：公開データでどこまで再現できたか

**公開データで実行は完了したが、仮説は棄却。論文の表4は未再現。** [論文の付録D](https://arxiv.org/html/2607.18001v1)に沿って実装し、既存のYahoo 8 ETFの固定データを使って、学習に使わなかった2024年の2区間で評価した。別のデータを足さず、モデルと実装の変更だけを比べるためだ。相関ペナルティを外した `lambda_corr=0` と同条件で比較した。[実行結果と論文との差](../../research/results/alphazerobeta_paper_reproduction/manifest.json)

<a id="disclosed-implementation-locked-here"></a>
## 論文に合わせた条件

| 項目 | 条件 |
| --- | --- |
| 売買と報酬 | 終値時点 `t` の判断に翌営業日 `t+1` の実現リターンを対応。行動を平均ゼロにし、L1の総エクスポージャーを1以下に抑える。報酬は `(rp-rm)/sigma_p - 0.5*corr(rp,rm) - 0.001*turnover`。ボラティリティと相関は60営業日で計算 |
| ネットワーク | 日次・週次・月次の各観測系列は100ステップ。Conv1dは32/64/64、カーネル8/4/3、ストライド4/2/1。GRUと方策・価値ヘッドの隠れ層は512、方策出力はTanh |
| PPO | gamma 0.99、GAE 0.95、clip 0.20、Adam 3e-4、エントロピー係数0.01、価値係数0.5、10エポック |
| 論文の評価設計 | 学習36か月、検証6か月、重複しない未使用期間での評価6か月。2014年1月〜2024年12月の22区間で、ばらつきを見るため各区間9回独立に初期化 |
| 論文の米国大型株コスト | 過去60日平均売買代金の月次順位で上位10%は片道5 bps、それ以外は15 bps。借株料は年30 bps |

<a id="current-public-execution"></a>
## 公開データで実行した範囲

512幅のモデルを使い、付録Dにならって1区間10反復・各200ステップで学習した。この実行は `public-surrogate`。論文の銘柄集合や22区間を使った成績ではない。

<a id="exact-result-reproduction-boundary"></a>
## 表4の再現に必要なもの

論文によると、本番コードとデータ連携は再配布できず、厳密な再現には履歴の価格・出来高・企業行動・マクロ指標・指数構成銘柄と、契約で利用できるBloomberg等の特徴量が要る。これらのデータ要件を満たすまで `exact-paper` は実行しない。[不足データ一覧](../../research/results/alphazerobeta_paper_reproduction/exact_paper_readiness.json)
