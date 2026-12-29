# 概念データモデル

| 項目 | 内容 |
| --- | --- |
| 文書ID | BD-D-002 |
| 版 | 0.1 |
| 状態 | 草案 |
| 作成日 | 2026-12-29 |
| 親文書 | `docs/05-basic-design/03-data-design/01-data-design.md` |

```mermaid
erDiagram
  INDEX ||--o{ INDEX_FOLDER : has
  INDEX ||--o{ EXCLUSION : has
  INDEX ||--o{ INDEXED_FILE : contains
  INDEXED_FILE ||--o{ SEARCH_UNIT : contains
  INDEX ||--o{ PARSE_FAILURE : records
  INDEX ||--o{ SEARCH_HISTORY : records
  SETTINGS ||--o{ EXCLUSION : common
  SETTINGS ||--o{ TEXT_EXTENSION : adds
```

| エンティティ | 意味 |
| --- | --- |
| INDEX | 名前付きインデックス |
| INDEX_FOLDER | インデックスに登録したフォルダ |
| EXCLUSION | 共通または個別の除外条件 |
| INDEXED_FILE | 索引済みファイル。フルパス、更新情報 |
| SEARCH_UNIT | 検索単位。Excel セル、Word 段落または表セル、テキスト行 |
| PARSE_FAILURE | 解析失敗。対象外とは分ける |
| SEARCH_HISTORY | 検索日時、条件、対象、件数、状態 |
| SETTINGS | 共通除外、追加拡張子、前回選択 |
| TEXT_EXTENSION | 追加したテキスト拡張子 |
