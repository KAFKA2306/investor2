# AlphaEvolve：採点できる問題で、プログラムを探索する

Google DeepMindのAlphaEvolveは、Geminiが既存のコードから候補を作り、別の評価器が実行結果を採点する。良い候補を次の探索の材料にする。人が決めるのは、何を良い結果とみなすかと、その測り方。[論文](https://arxiv.org/abs/2506.13131)・[alphaXiv日本語版](https://www.alphaxiv.org/abs/2506.13131?lang=ja)

行列計算の例では、4×4の複素行列同士を48回のスカラー乗算で掛ける手順を見つけた。この条件で、1969年のStrassenの手法を56年ぶりに改善した。[Google DeepMindの発表](https://deepmind.google/blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/)

investor2に持ち込むなら、財務データを使う予測式の生成と採点を分ける。探索中の成績が良くても採用は決めず、探索に使っていない期間で、同じ取引費用を引いた比較対象を上回るかを見る。
