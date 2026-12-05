# GPT-4に財務諸表から利益の方向を予測させた研究

**論文は取り下げ済み。** Alex Kim、Maximilian Muhn、Valeri Nikolaevの *Financial Statement Analysis with Large Language Models* は、著者が結果を再現しようとした際に元データと分析の不整合を見つけ、2025年2月20日に取り下げた。「GPT-4がアナリストを上回った」という旧版の結果は、モデルの採用や投資判断の根拠に使わない。[arXivの取り下げ記録](https://arxiv.org/abs/2407.17866v3)・[共著者の説明](https://faculty.chicagobooth.edu/valeri-nikolaev/ongoing-research-projects)

## 研究が問うたこと

企業名や業界の説明を伏せた財務諸表をGPT-4に渡し、数値の変化や財務比率をもとに、次年度の利益が増えるか減るかを予測させた。比べたのは**増減の方向**で、利益額そのものではない。[取り下げ前の論文 v2](https://arxiv.org/abs/2407.17866v2)

この問いを調べ直すなら、予測時点で使えた財務データを固定し、AIと比較対象を同じ企業・年度で評価する。旧版の成績は比較基準に流用しない。
