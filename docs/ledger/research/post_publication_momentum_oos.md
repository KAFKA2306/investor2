# 公開後もモメンタムは効いたか

**1994〜2017年の米国株データでは、持続する優位性を確認できなかった。** 前半12年は年平均+10.11%、後半12年は-0.23%。全期間の年平均は+4.94%だが、95%区間にゼロを含む。

<a id="question"></a>
## 何を調べたか

[JegadeeshとTitmanの1993年3月の論文](https://doi.org/10.1111/j.1540-6261.1993.tb04702.x)で知られるモメンタムを、公開後の別期間で評価した。[Kenneth R. French Data Libraryの月次因子](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/Data_Library/det_mom_factor.html)は、直近1か月を除く過去2〜12か月のリターンで銘柄を分け、上位2ポートフォリオの平均から下位2ポートフォリオの平均を引く。

<a id="locked-protocol"></a>
## 固定した比較条件

- 公開年の途中を除き、1994年1月〜2017年12月の月次ロングショート収益を使用。中間点で1994〜2005年と2006〜2017年に分け、パラメータを探索せず評価した。
- 独立同分布を仮定したt値、6ラグのNewey–West t値、12か月ブロックで20,000回再標本化した区間を使った。

<a id="results"></a>
## 結果

| 期間 | 月数 | 年平均 | 年率変動率 | シャープ比 | 年複利 | 最大下落率 | Newey–West t |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1994–2017 | 288 | 4.94% | 17.32% | 0.29 | 3.40% | -57.42% | 1.33 |
| 1994–2005 | 144 | 10.11% | 18.29% | 0.55 | 8.74% | -31.31% | 2.29 |
| 2006–2017 | 144 | -0.23% | 16.22% | -0.01 | -1.68% | -57.42% | -0.04 |

全期間の年率換算した算術平均の95%区間は **-3.00%〜+12.01%**。

<a id="monthly-cost-sensitivity-full-oos"></a>
### 毎月一定の費用を差し引いた場合

全期間の月次リターンから仮の費用を引いた感応度。実際の取引費用の推計ではない。

| 月次控除 | 年平均 | 年複利 | シャープ比 |
|---:|---:|---:|---:|
| 0 bps | 4.94% | 3.40% | 0.29 |
| 10 bps | 3.74% | 2.17% | 0.22 |
| 25 bps | 1.94% | 0.35% | 0.11 |
| 50 bps | -1.06% | -2.63% | -0.06 |

<a id="verdict"></a>
## 採否

後半の年平均はマイナスで、最大下落率は-57.42%。指定したNewey–Westとブロック・ブートストラップで、全期間の平均がゼロと異なるだけの証拠は得られなかった。前半だけの成績では採用しない。

<a id="reproduction"></a>
## 再現

入力と[機械可読の結果](../../research/post_publication_momentum_oos.json)はリポジトリに保存済み。以下は当時の再現コマンドで、現行ツリーには2本目が参照するテストファイルがない。

```bash
python scripts/verify_post_publication_momentum.py \
  --input docs/research/data/ff_momentum_1994_2017.csv \
  --output docs/research/post_publication_momentum_oos.json

python -m pytest -q tests/test_post_publication_momentum.py
```

<a id="data-provenance"></a>
## データの出典

[取得元のCSV](https://github.com/lukaskoerber/Replication-Shrinking-the-Cross-Section/blob/main/Data/F-F_Momentum_Factor.csv)から1994年1月〜2017年12月を抽出した。取得元のGit blob SHAは `1541a5e303f7d1fdd76247c6a02a8a62130276c7`、このリポジトリのGit blob SHAは `4a8f6bb198d088689db4c94b39db6fa04b7b912c`。

<a id="limitations"></a>
## 何に使えるか

米国株の公開済み因子の評価であり、元のCRSPデータから各時点の銘柄を組み直した検証や、EDINET・J-Quantsの本番戦略の評価ではない。借株料・市場への影響・税・執行費は織り込んでいない。公式データには2017年より後もあるが、この結果の対象外。本番採否には別途固定して監査した新しい期間が必要。
