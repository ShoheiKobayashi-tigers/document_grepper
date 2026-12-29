# 技術選定書

| 項目 | 内容 |
| --- | --- |
| 文書ID | BD-T-001 |
| 版 | 0.2 |
| 状態 | 草案 |
| 作成日 | 2026-12-29 |
| 更新日 | 2026-12-29 |
| 前版 | 版 0.1。Issue #12 の索引採用と Issue #13 の配布採用を反映した |
| 工程 | 2 基本設計 |
| 入力 | `docs/04-requirements/01-requirements.md` |

本資料は、基本設計で使う技術を残す。GUI ライブラリは Issue #11 で詳細比較を求められたため、まだ採用しない。

## 1. 制約

- OS は Windows。実装言語は Python。インターネット接続は不要
- 長時間処理中も GUI は応答する
- 差分更新、全件再構築、更新失敗時の直前正常索引の保護
- `.xls` / `.doc` を含む。元ファイルは変更しない。Excel は起動しない
- Python 未導入でも使える。ユーザー単位インストールを基本とする
- 配布は GitHub からダウンロードする

## 2. 選定結果

| 領域 | 内容 | 状態 |
| --- | --- | --- |
| GUI | 未確定。詳細比較は `docs/05-basic-design/01-tech-selection/03-gui-library-comparison.md` | Issue #11。開発者判断待ち |
| 索引 | SQLite。抽出済み検索単位の本文を保持し、通常検索は部分文字列一致で判定する | Issue #12。提案を採用 |
| Excel 解析 | `.xlsx` / `.xlsm` は openpyxl。`.xls` は xlrd。Excel は起動しない | 提案 |
| Word 解析 | `.docx` は python-docx。`.doc` は Word を起動しない抽出器 | 提案。`.doc` の具体ライブラリは詳細設計で確定候補を絞る |
| テキスト解析 | UTF-8、UTF-8 BOM、CP932 を判定して行単位で読む | 提案 |
| 配布 | PyInstaller のフォルダ形式を ZIP にし、GitHub Releases に置く。利用者は展開して実行する | Issue #13。採用 |

## 3. 索引

通常検索は部分文字列一致である。`CUSTOMER_ID` に対する `TOM` は一致とする。1 文字・2 文字の検索語にも対応する。単語分割の全文検索だけでは、この要件を満たしにくい。そのため、検索単位の本文を索引に保持し、通常検索は部分文字列一致で判定する。

正規表現検索も、同じ検索単位の本文に対して行う。異なるセル、段落、行はまたがない。

更新は、作業用の索引へ書いてから切り替える。失敗時は直前の正常な索引を残す。

## 4. 配布

利用者は Python を別途導入しない。管理者権限不要のユーザー単位を基本とする。配布物は GitHub Releases の ZIP とする。利用者は展開して実行する。インストーラは初期リリースの必須にしない。

## 5. 関連

- 選定過程: `docs/05-basic-design/01-tech-selection/02-tech-selection-process.md`
- GUI 比較: `docs/05-basic-design/01-tech-selection/03-gui-library-comparison.md`
- 未決一覧: `docs/05-basic-design/07-open-items.md`
