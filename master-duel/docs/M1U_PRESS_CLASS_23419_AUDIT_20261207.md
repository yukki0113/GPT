# M1-U 出典クラス MD_OFFICIAL_PRESS 新設と konami:23419 登録監査（2026-12-07）

集計・出典クラスのみの公開監査。カード本文全文・所持等の private データは Drive のみに保存し、本書には含めない。

## 決定と設計改訂
- ユーザー決定（2026-12-07）: 保留カード konami:23419（UR、リンク3）の日本語効果文について、新出典クラスを作って登録する案Aを正式採用。
- 設計追補: `docs/M1_INCREMENTAL_PACK_UPDATE_DETAILED_DESIGN_20261125.md` に 2026-12-07 追補を追加。コミット `5a78d58512605703f9a4026f32c71fa8abc61d15`、読み戻しバイト一致確認済み。
- クラス定義: `MD_OFFICIAL_PRESS` はコナミ公式のプレスリリース／公式告知に掲載された日本語文のみ。適用範囲は ja_text のみ。identity/attributes は OCG_SHARED のまま。受入条件は全文性（素材＋全効果の確認、要約・抜粋は不可）。将来 YAML Yugi／OCG DB に日本語文が収録された場合は U5 照合で出典追記・差し替え対象とする。

## コード変更
- `card_master_import/incremental/apply.py`（コミット `bfb8ea7f7343319b3aea301eeb73e40fe7a841b7`、読み戻し一致）:
  - `validate()`: ja_text の verification は `OCG_SHARED` と `MD_OFFICIAL_PRESS` の両方を受付。identity/attributes のゲートは OCG_SHARED のまま変更なし。
  - `desired()`: card_texts の source 接頭辞と version を実際の ja_text クラスから生成（例: version `MD_OFFICIAL_PRESS_<本文SHA-256>`）。素材アンカーの source も同一表記。
- `card_master_import/incremental/test_apply.py`（コミット `4846dacf207351e470b75b8ccb1d844f3c1e9beb`、読み戻し一致）: 合成テスト4件を追加。

## 合成テスト（実施区分: コード作成／合成テスト）
- 本実行では GitHub から取得した実ファイル（blob SHA は tree で照合）を組み立てて **リポジトリコードを直接実行できた**（前回 run の実行ブロックは再現しなかった）。
- 変更前ベースライン: 12/12 PASS。変更後: **16/16 PASS**。
  - (a) MD_OFFICIAL_PRESS の ja_text が通り、version/source が新クラスで記録される
  - (b) identity／attributes に MD_OFFICIAL_PRESS を付けると UNSUPPORTED_SOURCE_CLASS で落ちる
  - (c) 従来の OCG_SHARED 経路の既存テスト全件が引き続き PASS
  - 未知の ja_text クラスも落ちることを追加確認

## PR全文性検証（実施区分: 実データ検証）
- 出典: コナミデジタルエンタテインメント公式プレスリリース（2026-11-24付、PR TIMES 掲載、同文は MANTANWEB にも掲載）。PR生HTML SHA-256 `8d2fd20183a8315abba3e72e99eea20e9eba1210520481b3f78c90b48b0f091b`。
- 突合: yaml-yugi 個別JSON（upstream master `c54df724…`、ファイル SHA-256 `8622a575…`）の text.en と構成要素を照合。素材条件、①破壊＋ドロー、②追加P召喚、③手札を捨てて無効、①③のターン1度制限の **全要素が PR 日本語文に存在** し、欠落なし。要約・抜粋ではないことを確認（FULL_TEXT_CONFIRMED）。
- identity/attributes は同 yaml-yugi 個別JSON（名称・LIGHT・ドラゴン族・リンク3・矢印↙⬇↘・ATK2500）で OCG_SHARED として確認。同ソースの text.ja は依然 null。
- 正規化（意味不変、監査記録済み）: PR掲載で連結していた素材条件と制限文を改行で分離、素材条件の数字を全角に統一。それ以外の改変なし。本文と検証記録の全文は private 証拠JSON（Drive）にのみ保存。

## 実データ適用と本番反映（実施区分: 実データ検証／private本番反映／独立読み戻し）
- 開始時再確認: Drive HEAD は Gen14 のまま（ZIP/SQLite SHA は引き継ぎ書と一致、integrity ok、FK空、13,982件、所持301種類）。
- U3 正式コード（改修後）で Gen14 複製の候補へ 1件だけ適用: INSERT 1、再実行 no-op 1、非対象行ハッシュ保持 PASS、実ベースでのロールバック検証 PASS（障害注入後に全テーブルハッシュがベースと一致）。
- 派生索引: Gen15 をソースに M4／M5-A／M5-B を再生成（M4: 13,983 cards／12,905 tagged／76,230 facets。M5-B では対象カードが「オッドアイズ」名称グループに参加）。M5-C は STALE_HISTORICAL のまま再バインドしていない。台帳は Drive の `MD_GEN15_DERIVED_ASSETS_20261207.json`。
- 昇格手順: Gen14 HEAD／ZIP のバックアップコピーを Drive に保存 → Gen15 ZIP を Drive 保存 → 独立再取得で SHA 一致 → HEAD 再取得で競合なし（Gen14のまま）を確認 → HEAD を同一ファイルIDのまま更新 → 切替後に HEAD と参照 ZIP を独立再取得し、SHA・integrity・FK・件数・対象カードの名称／効果／レア検索を再検証。
- 結果: **Gen15**、snapshot `md-prod-015-card-23419-press-20261207`、SQLite SHA-256 `906e144c4940b13a0d04445e4e4bbf14e7ebd6ecd12c6a5fbdee13f5a1061990`、ZIP SHA-256 `529d3dbd36ab6ccc9d59ef8de213057684e17c877f6a218a4a1335932b5cff71`、カード 13,982 → **13,983件**、所持 301種類は不変。

## 未実施・保留
- 他の保留3件（konami:23298／23297／23303）は今回一切触れていない（MISSING_JAPANESE_EFFECT のまま）。
- カオティック・ホライズンの新規 M1-U ランは今回の範囲外。
- konami:23419 の OCG_SHARED 本文への差し替えは、将来 yaml-yugi／OCG DB に日本語文が収録された時点の U5 対象。
- M6 フルデッキ構築の PASS 主張はしない（M5-C STALE のため）。
