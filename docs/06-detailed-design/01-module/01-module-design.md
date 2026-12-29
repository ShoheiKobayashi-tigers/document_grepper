# モジュール分割

| 項目 | 内容 |
| --- | --- |
| 文書ID | DD-B |
| 版 | 1.0 |
| 状態 | 承認 |
| 作成日 | 2026-12-30 |
| 更新日 | 2026-12-30 |
| 承認日 | 2026-12-30 |
| 承認者 | 開発者 |
| 前版 | 版 0.1。開発者が詳細設計を承認した |
| 親文書 | `docs/06-detailed-design/00-detailed-design.md` |

実装の置き場は `src/document_grepper/`、単体テストは `tests/` とする。依存関係定義は `pyproject.toml` とする。

## 1. ディレクトリ

```
src/document_grepper/
  app.py
  gui/
  application/
  parse/
  index/
  search/
  csv_export/
  config/
  logging_store/
  errors/
tests/
pyproject.toml
```

## 2. 責務

| モジュール | 責務 | 依存してよい先 |
| --- | --- | --- |
| `gui` | 画面、入力、進捗、中断指示、結果表示 | `application` |
| `application` | ユースケースの実行順、状態の受け渡し | `index`、`search`、`csv_export`、`config`、`logging_store` |
| `parse` | ファイルから検索単位を取り出す | `errors` |
| `index` | 作成、差分、再構築、削除、失敗時保護、除外判定 | `parse`、`config`、`errors` |
| `search` | 通常検索、正規表現、複数キーワード、ファイル名検索、横断、時間制限 | `index`、`errors` |
| `csv_export` | 4 形式の書き出し。検索結果の型を使う | `search`、`errors` |
| `config` | 共通除外、追加拡張子、前回選択 | `errors` |
| `logging_store` | 解析失敗、検索履歴、処理状態 | `errors` |
| `errors` | エラーコードと記録用の型 | なし |

GUI から解析ライブラリを直接呼ばない。主要処理は GUI を介さず単体テストできる。

## 3. 主要関数

| モジュール | 関数 | 内容 |
| --- | --- | --- |
| `parse` | `parse_file(path)` | 検索単位の列、または解析失敗を返す |
| `parse` | `detect_encoding(raw)` | UTF-8 BOM、UTF-8、CP932 の順で判定する |
| `index` | `create_index(name, folders, exclusions)` | 作業用索引へ書き、成功時だけ切り替える |
| `index` | `diff_update(index_id)` | 追加、変更、削除、除外の変化だけを反映する |
| `index` | `rebuild(index_id)` | 対象を再解析して作り直す |
| `index` | `delete_index(index_id)` | 当該索引フォルダだけを消す |
| `index` | `is_excluded(path, common, individual)` | 共通除外または個別除外に一致するかを返す |
| `index` | `is_network_share(path)` | UNC、またはドライブ種別がリモートなら真 |
| `search` | `search(request)` | 内容ヒットとファイル名ヒットを返す |
| `csv_export` | `write_csv(result, options, dest)` | 正常完了した結果だけを書く |
| `config` | `load_settings()` / `save_settings()` | 設定の読込と保存 |
| `application` | `run_create` / `run_search` / `run_csv` など | 画面操作を上記へ渡す |

## 4. 依存の向き

```mermaid
flowchart TD
  gui --> application
  application --> index
  application --> search
  application --> csv_export
  application --> config
  application --> logging_store
  index --> parse
  search --> index
  csv_export --> search
```

## 5. 実行入口

`app.py` が PySide6 のアプリケーションを起動し、SCR-001（メイン） を出す。長時間処理は GUI スレッドの外で行う。進捗と中断は GUI スレッドへ戻す。

## 6. 実装の作業順

1. 共通（設定、ログ、エラー、パス）
2. 解析（テキスト、Excel、Word）
3. 索引（作成、差分、再構築、保護）
4. 検索（通常、正規表現、複数キーワード、横断）
5. CSV 出力
6. GUI
7. 配布用の組み立て
