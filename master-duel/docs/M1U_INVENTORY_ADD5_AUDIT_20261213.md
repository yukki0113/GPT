# 所持申告5件（UR）の追加反映 監査 — 2026-12-13

## 結論

ユーザーが 2026-12-13 にチャットで申告した UR 5件の所持を、所持バッチ1件として反映し、本番を **Gen20** に昇格した。変更は所持系3テーブル（inventory / inventory_batches / inventory_history）のみで、カード本体・効果文・規制には一切触れていない。

## 反映内容（before → after）

| card_id | カード | before | after |
|---|---|---|---|
| konami:14193 | 混沌の戦士 カオス・ソルジャー | 未登録（UNKNOWN） | 1枚 KNOWN_POSITIVE |
| konami:14301 | サイバネット・マイニング | 未登録（UNKNOWN） | 1枚 KNOWN_POSITIVE |
| konami:18510 | ファイアウォール・ドラゴン・シンギュラリティ | 未登録（UNKNOWN） | 1枚 KNOWN_POSITIVE |
| konami:15524 | 天霆號アーゼウス | 0枚 KNOWN_ZERO | 1枚 KNOWN_POSITIVE |
| konami:15032 | アクセスコード・トーカー | 0枚 KNOWN_ZERO | 1枚 KNOWN_POSITIVE |

- バッチ: `md-inventory-20261213-user-declared-ur5-absolute`（source: user_chat_explicit_declaration、mode: ABSOLUTE_SET）
- 申告枚数は絶対枚数として扱った。対象5件はいずれも未登録（UNKNOWN）または 0枚（KNOWN_ZERO）だったため、絶対値セットと増分のどちらの解釈でも結果は「1枚・KNOWN_POSITIVE」で一致する。
- 所持集計: 行総数 301 → **304**（新規行は3件。15524 と 15032 は既に KNOWN_ZERO として 301 に数えられていたため行は増えない）、KNOWN_POSITIVE 種類 193 → **198**（ちょうど +5）、KNOWN_ZERO 108 → 106。

## 「ネガロギア アーゼウス」の扱い

- 申告名「ネガロギア アーゼウス」は DB 内に存在しない（「ネガロギア」「ロギア」の名称検索は0件、「アーゼウス」を含むのは konami:15524 のみ）。
- ユーザー本人が、この呼称は天霆號アーゼウス（konami:15524）のことであると確認したため、同カードへ反映した。確認なしの読み替えはしていない。
- 上流調査・新規カード登録は不要となり、実施していない。

## 実施区分別

- **コード作成**: なし（新規コード・設計変更なし。バッチ適用は既存の所持バッチ慣例〈inventory_batches payload＋inventory upsert＋inventory_history before/after〉に従った作業スクリプトで実施）。
- **合成テスト**: なし（コード変更がないため）。
- **実データ検証**: 開始時に HEAD→ZIP→SQLite を再取得し Gen19 無変更（SHA・integrity・FK・14,032件・所持301種類）と対象5件の現状態を実測。候補DBで変更テーブルが所持系3テーブルに閉じること、非対象テーブルの順序付きダンプハッシュ保持、再実行 no-op、ロールバックでベースと完全一致、integrity ok／FK空を確認。
- **private本番反映**: Gen19 HEAD・ZIP のバックアップ → Gen20 ZIP・バッチ・差分・private監査・Gen20派生索引3点＋シード＋台帳を Drive DBフォルダへ保存 → アップロード ZIP の独立再取得で SHA 一致 → HEAD 切替直前の競合再確認（Gen19のまま）→ HEAD を同一ファイルIDで Gen20 に更新。
- **独立読み戻し**: 切替後に HEAD と参照 ZIP を再取得し、SHA・integrity・FK・件数（カード14,032／所持304行）・5件全ての所持値と履歴行を確認。
- **未実施**: 新規カード登録、上流（yaml-yugi 等）の調査、検索・索引仕様の変更はいずれも行っていない。

## 新世代情報

- 世代: **20**
- snapshot: `md-prod-020-inventory-add5-20261213`
- SQLite SHA-256: `4aac479874acbed79972a1888862cfc06b2eb44c1be7ee37a724fab339ab5561`
- ZIP SHA-256: `0e44550f50756944a7ae218c13dc02e1346c462dad4d1191969a7c00c4da95de`
- 件数: カード **14,032**（不変）、所持 304行（KNOWN_POSITIVE 198種類／KNOWN_ZERO 106種類）、schema v4

## 派生索引（Gen20、正式再生成・SHA書き換えなし）

- M4: 14,032 cards / 12,954 tagged / 76,670 facets（SQLite SHA `c7c5aa3b…`）
- M5-A: 3 themes / 150 relations / 3 engines（SQLite SHA `d131e27e…`）
- M5-B: 588 groups / 2,311 support / 6,789 members / 7,908 refs（SQLite SHA `8be3beba…`）
- 今回の変更は所持のみで、派生索引はいずれも inventory を入力に含まない。再生成後の論理ダンプは Gen19 索引とソースピンのメタデータを除き完全一致。M5-C は STALE のまま。
