# Context7：使っている版の開発文書を探す

Context7は、ライブラリの文書やコード例から、AIに渡す箇所を質問に合わせて絞る。たとえば依存先がv5のプロジェクトでは、最新版ではなくv5のAPIを調べるために使う。[Upstash公式リポジトリ](https://github.com/upstash/context7)

MCPでは `resolve-library-id` がライブラリを特定し、`query-docs` が質問に関連する文書を返す。版を指定したときも、該当版が索引にない場合は近い版が返ることがある。回答の根拠にする前に、返された版がプロジェクトの依存版と合うかを見る。[版指定の仕様](https://github.com/upstash/context7/blob/master/docs/api-guide.mdx)

必要な抜粋だけを渡す設計だが、この文書の旧版にあった「約65%削減」は測定条件と出典が記録されておらず、比較値には使えない。
