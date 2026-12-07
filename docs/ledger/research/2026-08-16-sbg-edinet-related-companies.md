# ソフトバンクグループ：開示表からAIインフラ関連会社をたどる

[2026年3月末のデータ](../../research/data/sbg_related_companies_edinet_2026-08-16.json)には、有価証券報告書の表に**社名が載る33社（国内17社・海外16社）**を収録した。報告書は表のほかに1,217社あると記しており、このデータはグループ全体の名簿ではない。[有価証券報告書（第46期）「関係会社の状況」](https://group.softbank/media/Project/sbg/sbg/pdf/ir/financials/security_reports/securities_report_q4fy2025_01_ja.pdf#page=11)

会社名、所在地、事業、議決権、国、法人番号、確認済みのEDINET・証券コードから、Arm、Ampere、Energy Global、Graphcore、Roze AIや国内子会社を同じ基準日で探せる。[SB EnergyとAIインフラの仮説（PR #103）](https://github.com/KAFKA2306/investor2/pull/103)の再評価に使う。

提出者はソフトバンクグループ株式会社（EDINETコード `E02778`、証券コード `99840`）。[EDINET書類 `S100YGH5`](https://disclosure2.edinet-fsa.go.jp/WZEK0040.aspx?S100YGH5)と取得時点は[入力台帳](../../../data/input_ledger/snapshot_catalog.ndjson)からたどれる。提出者コードを個別に照合した国内会社は8社。`edinet_code: null` は未確認を表す。
