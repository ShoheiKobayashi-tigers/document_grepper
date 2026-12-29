# document_grepper 開発文書

Excel / Word / ソースコードを横断検索する Windows デスクトップツールの開発記録である。開発方式はウォーターフォールとする。探三郎の上位互換を想定する。リリースは 2027/1/3 の一度とする。

## 現在地

- 工程: 4 実装。草案。未承認
- 状態: 工程 0 と要件定義は 2026-12-29、基本設計と詳細設計は 2026-12-30 に承認済み。実装は草案
- リリース: 2027/1/3。多段階リリースにはしない。GitHub からダウンロードする
- 要件定義: 承認済み
- 基本設計: 承認済み
- 詳細設計: 承認済み
- 作業ブランチ: `process/04-implementation`
- ブランチ: 承認済みは `main`。工程ごとの作業ブランチを置く
- 工程内: 全ての工程で自立して進めてよい。次工程へは前工程の承認後に進む
- プルリクエスト単位: 工程ごと。成果物単位では切らない
- コミットとプッシュ: 草案の作成後と修正後に行う
- 開発者作業: 承認以外は GitHub Issue にする
- 半自動開発ルール: 適用しない
- 文書配置: ディレクトリとファイルに通番を付ける
- 次工程: テスト。開始は実装の承認後
- 入力: 承認済み要件定義、承認済み基本設計、承認済み詳細設計

## 読む順

1. [全体計画書](./00-process/01-overall-plan.md)
2. [リリース計画](./01-plan/01-release-plan.md)
3. [文書化方針](./00-process/02-documentation-policy.md)
4. [Cursor 開発ルール](./00-process/03-cursor-development-rules.md)
5. [要件定義書](./04-requirements/01-requirements.md)
6. [要件の再編記録](./04-requirements/02-reorganization-note.md)
7. [受け渡し要件（原文）](./04-requirements/00-source/01-handoff-requirements.md)
8. [要件ディレクトリ](./04-requirements/README.md)
9. [決定ログ](./03-decisions/01-decision-log.md)
10. [AI やり取り記録](./02-log/README.md)
11. [移行依頼の原文](./02-log/2026-12-29/001-migrate-and-overall-plan.md)
12. [工程単位 PR と要件再編の原文](./02-log/2026-12-29/002-pr-unit-and-requirements-rewrite.md)
13. [半自動ルール無視と単一リリースの原文](./02-log/2026-12-29/003-ignore-semiauto-and-single-release.md)
14. [ディレクトリとファイルのナンバリング](./02-log/2026-12-29/004-number-docs-dirs-and-files.md)
15. [方針確認後のプッシュ](./02-log/2026-12-29/005-push-process-docs.md)
16. [Cursor 自立開発の手順確認](./02-log/2026-12-29/006-confirm-cursor-autonomy.md)
17. [工程内自立、GitHub 配布、開発者作業の Issue 化](./02-log/2026-12-29/007-autonomy-commit-github-issues.md)
18. [Issue 回答の確認](./02-log/2026-12-29/008-review-updated-issues.md)
19. [Issue 再確認](./02-log/2026-12-29/009-review-updated-issues-again.md)
20. [Issue #8 の再確認](./02-log/2026-12-29/010-review-issue-8-disk.md)
21. [Issue #8 のメモリ確認](./02-log/2026-12-29/011-review-issue-8-ram.md)
22. [Issue #8 のクローズと Issue #9 の確認](./02-log/2026-12-29/012-review-issue-8-close-and-9.md)
23. [要件定義のセルフレビューループ](./02-log/2026-12-29/013-requirements-self-review.md)
24. [Issue #10 の採用と工程 0 の承認](./02-log/2026-12-29/014-issue-10-and-process-0-approval.md)
25. [要件定義の承認と基本設計の開始](./02-log/2026-12-29/015-approve-requirements-start-basic-design.md)
26. [Issue #11 #12 #13 の確認](./02-log/2026-12-29/016-review-issues-11-12-13.md)
27. [Issue #11 の PySide6 採用確認](./02-log/2026-12-29/017-review-issue-11-pyside6.md)
28. [基本設計のセルフレビューとプルリクエスト](./02-log/2026-12-29/018-basic-design-self-review-and-pr.md)
29. [プルリクエスト #14 のコメント確認](./02-log/2026-12-29/019-review-pr-14-comments.md)
30. [基本設計の承認記録](./02-log/2026-12-30/001-record-basic-design-approval.md)
31. [詳細設計の開始](./02-log/2026-12-30/002-start-detailed-design.md)
32. [Issue #15 の見た目判断確認](./02-log/2026-12-30/003-review-issue-15-visual.md)
33. [詳細設計のプルリクエスト作成](./02-log/2026-12-30/004-create-detailed-design-pr.md)
34. [詳細設計の承認記録](./02-log/2026-12-30/005-record-detailed-design-approval.md)
35. [詳細設計](./06-detailed-design/README.md)
36. [実装の開始](./02-log/2026-12-30/006-start-implementation.md)
37. [実装](./07-implementation/README.md)

## ディレクトリ

| パス | 内容 |
| --- | --- |
| `00-process/` | 全体計画、文書の残し方、Cursor 開発ルール |
| `01-plan/` | 2027/1/3 の単一リリース計画 |
| `02-log/` | AI とのやり取り、プロンプト原文 |
| `03-decisions/` | 決定ログ |
| `04-requirements/` | 要件定義。原文は `00-source/`。レビュー記録は `99-reviews/` |
| `05-basic-design/` | 基本設計。2026-12-30 に承認済み |
| `06-detailed-design/` | 詳細設計。2026-12-30 に承認済み |
| `07-implementation/` | 実装メモ。草案。未承認 |
| `08-test/` | テスト。承認後に作成する |
| `09-windows/` | Windows 実機確認。承認後に作成する |
| `10-release/` | 配布と受入。承認後に作成する |
