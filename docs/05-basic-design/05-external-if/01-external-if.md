# 外部 IF 設計書

| 項目 | 内容 |
| --- | --- |
| 文書ID | BD-E-001 |
| 版 | 0.1 |
| 状態 | 草案 |
| 作成日 | 2026-12-29 |
| 入力 | 承認済み要件定義 |

外部との境界は、対象ファイル、CSV、設定、ログ、配布物とする。検索対象データは外部送信しない。

| IF | 方向 | 資料 |
| --- | --- | --- |
| 対象ファイル | 読取専用 | `docs/05-basic-design/05-external-if/02-external-if-file.md` |
| CSV | 書き出し | `docs/05-basic-design/05-external-if/03-external-if-csv.md` |
| 設定、ログ、索引 | ローカル読み書き | `docs/05-basic-design/05-external-if/04-external-if-config-log.md` |
| 配布物 | GitHub Releases から取得 | 技術選定の提案。具体形式は開発者判断待ち |
