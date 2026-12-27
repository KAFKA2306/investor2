<!-- 生成物。手で編集しない。ontology/project.yaml の repo_disposition を直し、`task ontology:map` で再生成する。 -->

# リポの処分の台帳

investor2 の旧リポ・旧フォルダ・派生データについて、処分（残す・統合・アーカイブ・非公開化・履歴の書き換えのみ・削除・判断待ち）、根拠（e 番号）、実施分、使用先、現在の状態、残りの対応を示す。
各項目の正本は `ontology/project.yaml` の `repo_disposition`。「不明」は未確認、「未使用」は使われていないと確認できたものだけ。

スキーマの確認時点: 2026-12-28。根拠: Item 458 の処分表（事実、2026-12-28 版）、2026-12-28 の GitHub の visibility と archive（gh で確認）、オーナーの決定（e8825、決定 1〜5）。

個人の値は含めない（名前、アドレス、ハッシュ、ユーザー名を含むパス、非公開の置き場の内容、口座や取引の値、鍵の値）。

## 決定（Item 458）

1. AutoPhotogrammetry と boothitemmanager は非公開にした。押し直し（履歴の書き換え）は保留。履歴に旧アドレスが残る。
2. kakeibo は非公開にした。
3. 本人の旧名の作者（21 リポ）と、yt3 の旧アドレス入りのコミットメッセージ（11 件）は、公開のまま残す（記録する）。
4. noreply でない別のアドレス（29 種、16 リポ）は、自分のものだけ消す。どれが自分のものかは未決（オーナーの指定待ち）。
5. Item 593 の「yt3 の作者名は 0 件」の記録は再現しない（原因は未確定）。

## 補足

- 表 A は 32 行、表 B は 20 行、表 C は 3 行（計 55 行）。行の内容は処分表の事実を、決定 1〜5 と 2026-12-28 の GitHub の状態で更新した。
- 「使用先」の「未使用」は、使われていないと確認できたものだけに使う。確認できないものは「不明」とする。
- 決定 3 の「約 3,200 commit」は、再走査の数え方（既定ブランチで旧名の作者に一致する commit は約 1,500）とも、作者名の一致の数え方（約 4,900）とも一致しない。数え方は未確認（確認点）。
- 個人家計系の repository は名称を記載しない（finance_map の personal-finance-repository と同じ扱い）。
- Orca の登録のうち実体の無いものは変更していない（オーナー判断）。

## 表 A: finance 系（統合・アーカイブ・非公開化・判断待ちの対象）

| 名前 | 以前の役割 | 処分 | 根拠 | 実施分 | 使用先 | 現在の状態 | 残りの対応 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| investor | 旧世代の投資データ正本（公開）。検査・週次研究・SQL は investor2 へ移行 | アーカイブ | e7172、e7251、e8553、e8581、e8608、e8825 | 検査 5 件、週次研究、SQL を investor2 へ移行（PR #478、#482、#484、#486〜#492）。archive 済み。履歴の書き換え（作者とコミッターのメールのみ。署名付き 25 件の署名が外れた）。Issue #38 にコメントして close。 | 使用先: investor2 の seed の出典名（db/company_intelligence/003_seed.sql、dbt/investor2/seeds/company_intelligence_source.csv）、investor2 の docs と ontology。実行時の clone 参照は 0 件。 | 公開・archived（既定 main、open PR 0）。Pages は配信中。 | 鍵らしい値 1 件（履歴のみ。値は記録しない）の失効はオーナーの作業（未確認）。決定 3 の旧名の作者は公開のまま残す。 |
| investor2 | 統合先（正本）。dbt/investor2、finance 地図、ADR | 残す | e5772、e5834、e7172、e7644、e8523 | 統合の移行（PR #486、#487）、検査（#488〜#492）、ADR 006（#493）、地図（#494、#503、#504、#506、#518〜#520）、dbt build の CI（#495）、連絡先の除去（#496、#498）、参照の修正（#499、#500）、lorcana 行（#508）。履歴は書き換えていない。 | 使用先: investor2 main（dbt build PASS=217、CI 緑）。地図は generated/finance-map と docs/ledger/data-map.md。 | 公開・未アーカイブ（既定 main）。 | 既定ブランチの旧アドレス 104 件は残す（履歴は書き換えない）。dexter-jp の remote の記録（不明）を補正する（未了、e8057）。 |
| finAnalist | 企業財務 UI（statements.html） | 残す | e5830 | README の注記（PR #26）。 | 使用先: investor2 の ARK 関連（.github/workflows/ai-economics-source-health.yml、api/v1/ark-big-ideas/ の JSON など、URL 参照 18 件）。 | 公開・未アーカイブ（既定 main、open PR 0）。 | 鍵様の値は Item 470 で取り消し（処分表の記録。再確認なし）。 |
| finBI | 財務の statements（finAnalist と重複） | アーカイブ | e5830、e7711 | archive（2026-12-25）。移行はしない。 | 使用先: finAnalist の statements.html（統計ビューの入口、処分表の記録）。investor2 の ontology に名前の参照 1 件（参照内容は未確認）。 | 公開・archived（既定 main、open PR 0）。 | Item 593 の旧アドレス 2 件の記録は、再走査（既定ブランチ 0 件）と食い違う（確認点）。履歴の書き換えは未実施（Item 593 で保留）。 |
| 個人家計系の repository（名称は記載しない） | 個人の財務記録（家計の正本）。Item 46 の月次締めで扱う | 非公開化 | Item 459、e7962、e7964、e7975 | 公開範囲を非公開に変更（Item 459）。個人データを非公開の置き場へ複製し、件数と照合した。履歴は書き換えない（e7964）。 | 使用先: Item 46 の月次締め（処分表の記録）。investor2 からの参照は 0 件（完全一致）。 | 非公開（PRIVATE、未アーカイブ、既定 main、open PR 0）。 | 公開されていた期間の履歴に個人データの行が残る（履歴は残す、e7964）。 |
| tokenized_assets | 日次の個別データ（約 31,000 件）。月次 JSONL に集約 | 残す | e6992、e7825、e7830 | 月次 JSONL への集約と、収集の月次追記（PR #14）。未マージの作業ブランチ 2 件を退避してから削除（HTTP 204）。PR #13 は閉じたまま。 | 使用先: investor2 の ARK 関連（scripts/build_ark_cross_theme.py、api/v1/ark-big-ideas/evidence-matrix.json など）。 | 公開・未アーカイブ（既定 main、open PR 0）。 | 定時 20:40 UTC 枠の遅延理由は未確認（e6992）。bot の commit は push 時の gitleaks 検査を受けない（e6992）。 |
| space_launches（旧名 trahist、同じリポ） | 宇宙打ち上げデータ。trahist と統合し、入口を一本化 | 統合 | e7622、e7644、e7687、e8548、e8825 | 入口を一本化。PR #32（JWT 形式の値を伏せ字に、連絡先を除去、sanitize の規則を追加）。履歴の書き換え（個人のアドレス、第三者の鍵らしい値と連絡先を除去。e7687、群 C の書き換え e8548）。Issue #31、#33 は close。 | 使用先: investor2 の ARK カタログ（api/v1/ark-big-ideas/ 配下、repository-coverage.csv、evidence-matrix.json）が参照（完全一致）。日次収集（05:20 JST）が稼働中。 | 公開・未アーカイブ（既定 main、open PR 0）。 | 旧アドレスを含む refs/pull/* 120 件は GitHub の仕様で書き換えられず残す（e8523）。決定 3 の旧名の作者は公開のまま残す。 |
| kafin3 | マルチオミクスの研究系統（金融ではない） | アーカイブ | e7822、e7825、e7832 | 財務の統合から外し、アーカイブ（2026-12-27）。開いている PR 0 件。 | 使用先: investor2 の ARK repository-coverage（docs/ledger/ark-big-ideas/repository-coverage.md、scripts/build_ark_repository_coverage.py、data/input_ledger/snapshot_catalog.ndjson）に名前あり。 | 公開・archived（既定 main、open PR 0）。 | Item 593 の旧アドレス 28 件の記録は、再走査（既定ブランチ 0 件）と食い違う（確認点）。作者名の書き換えの記録は見当たらない（確認点）。 |
| know | 旧世代の知識メモ（因果証拠の ontology） | 非公開化 | e7764、e7796、e7822、e7837、e8825 | 非公開にした（e7822）。履歴から個人のブックマーク書き出し 1 件を除去（e7796、既定を含む 18 head）。investor2 の参照を「参照不可」に修正（PR #500）。Issue #28 は close。Pages は停止（API 404）。 | 使用先: investor2 の README.md と ontology/project.yaml（参照不可と明記）。実行時の参照は 0 件（e7837）。 | 非公開（PRIVATE、未アーカイブ、既定 main、open PR 0）。 | GitHub の PR 参照に書き出しを含む commit 2 件が残る（扱いは未決、確認点 9）。他リポの文書リンク 5 件が切れている（直すかは未決、e7837）。決定 4 の別のアドレス 3 種（未決）。 |
| nonfarmpayroll（旧名 payrollstats） | 米雇用統計（BLS）の固定コピー | 残す | e7940、e8033、Item 601 | ローカルの mirror を削除（e7940）。作者の識別子 1 件を既定以外の 22 ブランチから消去（Item 601、e8033）。 | 使用先: investor2 の data/input_ledger/source_registry.d/nonfarmpayroll_archive.json、dbt/investor2/models/sources.yml、dbt/investor2/models/staging/（stg_nonfarmpayroll__*）。履歴の「参照 0 件」（e7940）とは食い違う（確認点）。 | 公開・archived（既定 main、open PR 0）。 | refs/pull/* 21 本に旧コミットが残る（GitHub の仕様で書き換えられない）。統合は wave 2（Item 601）。 |
| aschenbrenner | 担当 bot の公開リポ（データと dbt の部分） | 残す | e8523、e8689、e8769 | 読み取りの監査のみ。データと dbt は移していない。公開物と公開状態は変えていない（e8689）。 | 使用先: investor2 の ontology/project.yaml、docs/ledger/data-map.md、generated/finance-map（所在の記録。4 件に名前あり）。リポ内の dbt の参照は静的監査の記録のみ（未実行）。 | 公開・未アーカイブ（既定 main、open PR 0）。 | 統合は見送り（bot が移動を保留と返答、e8769）。監査中に作業フォルダで git status を 1 回実行した（index が変わった可能性は未確認）。 |
| nk225seasonality | 日経平均の季節性検証 | 残す | e7765、e7781、e8523、e8600、e8825 | 履歴の書き換え（メールと署名。群 D、e7781）。署名付き 17 件の署名が外れた（e8600）。ローカル checkout は削除（pure mirror）。 | 使用先: investor2 の ontology/project.yaml と generated/finance-map（3 件）。実行時の参照は未確認。 | 公開・未アーカイブ（既定 main、open PR 0）。 | 再利用の確認が済むまで残す（GitHub 側の archive はしない）。決定 3 の旧名の作者は公開のまま残す。決定 4 の別のアドレス 1 種（未決）。 |
| econalert | マクロ系列（etf が参照） | 残す | Item 601、e8017 | JSONL 化のパイロット（PR #510、merge 済み）。investor2 に月次 JSONL の取り込みあり。 | 使用先: investor2 の AGENTS.md（マクロ系列の参照先）、Taskfile.yml、api/v1/ark-big-ideas/（32 件に URL 参照）。 | 公開・未アーカイブ（既定 main、open PR 0）。 | PR 510 の所属リポは履歴に無い（確認点）。dbt と地図への取り込みは次の PR（Item 601）。 |
| Electricity | 電力データ観測（EIA の月次 JSONL） | 残す | Item 601、e8017 | oil.csv の除去（PR 32 と 33、merge 済み、Item 601）。 | 使用先: investor2 の ARK カタログ（api/v1/ark-big-ideas/ など 20 件に URL 参照）。 | 公開・未アーカイブ（既定 main、open PR 0）。 | リモートの作業ブランチ 2 本の後始末が未了（バックアップを取ってから消す、e8017）。 |
| uranium | ウラン観測（IAEA PRIS） | 残す | e5772、Item 601 | repo 側の実施分なし。investor2 側には月次 JSONL の取り込みが完了（ontology の external_import_contracts）。 | 使用先: investor2 の ARK カタログ（20 件に URL 参照）。 | 公開・未アーカイブ（既定 main、open PR 0）。 | repo 側の整理は未着手（Item 601）。 |
| mstr | investor2 を参照する観測（旧履歴の CSV と JSON を月次 JSONL に取り込み済み） | 残す | e5772、e7423、Item 601 | repo 側の実施分なし。investor2 側の取り込みは完了（ontology の external_import_contracts）。 | 使用先: investor2 の ARK カタログ（20 件に URL 参照）。 | 公開・未アーカイブ（既定 main、open PR 0）。 | 個人情報の走査で 1 件が一致（誤検出の可能性。未確認、e7423）。 |
| NVII | GitHub 側で dbt を導入済みの唯一のリポ（W-C 監査） | 残す | e5830 | 実施分なし。 | 不明（investor2 からの URL 参照は 0 件。完全一致）。 | 公開・未アーカイブ（既定 main、open PR 0）。 | 整理の方法は未決（オーナー判断）。 |
| semiconductor-earnings-model | 半導体 50 社の決算正本（Pages 公開中。Item 422 で進行中） | 残す | e5830、e7389、Item 422 | 実施分なし。公開 HEAD の generic-api-key 1 件は誤検知と判断（e7389）。 | 使用先: kafka2306.github.io/semiconductor-earnings-model/（Pages）。investor2 の ARK カタログ（38 件に URL 参照）。 | 公開・未アーカイブ（既定 main、open PR 0）。 | 旧 cross-repository の publisher 権限の除去（issue 147、未了）。 |
| etf | ETF・投信・ARK の正本（版付き成果物） | 残す | e5830 | 処分表の完了の記録（CI 記録あり）。 | 使用先: investor2 の AGENTS.md（指数・ETF 価格の正本）、api/v1/ark-big-ideas/（10 件に URL 参照）。 | 公開・未アーカイブ（既定 main、open PR 0）。 | なし。 |
| 個人家計系の repository（名称は記載しない） | 家計の CSV 整形ツール（個人の財務記録とは未接続） | 非公開化 | e5834、e8825 | 非公開にした（決定 2、e8825）。未 push の commit 1 件を bundle と patch に保存し、検証した（非公開の置き場）。 | 不明（investor2 からの参照は 0 件。別の個人家計系 repository 側の参照は未確認）。 | 非公開（PRIVATE、未アーカイブ、既定 main、open PR 0）。 | 個人データの有無は未確認（処分表の確認点）。境界の一本化は Item 46 の後（e5834）。決定 4 の別のアドレス 1 種（未決）。 |
| dexter-jp（GitHub: edinetdb/dexter-jp。KAFKA2306 のリポではない） | 外部 clone（EDINET 関連） | 判断待ち | e8057、e8060 | 個人データ 2 件を非公開の置き場へ退避（一致を確認）。ローカル clone を縮小。 | 使用先: investor2 の ontology/project.yaml と generated/finance-map（3 件）。 | 外部の公開リポ（edinetdb/dexter-jp、既定 main、fork ではない）。ローカル clone は縮小済み。 | investor2 の「remote 不明」の記録を補正する（未了、e8057）。私的アーカイブは現状維持（e8060）。 |
| worldmonitor（外部 clone） | 外部 clone（Item 439 で扱う） | 判断待ち | Item 439 | 実施分なし。 | 使用先: investor2 の ontology/project.yaml と generated/finance-map（3 件）。 | 外部 clone。remote は外部の公開リポ（koala73/worldmonitor。ontology の記録）。KAFKA2306 配下には無い（gh で確認）。 | 処分は Item 439 で判断（隔離削除の候補。作業ツリーに未コミットの変更 9 件）。 |
| mitsui-commodity-prediction-challenge（Kaggle 競技） | Kaggle 競技のリポ（Item 441） | 判断待ち | e8057、Item 441 | 実施分なし。 | 使用先: investor2 の docs/ledger/data-map.md と ontology/project.yaml（2 件）。 | ローカルのみ（GitHub の KAFKA2306 に無い、gh で確認）。 | ロックファイルが無く、uv sync は再現できない（e8057）。.venv（約 1.3 GB）は残す。 |
| expense（GitHub: fork・archive。既定ブランチは develop） | 記録なし（処分表は Item 440 で扱うと記載） | アーカイブ | e8017、e8028、e8033、Item 440 | main は復元しない（e8028）。main の bundle を repo の外に保管し、検証済み（e8017）。 | 不明（investor2 の ontology と data-map に名前の参照 2 件。「未使用」の記録は確認範囲が書かれていない）。 | 公開・archived（fork。既定 develop。main は GitHub に無い）。 | main が消えた時期と経緯は未確認。ローカルの未コミット 3 件（処分表の記録）。 |
| lorcana（非 Git、TCG。金融の外） | ホーム直下の非 Git フォルダ（金融の作業ではない） | 削除 | e7975、e7988、e8003 | 9 ファイル（約 6.6 MB）を repo の外に退避（SHA-256 で照合）後、ローカルの複製を削除。地図の行は PR #508。 | 不明（削除済み。退避した 9 ファイルの参照は未確認。地図の行のみ）。 | 削除済み（GitHub に無し、Orca の登録なし）。 | 退避した 9 ファイルは、不要になればオーナーが消す（e7988）。 |
| 非 Git の原本フォルダ 2 件（個人データ。名称は記載しない） | 非 Git の原本フォルダ（個人データ） | 非公開化 | e7931、e7940、e7942 | 125 件をハッシュで照合（55 件は非公開の置き場の一覧と一致、70 件は別名で非公開の置き場の docs 配下に一致）。finance 直下から削除（e7931、e7942）。 | 使用先: 非公開の置き場（docs 配下）へ移動（e7942）。元の参照（コード・設定）は未確認。 | 非 Git。finance 直下には無い。Orca の登録なし。内容は記録しない。 | 元の参照（コード・設定）の確認は未実施。 |
| dashboard（非 Git、Koyfin の自動化） | 非 Git の自動化（金融の外） | 判断待ち | e5830 | node_modules を削除（処分表の記録。対応する履歴の event は無い）。 | 不明（確認していない）。 | 非 Git。Orca の登録なし。 | 成果物（約 1.4 MB）は残す。残りの扱いは未決（オーナー判断）。 |
| logs（finance 直下）・logs/cache/marketdata.sqlite | 市場データのキャッシュ（Git の外）。D 側の cache と内容が重複 | 削除 | e8089、e8117、e8119 | marketdata.sqlite（約 143 KB）をリポの外に退避（サイズと SHA-256 で照合、取得時刻を保持）後に削除。487 行は D 側の cache と内容が一致（取得時刻のみ異なる）。空の logs/cache と logs、複製を削除。 | 不明（このファイルを読むプロセスは無いと確認。コード上の参照の網羅は未確認）。 | 削除済み。Orca の登録なし。 | 書き手は不明（e7950、e8147）。 |
| ローカル派生 cache（marketdata.sqlite、約 223 MB） | investor2 の ts-agent の既定の出力先（派生） | 削除 | e8523、e8606、e8221 | バックアップの SHA-256 と行数（株価 855,563、財務 16,252）を照合してから削除（e8606）。生データは残す。 | 使用先: investor2 の ts-agent（cache_providers.ts、runtime_config.ts（既定値）、pipeline_orchestrator.ts、unified_market_data_gateway.ts）。手動実行（bun src/index.ts）のみで、定時の経路からは実行されない（e8221）。 | ローカル（削除済み）。 | 書き手は見つかっていない（e8147）。runtime_config.ts の既定値は、この cache の場所のまま（未変更）。 |
| ローカル派生 cache 群（残り） | 派生 cache（元データから再構築できないものを含む） | 残す | e8523、e8688、e8778、e8802 | 空に近い派生 DB 2 件を削除（バックアップの SHA-256 一致を確認、e8778）。残す 18 件: 元データにも再取得にも無い 4 件（約 91 MB）と、判断待ちから残すに変えた 14 件（約 2.37 GB、e8802）。 | 不明（書き手が見つからない 4 件を含む。e8688）。 | ローカル。cache 配下の symlink 1 件を含む。 | 書き手が不明のもの（4 件）の確認は未了（e8688）。地図の注記は「不明」（e8778）。 |
| ローカル生データ（J-Quants の CSV、2017〜2022） | 生データ（取得の元） | 残す | e8523 | 実施分なし。 | 不明（派生 cache との対応は未確認。e8147）。 | ローカル（直下 17 ファイル、jquants 24 ファイル、約 1.37 GB）。 | 派生 cache との対応の確認は未了。地図の再構築手順は「不明」。 |
| finance-dbt-host（investor2 の作業 worktree） | Item 458 の W-A の作業場所（worktree） | 削除 | e5834、e7931、e7936 | リポの外に退避（5 ファイル、検証済み）後に worktree を削除（e7931）。引用符 1 文字だけの未追跡ファイル（中身なし）は退避から削除（e7936）。 | 不明（退避した ignored の data ファイル 1 件の参照は未確認）。 | 削除済み（worktree 登録なし）。 | 退避先のデータ（1 件）の扱いは未決。 |

## 表 B: 履歴の書き換えのみ（個人のアドレスの書き換え対象。finance 系の外）

| 名前 | 以前の役割 | 処分 | 根拠 | 実施分 | 使用先 | 現在の状態 | 残りの対応 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| yt3 | 記録なし（処分表に無い） | 履歴の書き換えのみ | e8523、e8553、e8825 | 既定ブランチの旧アドレス（メール）を書き換え（force-with-lease）。タグ 45 本を書き換え。Dependabot の PR 2 件が閉じられ、そのブランチが削除された（承認していない副作用。閉じたままと決定、e8553）。 | 該当なし（履歴の書き換えのみ） | 公開・未アーカイブ（既定 main、open PR 0）。 | 決定 3: 旧名の作者と、旧アドレス入りのコミットメッセージ 11 件は公開のまま残す。決定 5: Item 593 の「作者名 0 件」の記録は再現しない（原因未確定）。決定 4: 別のアドレス 4 種（未決）。非既定ブランチ 731 件と refs/pull/* 898 件に旧アドレスが残る（残す）。 |
| yt4 | 記録なし | 履歴の書き換えのみ | e8523、e8825 | 既定ブランチの旧アドレスを書き換え（タグ 0）。 | 該当なし（履歴の書き換えのみ） | 公開・未アーカイブ（既定 main、open PR 0）。 | 決定 3 の旧名の作者は公開のまま残す。非既定ブランチ 358 件と refs/pull/* 358 件に旧アドレスが残る（残す）。 |
| furuyoni | 記録なし | 履歴の書き換えのみ | e8523、e8602、e8825 | 既定ブランチの旧アドレスを書き換え。署名付き 11 件の署名が外れた（e8602 で、このまま残す）。 | 該当なし（履歴の書き換えのみ） | 公開・未アーカイブ（既定 main、open PR 0）。 | 決定 3 の旧名の作者は公開のまま残す。決定 4 の別のアドレス 2 種（未決）。非既定ブランチ 106 件と refs/pull/* 106 件に旧アドレスが残る（残す）。 |
| 2511youtuber | 記録なし | 履歴の書き換えのみ | e8523、e8602、e8626、e8825 | 既定ブランチの旧アドレスを書き換え。署名付き 43 件の署名が外れた。コミットメッセージ内の短いハッシュ 2 件が変わった（e8626、このまま残す）。 | 該当なし（履歴の書き換えのみ） | 公開・未アーカイブ（既定 main、open PR 0）。 | 決定 3 の旧名の作者は公開のまま残す。決定 4 の別のアドレス 1 種（未決）。非既定ブランチ 60 件と refs/pull/* 60 件に旧アドレスが残る（残す）。 |
| marvelousdesigner | 記録なし | 履歴の書き換えのみ | e8523、e8602、e8825 | 既定ブランチの旧アドレスを書き換え。署名付き 12 件の署名が外れた（e8602）。 | 該当なし（履歴の書き換えのみ） | 公開・未アーカイブ（既定 main、open PR 0）。 | 決定 3 の旧名の作者は公開のまま残す。決定 4 の別のアドレス 1 種（未決）。非既定ブランチ 54 件と refs/pull/* 54 件に旧アドレスが残る（残す）。 |
| bodogenomikata2 | 記録なし | 履歴の書き換えのみ | e8523、e8602、e8825 | 既定ブランチ（master）の旧アドレスを書き換え。署名付き 44 件の署名が外れた（e8602）。 | 該当なし（履歴の書き換えのみ） | 公開・未アーカイブ（既定 master、open PR 0）。 | 決定 3 の旧名の作者は公開のまま残す。非既定ブランチ 48 件と refs/pull/* 48 件に旧アドレスが残る（残す）。 |
| mitsuikaggle | 記録なし | 履歴の書き換えのみ | e8523、e8602、e8825 | 既定ブランチの旧アドレスを書き換え。署名付き 8 件の署名が外れた（e8602）。 | 該当なし（履歴の書き換えのみ） | 公開・未アーカイブ（既定 main、open PR 0）。 | 決定 3 の旧名の作者は公開のまま残す。refs/pull/* 42 件に旧アドレスが残る（残す）。 |
| agent-resources | 記録なし | 履歴の書き換えのみ | e8523、e8553、e8602、e8624、e8825 | 既定ブランチの旧アドレスを書き換え。タグ 36 本を書き換えて force push。署名付き 444 件の署名が外れた（e8602）。コミットメッセージ内の短いハッシュ 5 件が変わった（e8624、このまま残す）。 | 該当なし（履歴の書き換えのみ） | 公開・未アーカイブ（既定 main、open PR 2）。 | 決定 3 の旧名の作者は公開のまま残す。決定 4 の別のアドレス 3 種（未決）。開いている PR 2 件（#610、#586）は閉じられていない。非既定ブランチ 2 件と refs/pull/* 2 件に旧アドレスが残る（残す）。 |
| mj | 記録なし | 履歴の書き換えのみ | e8523、e8602、e8825 | 既定ブランチの旧アドレスを書き換え。署名付き 3 件の署名が外れた（e8602）。 | 該当なし（履歴の書き換えのみ） | 公開・未アーカイブ（既定 main、open PR 0）。 | 決定 3 の旧名の作者は公開のまま残す。決定 4 の別のアドレス 2 種（未決）。非既定ブランチ 10 件と refs/pull/* 10 件に旧アドレスが残る（残す）。 |
| summer | 記録なし | 履歴の書き換えのみ | e8523、e8602、e8825 | 既定ブランチの旧アドレスを書き換え。署名付き 3 件の署名が外れた（e8602）。 | 該当なし（履歴の書き換えのみ） | 公開・未アーカイブ（既定 main、open PR 0）。 | 決定 3 の旧名の作者は公開のまま残す。非既定ブランチ 12 件と refs/pull/* 12 件に旧アドレスが残る（残す）。 |
| nlm | 記録なし | 履歴の書き換えのみ | e8523、e8602、e8825 | 既定ブランチの旧アドレスを書き換え。署名付き 42 件の署名が外れた（e8602）。 | 該当なし（履歴の書き換えのみ） | 公開・未アーカイブ（既定 main、open PR 0）。 | 決定 3 の旧名の作者は公開のまま残す。決定 4 の別のアドレス 3 種（未決）。refs/pull/* 8 件に旧アドレスが残る（残す）。 |
| blendshapedeformer | 記録なし（処分表に無い） | 履歴の書き換えのみ | e8523、e8602、e8825 | 既定ブランチの旧アドレスを書き換え。署名付き 5 件の署名が外れた（e8602）。 | 該当なし（履歴の書き換えのみ） | 公開・未アーカイブ（既定 main、open PR 0）。 | 決定 3 の旧名の作者は公開のまま残す。非既定ブランチ 4 件と refs/pull/* 4 件に旧アドレスが残る（残す）。 |
| hf-cache-hub | 記録なし | 履歴の書き換えのみ | e8523、e8602、e8825 | 既定ブランチの旧アドレスを書き換え。署名付き 15 件の署名が外れた（e8602）。 | 該当なし（履歴の書き換えのみ） | 公開・未アーカイブ（既定 main、open PR 0）。 | 決定 3 の旧名の作者は公開のまま残す。決定 4 の別のアドレス 1 種（未決）。非既定ブランチ 4 件と refs/pull/* 4 件に旧アドレスが残る（残す）。 |
| dancer | 記録なし | 履歴の書き換えのみ | e8553、e8579、e8602、e8825 | 既定ブランチの旧アドレスを書き換え。開いていた PR #52 と #53 は push の後に閉じられた（オーナーは承知、e8579）。署名付き 44 件の署名が外れた（e8602）。 | 該当なし（履歴の書き換えのみ） | 公開・未アーカイブ（既定 main、open PR 0。#52、#53 は CLOSED）。 | 決定 3 の旧名の作者は公開のまま残す。非既定ブランチ 2 件と refs/pull/* 2 件に旧アドレスが残る（残す）。 |
| rule-scribe-games | 記録なし | 履歴の書き換えのみ | e8590、e8597、e8626、e8648、e8825 | 既定ブランチとタグを書き換え（force-with-lease、タグ 0）。署名付き 433 件の署名が外れた（e8597）。コミットメッセージ 1 件（別のコミットを指す 40 桁のハッシュ）が変わった（e8626）。 | 該当なし（履歴の書き換えのみ） | 公開・未アーカイブ（既定 main、open PR 1: #649）。 | 新しい head で CI 2 件が失敗（本番 API の HTTP 500、Vercel の設定の取得失敗）。原因は未確定（Issue #671、オーナーの確認待ち、e8660）。決定 3 の旧名の作者は公開のまま残す。決定 4 の別のアドレス 2 種（未決）。非既定ブランチ 1 件と refs/pull/* 1 件に旧アドレスが残る（残す）。 |
| vlogrs | 記録なし | 履歴の書き換えのみ | e8553、e8581、e8608、e8611 | 既定ブランチの旧アドレスを書き換え（force-with-lease、タグ 0）。署名付き 3 件の署名が外れた（e8608）。書き換え後に再アーカイブ。 | 該当なし（履歴の書き換えのみ） | 公開・archived（既定 main、open PR 0）。 | 決定 3 の旧名の作者は公開のまま残す。決定 4 の別のアドレス 2 種（未決）。非既定ブランチ 3 件と refs/pull/* 3 件に旧アドレスが残る（残す）。Rust CI の cancelled の原因は未確定（e8611）。作業用のミラー（repo の外）は未削除。 |
| boothitemmanager | 記録なし | 非公開化 | e8614、e8795、e8825 | 非公開にした（決定 1、e8825）。既定ブランチの書き換えの押し直しは、GitHub の HTTP 500 で 2 回失敗（リモートは未変更、e8795）。Issue #46 にコメント。 | 不明（使用先は未確認）。 | 非公開（PRIVATE、未アーカイブ、既定 main、open PR 0）。 | 押し直し（旧アドレスの書き換え）は保留（決定 1）。履歴に旧アドレスが残る。決定 3 の旧名の作者（記録）。決定 4 の別のアドレス 1 種（未決）。 |
| AutoPhotogrammetry | 記録なし | 非公開化 | e8693、e8795、e8825 | 非公開にした（決定 1、e8825）。押し直しは、GitHub の HTTP 500 で 2 回失敗（リモートは未変更、e8795）。Issue #177 にコメント。 | 不明（使用先は未確認）。 | 非公開（PRIVATE、未アーカイブ、既定 main、open PR 0）。 | 押し直し（旧アドレスの書き換え）は保留（決定 1）。履歴に旧アドレスが残る。決定 3 の旧名の作者（記録）。決定 4 の別のアドレス 1 種（未決）。 |
| KaihenFactory | 記録なし（Unity 系） | 判断待ち | e7711、e8553 | 履歴の書き換えは未実施。 | 該当なし（履歴の書き換えのみ） | 公開・未アーカイブ（既定 main、open PR 0）。 | 作者名の扱いは Item 593 で保留。Item 593 の旧アドレス 16 件の記録は、再走査（既定ブランチ 0 件）と食い違う（確認点）。決定 4 の別のアドレス 1 種（未決）。 |
| VRPhotoJourney | 記録なし | 判断待ち | e7711、e8553 | 履歴の書き換えは未実施。 | 該当なし（履歴の書き換えのみ） | 公開・archived（既定 master、open PR 0）。 | 作者名の扱いは Item 593 で保留。Item 593 の旧アドレス 4 件の記録は、再走査（0 件）と食い違う（確認点）。 |

## 表 C: 作業フォルダと派生データ（削除・退避の記録）

| 名前 | 以前の役割 | 処分 | 根拠 | 実施分 | 使用先 | 現在の状態 | 残りの対応 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| investor2 の未登録 worktree 2 件（item-458-disposition-record、know-reference-fix） | Item 458 の作業場所（各約 460 MB、うち .venv 約 406 MB） | 削除 | e7880、e7900、e7901 | refs/recovery/* を repo の外の bundle に退避（検証）後に削除。古いコピーの 4 ファイルは repo の外へ保存（e7901）。 | 不明（作業場所。コード上の参照は未確認。内容は main の履歴と bundle に残る）。 | 削除済み（worktree 登録なし）。 | なし。 |
| investor2 の作業フォルダ（空フォルダ等の後始末） | Item 458 の各ワーカーの作業場所 | 削除 | e7909、e7930、e7940、e7942 | 空フォルダ（登録のないもの）を削除（e7909、e7930、e7940）。investor2 と space_launches の親フォルダは残す（e7942）。 | 不明（作業場所。各候補は空・Git でない・使用中でない・登録なしの 4 点を確認してから削除、e7939）。 | 大半は削除済み。空フォルダ 1 件（snapper）は使用中のため残る（e8779）。 | snapper の空フォルダの削除（使用中の解除後）。 |
| 派生キャッシュ（investor2 の cache、docs/bench） | 派生キャッシュ（Git の外） | 残す | e7939、e7950 | 実施分なし。 | 使用先: investor2 の Taskfile.yml と src/io/edinet_bench.py、src/io/frozen_split.py が cache/benchmarks を参照（作成元は未確定）。 | ローカル（Git の外）。investor2 の cache は約 113 MB。 | 再生成元は不明（地図に「不明」と記載、e7950）。 |
