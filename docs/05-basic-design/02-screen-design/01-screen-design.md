# 画面設計書

| 項目 | 内容 |
| --- | --- |
| 文書ID | BD-S-001 |
| 版 | 0.3 |
| 状態 | 草案 |
| 作成日 | 2026-12-29 |
| 更新日 | 2026-12-29 |
| 前版 | 版 0.2。横断検索と除外件数の導線をメインの必須項目へ足した |
| 入力 | 承認済み要件定義、承認済みユースケース |

画面の第一案である。見た目の最終判断は開発者が行う。GUI ライブラリは PySide6 である。

## 1. 画面一覧

| ID | 画面 | 目的 |
| --- | --- | --- |
| SCR-001（メイン） | メイン | インデックス選択、検索、結果一覧、CSV、更新、進捗、中断、エラー件数 |
| SCR-002（インデックス作成） | インデックス作成 | 名前、フォルダ、除外を指定して作成する |
| SCR-003（インデックス管理） | インデックス管理 | 属性、失敗件数、除外件数、差分更新、全件再構築、削除 |
| SCR-004（設定） | 設定 | 共通除外、追加テキスト拡張子 |
| SCR-005（CSV 出力） | CSV 出力 | 4 形式、列、重複集約、出力順序、ヘッダー、保存先 |

## 2. 画面遷移

```mermaid
flowchart TD
  SCR001[SCR-001 メイン] --> SCR002[SCR-002 インデックス作成]
  SCR001 --> SCR003[SCR-003 インデックス管理]
  SCR001 --> SCR004[SCR-004 設定]
  SCR001 --> SCR005[SCR-005 CSV 出力]
  SCR002 --> SCR001
  SCR003 --> SCR001
  SCR004 --> SCR001
  SCR005 --> SCR001
```

起動時は SCR-001（メイン） を出す。処理中もメインは応答し、進捗と中断を同じ画面で扱う。

## 3. メインで必ず扱うこと

- インデックス作成・選択
- 横断検索。オンのときは複数インデックスを選べる
- フォルダ指定への導線
- キーワード入力
- 検索方式。通常検索と正規表現検索
- 結果一覧。内容検索とファイル名検索を区別する
- CSV 出力
- インデックス更新
- 進捗確認
- 処理中断
- エラー・未解析件数
- 除外件数への導線。管理画面で確認する
- Excel 検索の単位制約の明示。セル単位であり、セルをまたぐ一致は対象外であること

## 4. 結果一覧

| 列 | 内容検索 | ファイル名検索 |
| --- | --- | --- |
| 種別 | 内容 | ファイル名 |
| インデックス名 | 出す | 出す |
| ファイル名 / フルパス | 出す | 出す |
| 位置 | シート名とセル番地、段落番号、行番号 | 出さない |
| 一致文字列 | 出す | フルパス上の一致を出す |

## 5. ワイヤーフレーム

- メイン: `docs/05-basic-design/02-screen-design/00-wireframes/01-main.html`
- インデックス作成: `docs/05-basic-design/02-screen-design/00-wireframes/02-index-create.html`
- CSV 出力: `docs/05-basic-design/02-screen-design/00-wireframes/03-csv.html`
- インデックス管理: `docs/05-basic-design/02-screen-design/00-wireframes/04-index-manage.html`
- 設定: `docs/05-basic-design/02-screen-design/00-wireframes/05-settings.html`
- 主要状態: `docs/05-basic-design/02-screen-design/00-wireframes/06-states.html`

## 6. 関連

- 画面項目定義: `docs/05-basic-design/02-screen-design/02-screen-items.md`
- 操作とメッセージ: `docs/05-basic-design/02-screen-design/03-screen-operations.md`
- CSV 出力設計: `docs/05-basic-design/02-screen-design/04-csv-output.md`
