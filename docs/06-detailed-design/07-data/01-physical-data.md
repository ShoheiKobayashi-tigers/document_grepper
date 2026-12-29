# 物理データ設計

| 項目 | 内容 |
| --- | --- |
| 文書ID | DD-H |
| 版 | 1.0 |
| 状態 | 承認 |
| 作成日 | 2026-12-30 |
| 更新日 | 2026-12-30 |
| 承認日 | 2026-12-30 |
| 承認者 | 開発者 |
| 前版 | 版 0.1。開発者が詳細設計を承認した |
| 親文書 | `docs/06-detailed-design/00-detailed-design.md` |
| 入力 | 承認済み論理項目定義 |

物理形式、SQL、ファイルレイアウトを決める。論理項目の意味は変えない。

## 1. レイアウト

置き場は `%LOCALAPPDATA%\document_grepper\` とする。

```
settings.json
history.sqlite
logs/app.log
tmp/
indexes/<index_id>/current.sqlite
indexes/<index_id>/work.sqlite
```

`index_id` は UUID とする。元ファイルは索引へ複製しない。

## 2. 索引 SQLite

1 インデックス 1 ファイルとする。文字は UTF-8。日時は ISO 8601 の文字列とする。真偽は 0 / 1 とする。

```sql
CREATE TABLE index_meta (
  index_id TEXT PRIMARY KEY,
  name TEXT NOT NULL UNIQUE,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  file_count INTEGER NOT NULL,
  parse_failure_count INTEGER NOT NULL,
  exclusion_count INTEGER NOT NULL,
  status TEXT NOT NULL
);

CREATE TABLE index_folder (
  folder_path TEXT PRIMARY KEY
);

CREATE TABLE exclusion (
  exclusion_id INTEGER PRIMARY KEY,
  match_kind TEXT NOT NULL,
  pattern TEXT NOT NULL
);

CREATE TABLE indexed_file (
  file_id INTEGER PRIMARY KEY,
  full_path TEXT NOT NULL UNIQUE,
  size INTEGER NOT NULL,
  mtime TEXT NOT NULL,
  parser_kind TEXT NOT NULL
);

CREATE TABLE search_unit (
  unit_id INTEGER PRIMARY KEY,
  file_id INTEGER NOT NULL,
  unit_kind TEXT NOT NULL,
  sheet_name TEXT,
  cell_address TEXT,
  paragraph_no INTEGER,
  line_no INTEGER,
  section_no INTEGER,
  story TEXT,
  table_no INTEGER,
  row_no INTEGER,
  col_no INTEGER,
  text TEXT NOT NULL,
  formula_text TEXT,
  cached_value TEXT,
  cache_missing INTEGER NOT NULL,
  FOREIGN KEY (file_id) REFERENCES indexed_file(file_id)
);

CREATE TABLE parse_failure (
  full_path TEXT PRIMARY KEY,
  reason TEXT NOT NULL,
  occurred_at TEXT NOT NULL
);

CREATE TABLE skipped_item (
  full_path TEXT NOT NULL,
  reason TEXT NOT NULL,
  occurred_at TEXT NOT NULL,
  PRIMARY KEY (full_path, reason)
);

CREATE INDEX idx_search_unit_file ON search_unit(file_id);
CREATE INDEX idx_indexed_file_path ON indexed_file(full_path);
```

`index_meta.status` は `正常`、`作成中`、`更新中`、`失敗` とする。切り替え後の `current.sqlite` は `正常` とする。

`exclusion.match_kind` は `path_substring` または `folder_name` とする。個別除外だけを索引ファイルへ持つ。共通除外は設定ファイルへ持つ。

`search_unit.unit_kind` は `cell` / `paragraph` / `table_cell` / `header` / `footer` / `line` とする。表セルの位置は `table_no`、`row_no`、`col_no`、`paragraph_no` に持つ。`story` は `body` / `header` / `footer` とし、ヘッダー内の表セルがどの領域に属するかを残す。論理項目に無い位置項目は、表セルとヘッダー・フッターの位置を残すために足す。検索単位の意味は変えない。

通常検索は `search_unit.text` と `indexed_file.full_path` を読む。単語分割の全文検索表は置かない。

## 3. 設定

`settings.json` の形式は設定資料に書く。

## 4. 検索履歴

`history.sqlite` に持つ。

```sql
CREATE TABLE search_history (
  history_id INTEGER PRIMARY KEY,
  searched_at TEXT NOT NULL,
  query TEXT NOT NULL,
  index_ids TEXT NOT NULL,
  hit_count INTEGER NOT NULL,
  status TEXT NOT NULL
);
```

`index_ids` は JSON 配列の文字列とする。1,000 件を超えたら古い行から消す。

## 5. 排他

- 索引の書き込みは作業用ファイルだけに行う
- 検索は `current.sqlite` を読み取り専用で開く
- 同じインデックスへの作成、更新、削除、検索は、画面の処理中制御で同時に始めない
- 設定ファイルの保存は、一時ファイルへ書いてから置き換える
