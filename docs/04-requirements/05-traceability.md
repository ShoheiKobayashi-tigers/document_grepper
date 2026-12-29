# 要件トレーサビリティ

| 項目 | 内容 |
| --- | --- |
| 文書ID | REQ-005 |
| 版 | 1.3 |
| 状態 | 草案 |
| 作成日 | 2026-12-29 |
| 更新日 | 2026-12-30 |
| 承認日 |  |
| 承認者 |  |
| 前版 | 版 1.2。実装工程で実装モジュール列を埋めた。要件の承認状態は変えない |
| 親文書 | `docs/04-requirements/01-requirements.md` |

設計書列は、詳細設計の要件トレーサを指す。実装モジュール列は実装工程で埋めた。テストケースとテスト結果はテスト工程で埋める。要件の承認状態は変えない。

| 要件 ID | 要件内容 | 確定状態 | 設計書 | 実装モジュール | テストケース | テスト結果 | 承認状態 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| FR-IDX-001（名前付きインデックス作成） | 名前付きインデックスを作成できる | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/index/`、`src/document_grepper/gui/` | 未 | 未 | 承認 |
| FR-IDX-002（複数フォルダ登録） | 1 インデックスに複数フォルダを登録できる | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/index/`、`src/document_grepper/gui/` | 未 | 未 | 承認 |
| FR-IDX-003（複数インデックスの保存・選択） | 複数インデックスを保存・選択できる | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/index/`、`src/document_grepper/gui/` | 未 | 未 | 承認 |
| FR-IDX-004（複数インデックス横断） | 複数インデックスを横断検索できる | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/search/`、`src/document_grepper/gui/` | 未 | 未 | 承認 |
| FR-IDX-005（除外条件） | 共通・個別の除外条件を設定できる | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/index/`、`src/document_grepper/config/` | 未 | 未 | 承認 |
| FR-IDX-006（差分更新） | 差分更新を実行できる | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/index/` | 未 | 未 | 承認 |
| FR-IDX-007（全件再構築） | 全件再構築を実行できる | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/index/` | 未 | 未 | 承認 |
| FR-IDX-008（インデックス削除） | インデックスを削除できる | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/index/` | 未 | 未 | 承認 |
| FR-IDX-009（索引の属性確認） | 作成日時・更新日時・登録件数を確認できる | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/index/`、`src/document_grepper/gui/` | 未 | 未 | 承認 |
| FR-IDX-010（失敗件数と除外件数） | 解析失敗件数と除外件数を確認できる | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/index/`、`src/document_grepper/gui/` | 未 | 未 | 承認 |
| FR-IDX-011（更新失敗時の索引保護） | 更新失敗時に直前の正常な索引を保護する | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/index/` | 未 | 未 | 承認 |
| FR-PARSE-001（Excel セル文字列） | Excel のセル文字列を抽出する | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/parse/` | 未 | 未 | 承認 |
| FR-PARSE-002（シート名とセル番地） | Excel のシート名・セル番地を保持する | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/parse/` | 未 | 未 | 承認 |
| FR-PARSE-003（非表示シート） | 非表示シートを解析対象に含める | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/parse/` | 未 | 未 | 承認 |
| FR-PARSE-004（数式と計算結果） | 数式文字列と保存済み計算結果を取得規則に従って取得する | 承認。Issue #5 で承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/parse/` | 未 | 未 | 承認 |
| FR-PARSE-005（Word 本文・段落・表） | Word の本文・段落・表を解析する | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/parse/` | 未 | 未 | 承認 |
| FR-PARSE-006（Word ヘッダー・フッター） | Word のヘッダー・フッターを解析する | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/parse/` | 未 | 未 | 承認 |
| FR-PARSE-007（旧 Word 形式） | 旧 Word 形式 `.doc` を解析する | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/parse/` | 未 | 未 | 承認 |
| FR-PARSE-008（ソースコードの行解析） | テキスト形式のソースコードを行単位で解析する | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/parse/` | 未 | 未 | 承認 |
| FR-PARSE-009（文字コード） | UTF-8、UTF-8 BOM、CP932 を基本対応とする。対応外は解析失敗とする | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/parse/` | 未 | 未 | 承認 |
| FR-PARSE-010（解析異常の記録） | 解析不能、文字コード異常、アクセス拒否を記録する | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/parse/`、`src/document_grepper/index/` | 未 | 未 | 承認 |
| FR-PARSE-011（元ファイル非変更） | 解析処理によって元ファイルを変更しない | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/parse/` | 未 | 未 | 承認 |
| FR-SEARCH-001（通常検索） | 通常の文字列包含検索を実行できる。実行時はファイル名検索も行う | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/search/` | 未 | 未 | 承認 |
| FR-SEARCH-002（正規表現検索） | 正規表現検索を実行できる | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/search/` | 未 | 未 | 承認 |
| FR-SEARCH-003（複数キーワードの独立検索） | 複数キーワードをそれぞれ独立して検索できる | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/search/` | 未 | 未 | 承認 |
| FR-SEARCH-004（大文字小文字の切替） | 大文字・小文字の区別を切り替えられる | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/search/` | 未 | 未 | 承認 |
| FR-SEARCH-005（短い検索語） | 1 文字・2 文字の短い検索語にも対応する | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/search/` | 未 | 未 | 承認 |
| FR-SEARCH-006（日本語・英数字・記号） | 日本語・英数字・記号を検索できる | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/search/` | 未 | 未 | 承認 |
| FR-SEARCH-007（複数インデックス横断検索） | 複数インデックスを横断検索できる | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/search/` | 未 | 未 | 承認 |
| FR-SEARCH-008（一致位置の保持） | 一致したファイルと位置情報を保持する | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/search/` | 未 | 未 | 承認 |
| FR-SEARCH-009（不正な正規表現の検出） | 不正な正規表現を検出する | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/search/` | 未 | 未 | 承認 |
| FR-SEARCH-010（正規表現の時間制限） | 正規表現の実行時間を制限する | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/search/` | 未 | 未 | 承認 |
| FR-SEARCH-011（非正常完了の表示） | 中断・タイムアウト・部分失敗を正常完了と表示しない | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/search/`、`src/document_grepper/gui/` | 未 | 未 | 承認 |
| FR-SEARCH-012（検索の記録） | 検索日時、条件、対象インデックス、結果件数、検索状態を記録する | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/logging_store/`、`src/document_grepper/search/` | 未 | 未 | 承認 |
| FR-SEARCH-013（ファイル名検索） | フルパスを通常検索できる。内容検索の結果とは区別する | 承認。Issue #9 で具体化 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/search/` | 未 | 未 | 承認 |
| FR-CSV-001（キーワード単位 CSV） | 1 行は検索キーワードとファイル。列は要件定義書 第 4.4 節 | 承認。Issue #10 で採用 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/csv_export/` | 未 | 未 | 承認 |
| FR-CSV-002（ファイル単位 CSV） | 1 行はファイル。列は要件定義書 第 4.4 節 | 承認。Issue #10 で採用 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/csv_export/` | 未 | 未 | 承認 |
| FR-CSV-003（キーワード別集計 CSV） | 1 行は検索キーワード。列は要件定義書 第 4.4 節 | 承認。Issue #10 で採用 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/csv_export/` | 未 | 未 | 承認 |
| FR-CSV-004（ヒット位置単位 CSV） | 1 行は 1 ヒット。ヒット種別でファイル名検索を区別する | 承認。Issue #10 で採用 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/csv_export/` | 未 | 未 | 承認 |
| FR-CSV-005（出力列の選択） | 選んだ形式の列から出力列を選択できる | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/csv_export/`、`src/document_grepper/gui/` | 未 | 未 | 承認 |
| FR-CSV-006（重複集約） | 集約しない、または同一ファイル・同一位置・同一キーワードを 1 件にする | 承認。Issue #10 で採用 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/csv_export/` | 未 | 未 | 承認 |
| FR-CSV-007（出力順序） | フルパス昇順、検索キーワード昇順、ヒット件数降順から選ぶ | 承認。Issue #10 で採用 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/csv_export/` | 未 | 未 | 承認 |
| FR-CSV-008（ヘッダー有無） | ヘッダーの有無を指定できる | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/csv_export/` | 未 | 未 | 承認 |
| FR-CSV-009（0 件時の CSV） | 0 件時も仕様どおり CSV を生成する | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/csv_export/` | 未 | 未 | 承認 |
| FR-GUI-001（インデックス作成・選択） | インデックスを作成・選択できる | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/gui/`、`src/document_grepper/application/` | 未 | 未 | 承認 |
| FR-GUI-002（検索フォルダ指定） | 検索フォルダを指定できる | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/gui/` | 未 | 未 | 承認 |
| FR-GUI-003（キーワード入力） | 検索キーワードを入力できる | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/gui/` | 未 | 未 | 承認 |
| FR-GUI-004（検索方式選択） | 通常検索と正規表現検索を選択できる | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/gui/` | 未 | 未 | 承認 |
| FR-GUI-005（結果一覧） | 検索結果を一覧表示できる。ファイル名検索の結果は内容検索と区別する | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/gui/` | 未 | 未 | 承認 |
| FR-GUI-006（CSV 出力操作） | CSV 出力を操作できる | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/gui/` | 未 | 未 | 承認 |
| FR-GUI-007（インデックス更新操作） | インデックス更新を操作できる | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/gui/` | 未 | 未 | 承認 |
| FR-GUI-008（進捗確認） | 処理進捗を確認できる | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/gui/` | 未 | 未 | 承認 |
| FR-GUI-009（処理中断） | 処理を中断できる | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/gui/` | 未 | 未 | 承認 |
| FR-GUI-010（エラー・未解析件数） | エラー・未解析件数を確認できる | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/gui/` | 未 | 未 | 承認 |
| NFR-001（検索完全性） | 仕様対象範囲の検索漏れ 0 件、誤検出 0 件。ファイル名検索を含む | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/parse/`、`src/document_grepper/search/` | 未 | 未 | 承認 |
| NFR-002（性能） | 検索と差分更新は数値基準で実測する。初回インデックスは漏れ防止を優先する | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/search/`、`src/document_grepper/index/` | 未 | 未 | 承認 |
| NFR-003（安定性） | 異常終了や更新失敗で既存の正常な索引を破壊しない | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/index/` | 未 | 未 | 承認 |
| NFR-004（セキュリティ） | 検索対象データを外部送信しない | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/` | 未 | 未 | 承認 |
| NFR-005（配布） | Python 等を別途導入せず、ユーザー単位で導入できる。GitHub からダウンロードする | 承認 | `docs/06-detailed-design/12-traceability.md` | `packaging/` | 未 | 未 | 承認 |
| NFR-006（保守性） | 解析、検索、索引、GUI、CSV 出力を疎結合とする | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/` | 未 | 未 | 承認 |
| NFR-007（テスト容易性） | 主要処理は GUI を介さず単体テストできる | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/document_grepper/`、`tests/` | 未 | 未 | 承認 |
| DEV-001（ドキュメント形式） | 開発文書は Markdown。実装物は本来の拡張子 | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/`、`tests/`、`docs/` | 未 | 未 | 承認 |
| DEV-002（成果物の置き場） | 作業ツリー上の実ファイルとして置く | 承認 | `docs/06-detailed-design/12-traceability.md` | `src/`、`tests/` | 未 | 未 | 承認 |
| DEV-003（成果物の追跡） | Git で追跡する。manifest は置かない | 承認 | `docs/06-detailed-design/12-traceability.md` | Git | 未 | 未 | 承認 |
| DEV-004（実ファイル） | 復元工程と `export_sheets.bat` は用いない | 承認 | `docs/06-detailed-design/12-traceability.md` | 作業ツリー | 未 | 未 | 承認 |
| DEV-005（ファイル完全性） | 配布物を SHA-256 で確認する | 承認 | `docs/06-detailed-design/12-traceability.md` | 配布工程 | 未 | 未 | 承認 |
| DEV-006（既存ファイル保護） | 既存ファイルを無条件に上書きしない | 承認 | `docs/06-detailed-design/12-traceability.md` | Git | 未 | 未 | 承認 |
| DEV-007（成果物の受渡し） | リポジトリと Git で受け渡す | 承認 | `docs/06-detailed-design/12-traceability.md` | Git | 未 | 未 | 承認 |
| DEV-008（検証環境） | AI 実行環境と Windows 実機の結果を区別する | 承認 | `docs/06-detailed-design/12-traceability.md` | `docs/07-implementation/01-implementation-notes.md` | 未 | 未 | 承認 |
| DEV-009（完了判定） | 作成、レビュー、テスト、実機確認、承認を独立して扱う | 承認 | `docs/06-detailed-design/12-traceability.md` | 工程管理 | 未 | 未 | 承認 |
