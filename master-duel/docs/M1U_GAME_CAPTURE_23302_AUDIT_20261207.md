# M1-U 出典クラス MD_GAME_CAPTURE 新設と konami:23302 登録監査（2026-12-07）

公開監査（集計・出典クラス・証拠の所在とSHAのみ。カード本文全文・画像・所持等の private データは含まない。private 監査は Drive `MD_M1U_GAME_CAPTURE_23302_AUDIT_20261207.json`）。

## 結論

- ユーザー承認に基づき、新出典クラス **`MD_GAME_CAPTURE`** を新設し、カオティック・ホライズン（2026-12-04実装イベント）の唯一の未解決カード **konami:23302** を登録した。
- 本番は **Gen16 → Gen17** に昇格。カード 14,028 → **14,029件**、所持301種類不変、schema v4。

## 新世代

- snapshot: `md-prod-017-card-23302-game-capture-20261207`
- SQLite SHA-256: `0cd2492e5543956a290286c8dbabd32c3de36cd154d957579ec0757ee7cc70ef`
- ZIP SHA-256: `cf60616c00c70c33710accabec48e3caf5f7b4881186a64151af01c95303e233`
- 対象カードの card_texts version: `MD_GAME_CAPTURE_fb082c4fd6545fb7e36ec49f26c3d63c4e7bf87d1ab180c2876a5efa7304dadd`（OCG_SHARED と偽っていない）

## 出典クラス MD_GAME_CAPTURE

- 定義・適用範囲・受入条件は詳細設計の2026-12-07追補に記載。要点: ユーザーがMDゲーム内のカード詳細表示を撮影したスクリーンショット由来の日本語名・日本語文のみを受け付ける。適用は **identity と ja_text のみ**で、attributes は OCG_SHARED のまま（ゲートは緩めない）。ja_pendulum_effect には適用しない。
- 受入条件: ゲーム内詳細表示の撮影であること／上流構造化ソースで確認できる基本項目と表示が全項目一致すること／転記に文の追加・言い換え・翻訳補完をしないこと（表記ゆれの正規化は監査に記録）。
- 証拠画像は private 証拠として Drive のみに保存（ファイル名 `MD_M1U_GAME_CAPTURE_EVIDENCE_23302_20261207.jpg`、SHA-256 `8aea358e65992bf7e90dcc57d24b76b61636cf18d07503ae155d790bf9f3deb1`）。GitHub には載せない。
- 将来 YAML Yugi／OCG DB に日本語名・本文が収録されたら U5 後日照合で出典追記・差し替え対象とする（設計追補に明記）。

## コード変更（custom.github-artifacts 経由）

- 設計追補コミット: `381cb633d413139367c89955855076fc98ef64a2`
- `card_master_import/incremental/apply.py` コミット: `eb2e1df337227dc314ee69e32f978406ca7b12a9` — validate() が identity で OCG_SHARED と MD_GAME_CAPTURE、ja_text で OCG_SHARED／MD_OFFICIAL_PRESS／MD_GAME_CAPTURE を受け付けるよう改修（attributes のゲートは不変）。desired() の cards.source は identity の実クラスで記録する。
- `test_apply.py` コミット: `ebc3cf78467da8ff2d86a9693f019352edc82be1` — 合成テスト4件追加。
- 3ファイルとも push 後に読み戻しバイト一致を確認。

## 合成テスト

- test_apply: 16 → **20/20 PASS**（追加分: MD_GAME_CAPTURE の identity＋ja_text 通過と表記（card_texts version／source、cards source の実クラス表記）、attributes への流用は却下、MD_OFFICIAL_PRESS の identity 流用は却下、未知の identity クラスは却下）。
- incremental 全体: **60/60 PASS**（test_apply / test_normalize / test_event_discovery / test_u4_index_schema）。既存経路の回帰なし。

## 実データ検証

- 開始時に Drive HEAD → ZIP → SQLite を再取得し、Gen16 のまま無変更（SHA・integrity・FK・14,028件・所持301種類）を確認してから着手した。
- スクリーンショットと上流構造化ソース（yaml-yugi 個別レコード、konami_id 23302）の照合: 属性（地）・種族（獣族）・レベル（2）・攻守（0／1600）・種族タイプ行（Beast / Effect）・MDレア（R）が **全項目一致**。日本語本文の転記は英語テキストと構成要素単位で突き合わせ、欠落がないことを確認した。
- 正規化: 画面表示からの意味を変えない表記正規化のみ（数字の全角統一、DB慣例に沿った改行分離）。詳細は private 監査に記録。
- craftable: ゲーム内詳細画面で生成コントロールが有効表示され R CP -30 のコストが表示されていることを直接証拠として **YES** と記録した（パック収録からの推測ではない）。従来の運用基準「不明なら UNKNOWN」は維持し、本件は証拠がある場合の記録である。Gen16 時点の md_catalog に YES の既存行はなく、証拠に基づく初の YES である。U5 照合の対象とする。
- U3 実ベース適用（正式コード、Gen16複製）: INSERT 1／再実行 no-op／非対象テーブルハッシュ保持／障害注入ロールバック（14,028件維持）／integrity・FK PASS。konami:23419 の MD_OFFICIAL_PRESS 表記は不変。所持301行・規制215行も不変。

## 派生索引（Gen17、Drive保存）

- M4: 14,029 cards / 12,951 tagged / 76,648 facets（SQLite SHA-256 `bf751807d125c30792b0ed3638f0cf65b2b1070b507d8b2139103e67bdc35cf5`）。既存カード分は Gen16 索引と論理一致（76,638 facets 保持）。対象カードは効果キーワードで検索可能。
- M5-A: 3 themes / 150 relations / 3 engines（SQLite SHA-256 `91c2cb641f25933c8c736b661ff702872b5a132064b82c383c03cb5985353f47`）
- M5-B: 588 groups / 2,309 support / 6,789 members / 7,908 refs（SQLite SHA-256 `d0326f4d8c4f7dc564f804151bb34497b29c2a789f5959c9a6bc626984bd516d`）。対象カードは「森の聖獣」名称グループに参加。
- M5-C は STALE_HISTORICAL のまま再バインドしていない。

## 本番昇格と独立読み戻し

- Gen16 の HEAD／ZIP バックアップを Drive に保存 → Gen17 ZIP・バッチ・差分・証拠・監査・派生索引一式を Drive DBフォルダへ保存 → アップロード ZIP を独立再取得し SHA 一致 → HEAD 切替直前に最新 HEAD を再取得し Gen16 のままであることを確認 → HEAD を同一ファイルIDで Gen17 に更新。
- 切替後の独立読み戻し: HEAD（Gen17）と参照 ZIP を再取得し、SHA・integrity・FK・件数（14,029）・対象カードの名称／効果キーワード／レア検索・23419 の表記維持を再検証 PASS。

## 未実施・範囲外

- 保留3件（konami:23298 / 23297 / 23303）には触れていない。
- Gen17 での M6 フルデッキ構築は未実施（M5-C STALE のためゲートを回避しない）。
