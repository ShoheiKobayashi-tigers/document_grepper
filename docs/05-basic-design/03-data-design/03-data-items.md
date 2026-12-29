# 論理項目定義

| 項目 | 内容 |
| --- | --- |
| 文書ID | BD-D-003 |
| 版 | 0.1 |
| 状態 | 草案 |
| 作成日 | 2026-12-29 |
| 親文書 | `docs/05-basic-design/03-data-design/01-data-design.md` |

## 1. INDEX

| 項目 | 意味 |
| --- | --- |
| index_id | 識別子 |
| name | 名前 |
| created_at | 作成日時 |
| updated_at | 更新日時 |
| file_count | 登録件数 |
| parse_failure_count | 解析失敗件数 |
| exclusion_count | 除外件数 |
| status | 正常、作成中、更新中、失敗 |

## 2. INDEXED_FILE

| 項目 | 意味 |
| --- | --- |
| file_id | 識別子 |
| index_id | 所属インデックス |
| full_path | フルパス |
| size | サイズ |
| mtime | 更新日時 |
| parser_kind | Excel / Word / テキスト |

## 3. SEARCH_UNIT

| 項目 | 意味 |
| --- | --- |
| unit_id | 識別子 |
| file_id | 所属ファイル |
| unit_kind | cell / paragraph / table_cell / line |
| sheet_name | Excel のシート名 |
| cell_address | Excel のセル番地 |
| paragraph_no | Word の段落番号 |
| line_no | テキストの行番号 |
| text | 検索対象本文 |
| formula_text | 数式文字列。無い場合は空 |
| cached_value | 保存済み計算結果。無い場合は空 |
| cache_missing | 計算結果が保存されていないこと |

ファイル名検索は SEARCH_UNIT ではなく、INDEXED_FILE の full_path を対象にする。

## 4. PARSE_FAILURE

| 項目 | 意味 |
| --- | --- |
| full_path | 対象パス |
| reason | 解析不能、文字コード異常、アクセス拒否 |
| occurred_at | 発生日時 |

## 5. SEARCH_HISTORY

| 項目 | 意味 |
| --- | --- |
| searched_at | 検索日時 |
| query | 条件 |
| index_ids | 対象インデックス |
| hit_count | 結果件数 |
| status | 正常完了、中断、タイムアウト、部分失敗、不正な正規表現 |
