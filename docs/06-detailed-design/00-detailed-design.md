# 詳細設計書

| 項目 | 内容 |
| --- | --- |
| 文書ID | DD-A |
| 版 | 1.0 |
| 状態 | 承認 |
| 作成日 | 2026-12-30 |
| 更新日 | 2026-12-30 |
| 承認日 | 2026-12-30 |
| 承認者 | 開発者 |
| 前版 | 版 0.2。開発者が詳細設計を承認した |
| 工程 | 3 詳細設計 |
| 入力 | 承認済み要件定義、承認済み基本設計 |

本資料は、詳細設計の範囲、入力、成果物の分け方を固定する。実装は、本工程の承認後に行う。

## 1. 範囲

詳細設計は、実装者が追加の大きな判断なくコードを書けるところまで具体化する。対象は次のとおり。

- モジュール分割、責務、依存方向、主要関数
- 画面処理と入力チェック
- Excel / Word / テキストの抽出規則
- 索引の作成、差分、再構築、失敗時保護
- 検索、CSV、物理データ、状態遷移、エラー、設定
- 非機能の測り方、要件トレーサ、テスト観点

実装へ送るもの:

- ソースコード
- 配布スクリプト
- 画素単位の見た目

## 2. 入力

- `docs/04-requirements/01-requirements.md`
- `docs/04-requirements/06-use-cases.md`
- `docs/05-basic-design/` の承認済み成果物

基本設計で決めた事項は変えない。GUI は PySide6、索引は SQLite、配布は PyInstaller フォルダ形式の ZIP とする。`.xlsx` / `.xlsm` は openpyxl、`.xls` は xlrd、`.docx` は python-docx とする。

## 3. 成果物

| ID | 資料 |
| --- | --- |
| DD-B（モジュール分割） | `docs/06-detailed-design/01-module/01-module-design.md` |
| DD-C（画面処理詳細） | `docs/06-detailed-design/02-screen/01-screen-processing.md` |
| DD-D（解析処理詳細） | `docs/06-detailed-design/03-parse/01-parse-design.md` |
| DD-E（索引処理詳細） | `docs/06-detailed-design/04-index/01-index-design.md` |
| DD-F（検索処理詳細） | `docs/06-detailed-design/05-search/01-search-design.md` |
| DD-G（CSV 出力詳細） | `docs/06-detailed-design/06-csv/01-csv-design.md` |
| DD-H（物理データ設計） | `docs/06-detailed-design/07-data/01-physical-data.md` |
| DD-I（状態遷移） | `docs/06-detailed-design/08-state/01-state-transition.md` |
| DD-J（エラー処理と記録） | `docs/06-detailed-design/09-error/01-error-handling.md` |
| DD-K（設定と拡張子） | `docs/06-detailed-design/10-config/01-config-design.md` |
| DD-L（非機能の測り方） | `docs/06-detailed-design/11-nfr/01-nfr-measurement.md` |
| DD-M（要件トレーサ） | `docs/06-detailed-design/12-traceability.md` |
| DD-N（テスト観点対応表） | `docs/06-detailed-design/13-test-viewpoints.md` |
| DD-O（未決一覧） | `docs/06-detailed-design/14-open-items.md` |
| DD-P（セルフレビュー記録） | `docs/06-detailed-design/99-reviews/` |

## 4. 詳細設計で決めたこと

| 項目 | 決定 |
| --- | --- |
| `.doc` 抽出 | `msdoc2docx` で一時 `.docx` へ変換し、`python-docx` で読む。Word は起動しない。元の `.doc` は変更しない |
| 正規表現の時間制限 | 検索 1 回あたり 60 秒。NFR-002（性能） の 30 秒は評価基準であり、制限秒数ではない |
| 検索履歴の保持 | 新しい順に 1,000 件 |
| ログのローテーション | 5 MB で切り替え、5 世代残す |
| エラーコード | `E-` で始まる固定コード。体系はエラー処理資料に書く |
| LGPL | Qt / PySide6 の DLL とライセンス文を ZIP 内の差し替え可能な場所へ置く |
| 除外条件の入力 | 1 行 1 条件。`フルパス包含:` または `フォルダ名:` で始める。接頭辞が無い行はフルパス包含とする |
| 実装の置き場 | `src/document_grepper/`、`tests/`、依存は `pyproject.toml` |

見た目は、Issue #15 で開発者が第一案を採用した。内容は画面処理資料に書く。画素単位の見た目は実装へ送る。
