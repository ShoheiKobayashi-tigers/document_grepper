# AI やり取り記録: 工程内自立、GitHub 配布、開発者作業の Issue 化

| 項目 | 内容 |
| --- | --- |
| 文書ID | LOG-2026-12-29-007 |
| 日付 | 2026-12-29 |
| 工程 | 0 移行・全体計画 |
| 状態 | 記録済み |

## 1. ユーザープロンプト（原文）

```
全ての工程において工程内は自立して進めてよい。コミットアンドプッシュは草案の作成と修正後に行う。

リリースはgithubからダウンロードする形式とする。
開発者側で承認以外に行わなければならないタスクがあればissueを起票する。
```

## 2. 依頼時点の状態

- 工程: 0 移行・全体計画
- 全体計画書は草案 0.4。方針は開発者が OK とした
- 自立範囲は未決 OP-004。既定は草案作成まで
- コミットとプッシュは、開発者が依頼したときに行う運用だった
- 配布先は未決 OP-006
- 前回確認の AI ログは未コミットだった

## 3. AI が置いた前提

| 前提 | 扱い |
| --- | --- |
| 工程内自立 | 全ての工程に適用する。承認、次工程着手、未承認仕様の実装は行わない |
| コミットとプッシュ | 草案の作成後と修正後に行う。都度の依頼は待たない |
| プルリクエスト | 作成とマージは、開発者が依頼したときに行う。単位は工程のまま |
| 配布 | GitHub からダウンロードする。配布物は GitHub Releases に置く。NFR-005 の Python 不要とユーザー単位インストールは維持する |
| 配布物の具体形式 | インストーラか zip か等は基本設計で決める |
| Issue | 承認以外の開発者作業を起票する。承認そのものは起票しない |
| 文書状態 | 草案のまま。承認済みにはしない |
| 受け渡し原文 | 改変しない |

## 4. このターンで実施したこと

1. 全体計画、文書化方針、Cursor 開発ルール、常時ルール、リリース計画、要件草案、決定ログを更新した
2. OP-004 と OP-006 を解消した
3. NFR-005（配布） に GitHub からのダウンロードを追記した
4. 承認以外の開発者作業として、次の Issue を起票した
   - [#1 受け渡し要件の未入手資料を提供できるか確認する](https://github.com/ShoheiKobayashi-tigers/document_grepper/issues/1)
   - [#2 ブランチ運用を決める](https://github.com/ShoheiKobayashi-tigers/document_grepper/issues/2)
   - [#3 探三郎にあって現行要件に無い機能の採否を決める](https://github.com/ShoheiKobayashi-tigers/document_grepper/issues/3)
   - [#4 ネットワーク共有を初期リリースに含めるか決める](https://github.com/ShoheiKobayashi-tigers/document_grepper/issues/4)
   - [#5 Excel の数式と保存済み計算結果の取得規則を決める](https://github.com/ShoheiKobayashi-tigers/document_grepper/issues/5)
   - [#6 性能測定に使う Windows 実機条件を固定する](https://github.com/ShoheiKobayashi-tigers/document_grepper/issues/6)
   - [#7 Windows 実機で導入から検索・CSV 出力まで確認する](https://github.com/ShoheiKobayashi-tigers/document_grepper/issues/7)
5. 草案の修正後として、コミットとプッシュを行う

## 5. 残していること

- 工程 0 の承認は開発者が行う
- 工程 1 の残成果物は、工程 0 の承認後に揃える
- 配布物の具体形式は基本設計で決める
