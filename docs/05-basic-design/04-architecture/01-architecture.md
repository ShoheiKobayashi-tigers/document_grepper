# 構成設計書

| 項目 | 内容 |
| --- | --- |
| 文書ID | BD-A-001 |
| 版 | 1.0 |
| 状態 | 承認 |
| 作成日 | 2026-12-29 |
| 更新日 | 2026-12-30 |
| 承認日 | 2026-12-30 |
| 承認者 | 開発者 |
| 前版 | 版 0.1。開発者が基本設計を承認した |
| 入力 | 承認済み要件定義 |

解析、検索、索引、GUI、CSV 出力を疎結合とする。主要処理は GUI を介さず単体テストできる構造とする。

## 1. 方針

- GUI は操作と表示だけを持つ
- 解析はファイルから検索単位を取り出す。元ファイルは変更しない
- 索引は保存、差分、再構築、失敗時保護を持つ
- 検索は索引済み本文とフルパスを対象にする
- CSV は検索結果から 4 形式を作る
- 長時間処理は GUI スレッドの外で行う

## 2. 依存の向き

```mermaid
flowchart LR
  GUI --> APP[操作の受付]
  APP --> INDEX[索引]
  APP --> SEARCH[検索]
  APP --> CSV[CSV]
  INDEX --> PARSE[解析]
  SEARCH --> INDEX
  CSV --> SEARCH
```

GUI から解析ライブラリを直接呼ばない。

## 3. 関連

- 部品と責務: `docs/05-basic-design/04-architecture/02-architecture-components.md`
- 主要シーケンス: `docs/05-basic-design/04-architecture/03-architecture-sequences.md`
