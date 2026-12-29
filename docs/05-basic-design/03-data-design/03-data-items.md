# 論理項目定義

| 項目 | 内容 |
| --- | --- |
| 文書ID | BD-D-003 |
| 版 | 1.0 |
| 状態 | 承認 |
| 作成日 | 2026-12-29 |
| 更新日 | 2026-12-30 |
| 承認日 | 2026-12-30 |
| 承認者 | 開発者 |
| 前版 | 版 0.3。開発者が基本設計を承認した |
| 親文書 | `docs/05-basic-design/03-data-design/01-data-design.md` |

寿命はデータ設計書に従う。物理型とキー制約は詳細設計で決める。

## 1. INDEX

| 項目 | 意味 |
| --- | --- |
| index_id | 識別子 |
| name | 名前 |
| created_at | 作成日時 |
| updated_at | 更新日時 |
| file_count | 登録件数 |
| parse_failure_count | 解析失敗件数 |
| exclusion_count | 除外件数。除外条件と初期対象外を含み、解析失敗とは分ける |
| status | 正常、作成中、更新中、失敗 |

## 2. INDEX_FOLDER

| 項目 | 意味 |
| --- | --- |
| index_id | 所属インデックス |
| folder_path | 登録したローカルフォルダ。SVN 作業コピーを含めてよい |

## 3. EXCLUSION

| 項目 | 意味 |
| --- | --- |
| scope | 共通、または個別 |
| index_id | 個別除外のとき所属インデックス。共通では空 |
| match_kind | フルパス文字列包含、またはフォルダ名単位 |
| pattern | 除外する文字列。大文字小文字は区別しない |

## 4. INDEXED_FILE

| 項目 | 意味 |
| --- | --- |
| file_id | 識別子 |
| index_id | 所属インデックス |
| full_path | フルパス |
| size | サイズ |
| mtime | 更新日時 |
| parser_kind | Excel / Word / テキスト |

## 5. SEARCH_UNIT

| 項目 | 意味 |
| --- | --- |
| unit_id | 識別子 |
| file_id | 所属ファイル |
| unit_kind | cell / paragraph / table_cell / header / footer / line |
| sheet_name | Excel のシート名 |
| cell_address | Excel のセル番地 |
| paragraph_no | Word の段落番号 |
| line_no | テキストの行番号 |
| text | 検索対象本文 |
| formula_text | 数式文字列。無い場合は空 |
| cached_value | 保存済み計算結果。無い場合は空 |
| cache_missing | 計算結果が保存されていないこと |

ファイル名検索は SEARCH_UNIT ではなく、INDEXED_FILE の full_path を対象にする。

## 6. PARSE_FAILURE

| 項目 | 意味 |
| --- | --- |
| index_id | 所属インデックス |
| full_path | 対象パス |
| reason | 解析不能、文字コード異常、アクセス拒否 |
| occurred_at | 発生日時 |

## 7. SKIPPED_ITEM

| 項目 | 意味 |
| --- | --- |
| index_id | 所属インデックス |
| full_path | 対象パス。領域単位の対象外ではファイルパス |
| reason | 除外条件、ネットワーク共有、Excel コメント、図形内文字列、埋め込みオブジェクト |
| occurred_at | 発生日時 |

## 8. SEARCH_HISTORY

| 項目 | 意味 |
| --- | --- |
| searched_at | 検索日時 |
| query | 条件 |
| index_ids | 対象インデックス |
| hit_count | 結果件数 |
| status | 正常完了、中断、タイムアウト、部分失敗、不正な正規表現 |

## 9. SETTINGS

| 項目 | 意味 |
| --- | --- |
| last_index_ids | 前回選択したインデックス |

共通除外は EXCLUSION、追加拡張子は TEXT_EXTENSION で持つ。

## 10. TEXT_EXTENSION

| 項目 | 意味 |
| --- | --- |
| extension | 追加したテキスト系拡張子 |
