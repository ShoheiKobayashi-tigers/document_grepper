# 外部 IF 設計書

| 項目 | 内容 |
| --- | --- |
| 文書ID | BD-E-001 |
| 版 | 1.0 |
| 状態 | 承認 |
| 作成日 | 2026-12-29 |
| 更新日 | 2026-12-30 |
| 承認日 | 2026-12-30 |
| 承認者 | 開発者 |
| 前版 | 版 0.3。開発者が基本設計を承認した |
| 入力 | 承認済み要件定義 |

外部との境界は、対象ファイル、CSV、設定、ログ、配布物とする。検索対象データは外部送信しない。

| IF | 方向 | 資料 |
| --- | --- | --- |
| 対象ファイル | 読取専用 | `docs/05-basic-design/05-external-if/02-external-if-file.md` |
| CSV | 書き出し | `docs/05-basic-design/05-external-if/03-external-if-csv.md` |
| 設定、ログ、索引 | ローカル読み書き | `docs/05-basic-design/05-external-if/04-external-if-config-log.md` |
| 配布物 | GitHub Releases から取得 | PyInstaller フォルダ形式の ZIP。Issue #13 で採用。PySide6 / Qt を同梱し、LGPL に従い差し替えできる形にする |
