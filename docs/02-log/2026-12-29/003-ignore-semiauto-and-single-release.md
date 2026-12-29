# AI やり取り記録: 半自動ルールの無視と単一リリース向け文書構成

| 項目 | 内容 |
| --- | --- |
| 文書ID | LOG-2026-12-29-003 |
| 日付 | 2026-12-29 |
| 工程 | 0 移行・全体計画 |
| 状態 | 記録済み |

## 1. ユーザープロンプト（原文）

```
半自動化ルールに関しては、前使っていたAIがmicrosoft copilotの有償版×onedriveで開発を進めていたが、PoCやソースコード、ドキュメントの生成にはAIだけで完結できなかったので、.batファイルを組み合わせて進めていた。cursorに移行したらそこら辺の煩わしさはなくなるので、半自動の思想は無視して大丈夫。

docs内のディレクトリ構成は今はeekanjiをなぞっていると思うけど、今回は多段階リリースではなく2027/1/3リリースなので、今回仕様にして大丈夫。
```

## 2. 依頼時点の状態

- 全体計画は草案 0.2
- docs は `00-process`、`04-ai-log`、`05-decisions`、`06-requirements` など、eekanji に近い番号だった
- 半自動開発ルール v1.2 は未入手のまま、適用可否が未決だった
- リリース日は未設定だった

## 3. AI が置いた前提

| 前提 | 扱い |
| --- | --- |
| 半自動の思想は無視する | 開発者の指示として確定 |
| リリースは 2027/1/3 の一度 | 開発者の指示として確定 |
| docs 構成を本プロジェクト向けにする | 開発者の指示として実施 |
| 製品機能の定義 | 変えない |
| 要件定義書 第8章 | 製品機能ではないため、Cursor 向けに更新する |
| 過去の AI ログ本文 | 当時の記録として旧パスを残す |

## 4. このターンで実施したこと

1. `docs/` を工程名の構成へ移した
2. 半自動ルールと Excel / `.bat` 運用を、計画と要件定義書 第8章から外した
3. リリース計画を 2027/1/3 の単一リリースとして作成した
4. 決定ログ、文書一覧、Cursor ルールを更新した

設計、実装、コミット、プルリクエスト作成は行っていない。

## 5. パスの対応

| 旧 | 新 |
| --- | --- |
| `docs/00-process/` | `docs/process/` |
| `docs/04-ai-log/` | `docs/log/` |
| `docs/05-decisions/` | `docs/decisions/` |
| `docs/06-requirements/` | `docs/requirements/` |
| `docs/07-basic-design/` | `docs/basic-design/` |
| `docs/08-detailed-design/` | `docs/detailed-design/` |
| `docs/09-implementation/` | `docs/implementation/` |
| `docs/10-test/` | `docs/test/` |
| `docs/11-windows/` | `docs/windows/` |
| `docs/12-release/` | `docs/release/` |
| （無し） | `docs/plan/` |

## 6. 未決事項

- 全体計画 OP-001、OP-003〜OP-005、OP-007〜OP-009
- 要件定義 RQ-OP-001〜RQ-OP-005、RQ-OP-008、RQ-OP-009
