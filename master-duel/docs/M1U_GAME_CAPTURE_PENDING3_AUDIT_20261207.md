# M1-U 保留3件の MD_GAME_CAPTURE 登録監査（2026-12-07）

公開監査（集計・出典クラス・証拠の所在とSHAのみ。カード本文全文・画像・所持等の private データは含まない。private 監査は Drive `MD_M1U_GAME_CAPTURE_PENDING3_AUDIT_20261207.json`）。

## 結論

- 既設の出典クラス **`MD_GAME_CAPTURE`** の経路を再利用し（クラス新設・コード変更なし）、2026-11-24実装イベント「ザ・レルム・オブ・トリニティ」の U2 保留3件をまとめて登録した：
  - **konami:23298**（SR、闇／炎族／星10／3300／0、特殊召喚・効果モンスター）
  - **konami:23297**（R、通常罠）
  - **konami:23303**（R、永続魔法）
- 本番は **Gen17 → Gen18** に昇格。カード 14,029 → **14,032件**、所持301種類不変、schema v4。
- これにより、既知の保留カードは **全件解消**（同イベントの保留4件目は konami:23419 で、MD_OFFICIAL_PRESS で先行解決済み）。

## 新世代

- snapshot: `md-prod-018-pending3-game-capture-20261207`
- SQLite SHA-256: `ab089a04597e1eefd6aa834ee2109cc387a4accd54141b18469e524457661152`
- ZIP SHA-256: `75850f450609ce1eae6aef847134b466f0c516f8e956e11767a2f3f6b83c5972`
- 対象3件の card_texts version はいずれも `MD_GAME_CAPTURE_<text sha256>` で記録（OCG_SHARED と偽っていない）。cards の source も identity の実クラス `MD_GAME_CAPTURE:` で記録。

## 証拠（private、Driveのみ）

- 23298: `MD_M1U_GAME_CAPTURE_EVIDENCE_23298_20261207.jpg`、SHA-256 `f287709a57f98b5414738eedaf2eece0b146d26d76c752c23d0c821e4a6d34d3`
- 23297: `MD_M1U_GAME_CAPTURE_EVIDENCE_23297_20261207.jpg`、SHA-256 `b858d95a438f94ef17800f460575bee821f30bacf5b01cdc71478673860bbbd1`
- 23303: `MD_M1U_GAME_CAPTURE_EVIDENCE_23303_20261207.jpg`、SHA-256 `69dc7499491d9906082df136107549b233690479d66e513a0c883e802ee4cb52`
- GitHub には画像・本文全文を載せていない。

## 転記と照合

- 各画像を実際に読み、主担当の下書きと文字単位で再照合した（23298のカード名と各小字箇所は拡大クロップで確認）。日本語本文は yaml-yugi 英語テキストと構成要素単位で突き合わせ、3件とも欠落・誤読なし。
- **23298のカード名について**：yaml-yugi の name.ja（ルビ除去）および U2 の名称対応記録は「イオマグマ」系だったが、ゲーム内表示そのものは「イオマグア」と読める（拡大クロップで2回の独立読みが一致。韓国語名 요마그아 も末尾アを支持）。MD_GAME_CAPTURE の受入規律に従い **ゲーム内表示を正** として登録し、この不一致は U5 後日照合の対象として明記する。
- 23297の名称「猜疑神パラノイア」は、ゲーム内では「猜疑神」にディストラストのルビが付く。DB のルビ除去慣例に従い U2 記録と同表記で登録。
- 基本項目の上流照合：23298（DARK／Pyro／星10／3300／0／MDレアSR）、23297（Trap／Normal／MDレアR、series: Trap Monster）、23303（Spell／Continuous／MDレアR）が yaml-yugi 現行個別レコードと全項目一致。
- 正規化：画面表示からの意味を変えない表記正規化のみ（数字の全角統一、DB慣例に沿った効果単位の改行分離）。詳細は private 監査に記録。
- craftable：3件とも生成コントロールが有効表示されレア別 CP -30 のコストが表示されていることを直接証拠として **YES** と記録した（23302の前例に倣う。パック収録からの推測ではない）。U5 照合の対象とする。

## コード・合成テスト

- コード変更：**なし**（MD_GAME_CAPTURE は設計・コードとも実装済みで、そのまま再利用した）。
- 合成テスト：リポジトリコードを直接実行し、incremental 全体 **60/60 PASS**（test_apply 20/20、test_normalize 21/21、test_event_discovery 17/17、test_u4_index_schema 2/2）。回帰なし。

## 実データ検証

- 開始時に Drive HEAD → ZIP → SQLite を再取得し、Gen17 のまま無変更（SHA・integrity・FK・14,029件・所持301種類）を確認してから着手した。
- U3 実ベース適用（正式コード、Gen17複製へ1バッチで3件）: INSERT 3／再実行 no-op（3件）／非対象テーブルハッシュ保持／障害注入ロールバック（14,029件維持）／integrity・FK PASS。konami:23419 の MD_OFFICIAL_PRESS 表記と konami:23302 の MD_GAME_CAPTURE 表記は不変。所持301行・規制215行も不変。

## 派生索引（Gen18、Drive保存）

- M4: 14,032 cards / 12,954 tagged / 76,670 facets（SQLite SHA-256 `642d0e1d273f0ef25e1444b3f1af2d13cf17d2e0fd5b85175278cdfd3ee13f90`）。既存カード分は Gen17 索引と論理一致（76,648 facets 保持）。3件の名称・効果キーワード・レアで検索可能。
- M5-A: 3 themes / 150 relations / 3 engines（SQLite SHA-256 `337280bab448a717506b12173ade69fb16373a0226a97f9a66b1ccb350a1c984`）
- M5-B: 588 groups / 2,311 support / 6,789 members / 7,908 refs（SQLite SHA-256 `26cf35bb54c801bd03dd6e5ffe1a21926244fa7c48f86ebf0e801bc851eeacb2`）
- M5-C は STALE_HISTORICAL のまま再バインドしていない。

## 本番昇格と独立読み戻し

- Gen17 の HEAD／ZIP バックアップを Drive に保存 → Gen18 ZIP・バッチ・差分・証拠画像3点・private監査・派生索引一式を Drive DBフォルダへ保存 → アップロード ZIP を独立再取得し SHA 一致 → HEAD 切替直前に HEAD の更新時刻が Gen17 時点のままであることを確認 → HEAD を同一ファイルIDで Gen18 に更新。
- 切替後の独立読み戻し：HEAD（Gen18）と参照 ZIP を再取得し、SHA・integrity・FK・件数（14,032）・3件の名称／レア／craftable／version 表記・23419／23302 の表記維持を再検証 PASS。

## 未実施・範囲外

- Gen18 での M6 フルデッキ構築は未実施（M5-C STALE のためゲートを回避しない）。
- 23298 の名称表記（イオマグア vs イオマグマ）は U5 後日照合で再確認する。
