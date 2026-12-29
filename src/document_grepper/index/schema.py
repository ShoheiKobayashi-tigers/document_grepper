"""SQLite schema for one index file."""

SCHEMA_SQL = """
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
"""
