# OPAS改修 Project — 新スレッド引き継ぎ書

- **作成日:** 2026-12-07（JST）
- **既存資料の最終主要作業日:** 2026-10-16（Git・Driveの現物を2026-12-07に再確認）
- **目的:** 新しいChatGPTスレッドで、経緯を再説明せず、既存の調査・設計・提案資料の続きから作業を再開するためのハンドオフ
- **状態:** 現行UIの主要画面調査と主要4導線のTo-Be設計は概ね完了。**15枚の改善提案資料の骨組み（Google Slides）まで作成済み。現在の主な未完了は、実機SSを使った最終As-Is/To-Be比較資料の制作、効果測定、実装難易度整理、独立デモ化。**

> **新スレッドのGPTへ：最初にこのファイルを読んでください。** 画面仕様を推測で再生成したり、一から調査・設計し直したりしないこと。テキスト正本はGitHub、画像一次証拠はDrive、作業中の画面・遷移・課題の台帳はGoogle Sheetsにあります。必要になった対象だけを参照してください。

---

## 1. プロジェクト概要

### 1.1 名称・背景

仮称 **「OPAS改修でひと山当てよう Project」**。大阪市の公共スポーツ施設予約システム **OPAS**（`reserve.opas.jp`）について、実利用者でありSEでもある発案者の一次情報を基に、スマートフォンUX改善を提案する自主プロジェクト。

発端は利用者自身の主に次の2つの不満。

1. **スマートフォンで使いにくい。** 横長の表が画面外にはみ出す、縦長メニューが続く、長いお知らせの後にログイン欄がある、住所等の長い値が見切れる。
2. **毎月の抽選申込が手間。** サークル利用で「同じ施設・同じ種目・同じ時間帯を毎週土曜など複数日に申し込む」定型作業を繰り返す。結果発表後も当選の確定／辞退を1件ずつ繰り返す。

単なる不満の列挙ではなく、実機SSによる **As-Is監査 → 課題の根拠化 → To-Be画面設計 → モック／デモ → 改善提案書 → 案件化・受注可能性の検討** まで進める構想。商談・受注は未実施。過去の会話で **100万円受注** をチャレンジ目標に掲げたが、売上予測や受注見込みが確定したわけではない。

### 1.2 スコープと優先度

| 区分 | 対象 | 方針 |
|---|---|---|
| **P0／詳細設計** | ログイン前トップ、空き照会・通常予約、抽選申込、抽選結果照会・確定 | 画面遷移・改善ワイヤーまで作成。提案の主役。 |
| **P1／簡易改善** | 予約照会・取消、利用者設定変更、ログイン後メニュー、利用実績等 | 重要な問題点とUI改善方針を示す。全画面モックは不要。 |
| **P2／別検討** | 利用者登録／会員更新、本人確認、居住要件、口座振替等 | 画面改善とは分離して制度・業務・契約上の実現可能性を調査する。 |

**全画面を再設計するプロジェクトではない。** 主要導線を選び、実機根拠と改善効果を示す「最小十分な改善提案」に集中する。

---

## 2. これまで実施したこと・重要なマイルストーン

| 時期 | 実施内容・決定事項 |
|---|---|
| 2026-10-09頃 | 既存会話から本Projectへハンドオフ。WorkによるOPAS実サイト調査を試したがTLS接続エラーで断念。iPhone 16のユーザー撮影SSを一次証拠にする方針へ。Driveの証拠フォルダとGitHub `opas/` を整備。 |
| 2026-10-09 | ログイン前・ログイン後・空き照会・通常予約の実機調査。通常予約は**同日複数時間帯選択可能／複数日同時申込不可**と判明し、初期誤認を訂正。 |
| 2026-10-09〜13 | 予約照会・取消、利用実績、抽選申込、抽選結果照会（辞退経路中心）、利用者設定変更の連続SSを取得。画面遷移・UI監査台帳を作成。 |
| 2026-10-13 | `As-Is画面遷移設計書 v0.1` と主要導線のTo-Be対象を確定。実機SSの連続取得フェーズを一区切り。 |
| 2026-10-15 | 抽選申込のTo-Beを起案。既存のお気に入りが **施設＋ジャンル（種目）まで固定** できること、施設から探すと約40〜50施設の縦一覧になることを反映。 |
| 2026-10-16 | 抽選申込のTo-Beを **複数日一括候補選択** に拡張。ただし各候補は独立した1申込、1申込1区分・1抽選番号を維持。GPT用ワイヤー仕様 v0.2 を正本化。 |
| 2026-10-16 | 抽選結果照会・確定のカード一覧＋複数選択／一括確定・辞退案と、抽選業務の申込→抽選→結果処理の全体フローを作成。 |
| 2026-10-16 | ログイン前トップ、通常予約のTo-Be設計と概念画像を作成。通常予約の画像生成で複数日一括予約が紛れ込んだため不採用・訂正を繰り返し、**正本MDの業務ルールを優先**することを確認。 |
| 2026-10-16 | 提案用の **15枚構成Google Slides骨組み v0.1** を作成し、Gitにも構成の正本MDを保存（PR #2054をmainへmerge）。 |
| その後の合意 | 比較画像の **As-Isを生成AIが描き直すのは不適切**。現存する比較画像はラフ。**最終版のAs-Isは取得済み実機SSをそのまま／トリミングして使用する。** To-Beのみモック化する。 |

主な関連PR：[#1902 初期構成](https://github.com/yukki0113/GPT/pull/1902)、[#1904 通常予約As-Is反映](https://github.com/yukki0113/GPT/pull/1904)、[#2044 抽選申込ワイヤーv0.2](https://github.com/yukki0113/GPT/pull/2044)、[#2049 抽選結果＋全体フロー](https://github.com/yukki0113/GPT/pull/2049)、[#2051 ログイン比較ワイヤー記録](https://github.com/yukki0113/GPT/pull/2051)、[#2052 通常予約To-Be](https://github.com/yukki0113/GPT/pull/2052)、[#2054 提案資料骨組み](https://github.com/yukki0113/GPT/pull/2054)。

---

## 3. As-Is監査で確認できたこと

### 3.1 共通UI課題

- **横長のPC向け表**が空き状況、施設選択、予約一覧／詳細、抽選申込、抽選結果一覧に繰り返し登場。iPhone 16では横スクロールを要求され、表が縦にも複数続く。
- **縦長の情報構成。** ログイン前にお知らせ全文が続き、ログイン後メニューや設定変更も縦に長い。
- **業務制約の後出しエラー。** 通常予約の複数日、抽選申込の複数区分、申込上限。
- **定型業務の反復。** 抽選申込と当選確定／辞退を1件ずつ処理。
- **表示欠落。** 利用者登録内容確認で住所等の長い値が途中で見切れ、スクロールでも全文を見られない例。

### 3.2 ログイン前トップ

- OPASロゴ、DigiCert表示、長い「お知らせ」、`ページの最後へ▼`、その下方にログイン欄。
- **iPhone 16で初期表示からログイン欄まで約13スクロール**（利用者実測）。
- `ページの最後へ` は存在するが、目的を明示した `ログインへ` ではない。
- ログイン欄の下に `空き状況照会` 等、未ログインで使える機能。

### 3.3 ログイン後・会員更新

- ログイン後の処理選択：空き照会・予約／予約照会・取消／利用実績照会／抽選申込／抽選照会確定／利用者設定変更／本日のお知らせ／操作履歴照会／口座引落予定額照会／ログアウト等。
- 更新対象者には `利用者更新期限のお知らせ` がログイン直後に挟まる例がある。**2026-10-09のSSでは更新期限が2026-11-30** と表示され、管理団体窓口での継続申請処理を案内。これは**撮影時点の証拠**であり、現在の更新期限を示すものではない。
- メニューおよび利用者設定変更内には、調査した範囲で `利用者登録継続申請`／会員更新メニューは見当たらない。会員更新は窓口での資料受取・捺印→郵送のみで、オンライン更新手段は存在しない。暗証番号変更は会員更新とは別。
- 設定の処理選択には、登録内容確認・お気に入り削除・通知用メールアドレス変更・ログイン用パスワード変更・通知設定・暗証番号変更等が並ぶ。登録内容SSは利用者がほぼマスキング済み。深い設定機能は個人情報露出のため追跡を打ち切った。

### 3.4 **通常予約**（抽選と混同厳禁）

確認した経路例：

```text
照会方法選択
→ 利用目的（大分類）
→ 利用目的（小分類）
→ 施設絞り込み（複数施設選択可）
→ 施設別空き状況照会
→ 申込内容入力
→ （料金・最終確定以降は未確認）
```

- **同じ利用日の複数時間帯は同時選択できる**（根拠：エラー文等による業務ルール。実機SS 05_4はその証拠ではない）。従来の例「10/10 09:00–10:00＋10:00–11:00が併記」は読み違いで、実際は09:00〜11:00の2時間枠セル1つの選択である。
- **異なる利用日は同時に申し込めない**。エラー文：`複数の利用日を同時に申込できません`。
- 施設選択表・空き状況表はスマホ幅を超える。申込入力には施設／日付／時間帯／面数／ジャンル／利用人数等。
- 予約照会・取消は一覧・詳細がともに横長表。取消完了の画面は経路表示から分かる部分もあるが、**実際の取消確定を行ったとは扱わない**。
- 利用実績照会は `実績なし` 状態を取得。実績ありの表示は未確認。

### 3.5 **抽選申込**

入口に3経路（追加SSは申込期間外で取得できなかったが利用者の実使用で確認）：

1. `利用目的から絞り込む`：大分類 → 小分類 → グループ・場所 → 対象選択。
2. `施設を選択する`：約40〜50施設の縦長一覧 → 種目選択 → 対象選択。利用者はあまり使わない。
3. `お気に入りの施設で照会する`：**施設＋ジャンル（種目）が固定済み**。利用者は最もよく使う。

抽選対象選択は日付×時間帯の横長表。**1申込は1区分（時間帯）**。複数区分を選ぶと `複数の区分（時間帯）を選択することはできません。区分（時間帯）を1つだけ選択してください。`。また一利用日の申込制限回数があり、超過時にエラー。`時間帯任意` の経路がある。

現行では同条件の別日を申し込む際も1件ずつ反復する。各申込には個別の抽選番号が対応する。抽選申込完了画面の最終確定は未実行／未検証。

### 3.6 抽選結果照会・確定／辞退

- 結果一覧には **1件を選択して照会／確定／辞退** する仕組み（ラジオ選択等）。一覧もスマホ幅を超える。
- `一覧 → 内容照会 → 確定系／辞退確認 → 完了` の経路。
- 当選未確定には処理期限があり、例示SSでは22日23:59などの表示。**具体的な期限は対象月・条件ごとに画面で確認する**。
- 取得SSは **辞退ルート中心**。当選確定ルートが概ね類似することは利用者一次情報であり、全分岐の実機SS確認済みとは区別する。

---

## 4. 現在のTo-Be設計（要点）

### 4.1 ログイン前トップ

- ファーストビュー近傍に `ログインする`／`空き状況を確認する`。
- 重要なお知らせは要約＋詳細、通常のお知らせは一覧へ。情報の削除ではなく**主要タスクの優先順位を変える**。
- 目標：ログイン到達0〜1スクロール、空き照会1タップ、横スクロール0。

### 4.2 通常予約

- **最初に1利用日を固定**、別日を選ぶと置き換え／不可を事前提示。
- 施設・コート・時間帯の横長表を**縦カード**へ。
- **同じ日の複数時間帯選択は維持**。
- 必要な面数／人数入力、最終内容確認を明確に分離。
- **抽選申込のような複数日一括予約へは拡張しない。** 通常予約の予約番号発行単位は未確認。

### 4.3 抽選申込（v0.2が最新正本）

- 既存の `お気に入り`（施設＋種目固定）を入口の主導線にする。新しいお気に入り機能をゼロから作る案ではない。
- スマホ向けの日付・時間帯縦カードで、**同一施設・同一種目・同一時間帯の複数日を一画面で候補選択**。
- 例：「毎週土曜11:00〜13:00」を4〜5週分選択。**最大5件は現段階の提案上の仮値で、既存の制度上限・実装可否は未確認**。
- **1申込1区分・1申込1抽選番号は維持**。利用者が複数の独立した申込をまとめて選択・確認・登録する、という考え方。
- 申込件数／上限は事前に分かるUI。`時間帯任意`を維持。完了後は同条件で次の申込へ。
- バックエンド案：必要件数の採番、全件業務チェック、整合性確認、単一トランザクション／all-or-nothing等を検討。ただし**採番の実装、ロック、同時実行、上限の算定、トランザクション境界は現行内部仕様未確認で断定不可**。

### 4.4 抽選結果照会・確定／辞退

- 未処理件数・確定期限を先に示す。
- **1結果1カード**。当選／落選、未確定／確定済／辞退済、施設・日時・抽選番号・期限を表示。
- **当選未確定の複数件を選択 → 一括確認 → 一括確定または辞退**する案。結果単位の状態管理を維持し、個別詳細・最終確認を残す。
- こちらも実装上の業務制約／部分成功／all-or-nothing等は検討事項。

### 4.5 簡易改善とP2

- **予約照会・取消**：1予約1カード、横スクロール削減。現行の利用・取消件数等の有用なサマリーは残す。
- **利用者設定変更**：機能をカテゴリでまとめる。住所などの長い登録値を折返し／全文表示。
- **P2（会員更新・資格・口座等）**：現行制度の実態調査とUI改善を切り離す。会員更新についてはオンライン窓口なしが確定。資格・口座等のオンライン化の可否は引き続き未確定。

---

## 5. 資料の所在・正本の優先順位

### 5.1 基本ルール

- **GitHub**：確定したテキスト仕様、設計、履歴の正本。公開リポジトリのため個人情報・生SSを入れない。
- **Google Sheets**：調査時に追記・更新する**生きた画面遷移／UI監査台帳**。随時更新される作業台帳として優先。
- **Google Drive**：実機SS・画像・参考資料・Google Docs／Slidesなどバイナリ／提案素材の保存先。
- **衝突時**：実機SSと明示的な利用者一次情報をAs-Isの根拠として確認。古い監査Markdownの「未確認」欄は後続調査で更新されている場合がある。To-Beは**最新バージョンのGit設計仕様**を優先。生成画像の描写を仕様として採用しない。

### 5.2 GitHub：リポジトリと重要ファイル

- リポジトリ：[`yukki0113/GPT`](https://github.com/yukki0113/GPT)
- OPASディレクトリ：[`opas/`](https://github.com/yukki0113/GPT/tree/main/opas)
- 原則 **`main` が正本**。仕様変更時はブランチ → PR → merge。画像・SSは基本Gitに入れない。

| 用途 | Git `main` のパス | 備考 |
|---|---|---|
| 入口 | [`opas/README.md`](https://github.com/yukki0113/GPT/blob/main/opas/README.md) | Project全体の目的・安全ルール。初期スコープが中心。 |
| 課題 | [`opas/docs/audit/issue-ledger.md`](https://github.com/yukki0113/GPT/blob/main/opas/docs/audit/issue-ledger.md) | 初期課題台帳。2026-10-09時点のものも含む。 |
| 現行確認 | [`opas/docs/audit/current-ui-facts.md`](https://github.com/yukki0113/GPT/blob/main/opas/docs/audit/current-ui-facts.md) | 10/09初期版。後続の抽選結果等は下記・Sheets参照。 |
| As-Is全体 | [`opas/docs/audit/as-is-screen-flow-v0.1.md`](https://github.com/yukki0113/GPT/blob/main/opas/docs/audit/as-is-screen-flow-v0.1.md) | 主要画面遷移と横断課題。 |
| 抽選As-Is詳細 | [`opas/docs/audit/lottery-as-is-visual-record-v0.2.md`](https://github.com/yukki0113/GPT/blob/main/opas/docs/audit/lottery-as-is-visual-record-v0.2.md) | 3つの照会方法と利用実態。 |
| 環境制約 | [`opas/docs/audit/work-environment-limitations.md`](https://github.com/yukki0113/GPT/blob/main/opas/docs/audit/work-environment-limitations.md) | WorkのTLS問題。 |
| 要件初期 | [`opas/docs/design/p0-requirements.md`](https://github.com/yukki0113/GPT/blob/main/opas/docs/design/p0-requirements.md) | 2026-10-09版。 |
| ログインTo-Be | [`opas/docs/design/login-top-to-be-v0.1.md`](https://github.com/yukki0113/GPT/blob/main/opas/docs/design/login-top-to-be-v0.1.md) | ワイヤーの仕様正本。 |
| ログイン画像解説 | [`opas/docs/design/login-top-wireframe-visual-record-v0.1.md`](https://github.com/yukki0113/GPT/blob/main/opas/docs/design/login-top-wireframe-visual-record-v0.1.md) | 画像を再解析せず意図を追える。 |
| 通常予約To-Be | [`opas/docs/design/reservation-to-be-v0.1.md`](https://github.com/yukki0113/GPT/blob/main/opas/docs/design/reservation-to-be-v0.1.md) | **同日複数時間帯可、複数日不可**。 |
| 通常予約画像解説 | [`opas/docs/design/reservation-wireframe-visual-record-v0.1.md`](https://github.com/yukki0113/GPT/blob/main/opas/docs/design/reservation-wireframe-visual-record-v0.1.md) | 画像が概念ラフである点を明記。 |
| **抽選申込To-Be最新** | **[`opas/docs/design/lottery-mobile-wireframe-v0.2.md`](https://github.com/yukki0113/GPT/blob/main/opas/docs/design/lottery-mobile-wireframe-v0.2.md)** | **v0.1はsuperseded**。複数日候補選択の最優先正本。 |
| 抽選申込画面解説 | [`opas/docs/design/lottery-to-be-visual-record-v0.2.md`](https://github.com/yukki0113/GPT/blob/main/opas/docs/design/lottery-to-be-visual-record-v0.2.md) | 概念画像のテキスト記録。 |
| 抽選結果To-Be | [`opas/docs/design/lottery-result-confirm-wireframe-v0.1.md`](https://github.com/yukki0113/GPT/blob/main/opas/docs/design/lottery-result-confirm-wireframe-v0.1.md) | カード一覧、一括確認／確定・辞退。 |
| 抽選全体To-Be | [`opas/docs/design/lottery-end-to-end-to-be-v0.1.md`](https://github.com/yukki0113/GPT/blob/main/opas/docs/design/lottery-end-to-end-to-be-v0.1.md) | 抽選申込→抽選→結果処理の統合仕様。 |
| **提案資料の正本** | **[`opas/docs/proposal/proposal-deck-outline-v0.1.md`](https://github.com/yukki0113/GPT/blob/main/opas/docs/proposal/proposal-deck-outline-v0.1.md)** | **15枚構成の本文と作業ルール**。 |

補足：`opas/docs/design/to-be-lottery-application-v0.1.md` は初期の抽選To-Be設計（v0.2方針の追記あり）だが、ワイヤー構造については `lottery-mobile-wireframe-v0.2.md` を優先する。

### 5.3 Google Drive：ルートと実機SS

- **Projectルート：** [OPAS Driveフォルダ](https://drive.google.com/drive/folders/1wf8m2lRqqoQMV0yjsU4jNIHW_0_dxrMY)
- **実機証拠ルート：** [01_実機調査SS](https://drive.google.com/drive/folders/1WlY9nDughvFq9CiSo-kn3wUcTUhHs21s)
- **参考資料：** [02_参考資料](https://drive.google.com/drive/folders/19ahcr6waWhiHbr2Sk9VUNC_2iNzJV4wG)
- **提案素材：** [03_提案素材](https://drive.google.com/drive/folders/1jJsmMAFtJwlwzmc1NqVwaTXLtOfXxJ7h)

実機SSは現行のスクリーンを再現する必要がないよう **そのまま証拠として使用する**。

| 実機SSフォルダ | リンク | 内容 |
|---|---|---|
| 01_ログイン前 | [開く](https://drive.google.com/drive/folders/1hRrdBo2Oc4b60BOgpwHQo-SOggv3NCHj) | お知らせからログインまでの約13スクロール問題。 |
| 02_ログイン後メニュー | [開く](https://drive.google.com/drive/folders/1PyvVT_3ZTWbwEfKBAo65LjjLX5eqPy0q) | 処理選択。フルページSSは1画面に収まる意味ではない。 |
| 03_空き照会・予約 | [開く](https://drive.google.com/drive/folders/1fdE-Js4PnqCePqrlMLv4OOS-5qvifSj0) | 施設選択、横長空きカレンダー、同日複数時間帯、複数日エラー、申込内容入力。 |
| 04_予約照会・取消 | [開く](https://drive.google.com/drive/folders/1PdwwU-ZJP3JPWPSHuE-xE8YQOTkpYWFT) | 予約一覧、詳細、左右の表の見切れ。 |
| 05_利用実績照会 | [開く](https://drive.google.com/drive/folders/1DMHTr41vdWknfcEzAVzlRJm7N5Xi0NCr) | 実績なし状態。 |
| 06_抽選申込 | [開く](https://drive.google.com/drive/folders/1L_pA-nQbbw1fo1mlrKscz5B89TpLqRvP) | 多段導線、申込対象の横長表、複数区分エラー、上限エラー、申込内容確認。 |
| 07_抽選結果照会 | [開く](https://drive.google.com/drive/folders/142TFlFi0eCZ3ugM29iSlbptdADOCgK2M) | 一覧、内容照会、辞退系の実機画面。 |
| 60_利用者設定変更 | [開く](https://drive.google.com/drive/folders/1CVIBobpg81DW_tgalBUhC4xIkoeBRLD-) | 設定機能一覧・登録情報確認。ほぼマスキング済み。 |
| 90_会員更新期限確認画面 | [開く](https://drive.google.com/drive/folders/1vkPBIBOWPdLQgRnfMKewbBUVPtC6Kc4A) | ログイン後更新期限のお知らせ。 |

### 5.4 Google Drive：作業台帳・Docs・提案スライド

| 資料 | 参照先 | 用途・状態 |
|---|---|---|
| **OPAS_画面遷移・UI監査台帳** | [Google Sheets](https://docs.google.com/spreadsheets/d/16fRDZsRcoRi4F0IR0AwfM83VD_3DNhSyxK3BTy82PmY/edit) | **5タブ**：画面一覧／遷移一覧／UI課題台帳／証拠索引／要件・改善案。追加調査を記録する動的台帳。 |
| OPAS_As-Is画面遷移設計書_v0.1 | [Google Docs](https://docs.google.com/document/d/1SXuL75kUAvSkGAg7tTD7H08WLHoQjqeX2aIhD_iyeAo/edit) | 現行主要導線の文書。 |
| OPAS_To-Be設計_抽選申込_v0.1 | [Google Docs](https://docs.google.com/document/d/1Xq8B3-qeaZp8qhBDJL21YkPNaQh8yWxmErygDsDvBRU/edit) | 初期抽選案。**最新の複数日候補選択はGit v0.2を正とする。** |
| OPAS_画面遷移設計書_雛形 | [Google Docs](https://docs.google.com/document/d/1C7yMF1kLTUwMi4zl1v5RmqPkw1Sagwr83hjCBRht4rs/edit) | 初期テンプレ。 |
| **OPAS_改善提案書_骨組み_v0.1** | **[Google Slides](https://docs.google.com/presentation/d/1VPAYconnbkJ8HdiiaLYXNnK3NqQmHY38T78c-oJHzcU/edit)** | **15枚のスライド骨組み（文字中心）。最終提案資料は未完成。** Gitの`proposal-deck-outline-v0.1.md`が構成正本。 |

### 5.5 Drive `03_提案素材`：生成済みワイヤー画像（すべてラフ／概念）

| 画像 | リンク | 注意 |
|---|---|---|
| OPAS_ログイン前トップ_As-Is_To-Be比較_v0.1.png | [開く](https://drive.google.com/file/d/1KGfjztac9VikewhR7BKKv7DhAiE_LOTY/view) | As-Isは生成UI。**最終版で実機SSへ差替え。** |
| OPAS_空き照会通常予約_As-Is_To-Be比較_v0.1.png | [開く](https://drive.google.com/file/d/1HJv9w26dHHin9MvQuzwkJJhPM3r53cEd/view) | As-Isは生成UI。通常予約の業務制約はGit正本優先。 |
| OPAS_抽選申込_As-Is_To-Be_ワイヤー比較_v0.1.png | [開く](https://drive.google.com/file/d/1EuTc4V9hNR_uyYmrzgetlrIJpznEq2jo/view) | 初期構想。**最新案ではない。** |
| OPAS_抽選申込_As-Is画面遷移_詳細版_v0.2.png | [開く](https://drive.google.com/file/d/18I17vSMrOLdNTSl_U3FtLBnkRyxAOldx/view) | 現行説明用の概念画像。実機SSそのものではない。 |
| **OPAS_抽選申込_To-Be画面遷移_提案版_v0.2.png** | [開く](https://drive.google.com/file/d/1doscOJS5PvfM9fvfzB8SCQM9pkrGZu5I/view) | **複数日候補選択**を含む最新概念版。 |
| OPAS_抽選結果照会確定_To-Beワイヤー_v0.1.png | [開く](https://drive.google.com/file/d/15si71rPkkMlJEbap8vX_UCoroFUv0mtU/view) | 結果カード・一括処理のTo-Be案。 |
| OPAS_抽選業務全体フロー_To-Be_v0.1.png | [開く](https://drive.google.com/file/d/1hcaOLKQ-kbHyBFZ2XhOMoxtgTpR4GNeP/view) | 抽選申込→結果処理の全体イメージ。 |

**重要：画像生成は表示文言、日付、番号、画面遷移、業務ルールを取り違えることがある。** 画像は構想の視覚資料であり、実機事実・仕様正本ではない。生成されたAs-Isの見た目の誤りは最終版で解消する。

---

## 6. 15枚構成の提案資料の骨組み

現在の主成果物：[**Google Slides：OPAS_改善提案書_骨組み_v0.1**](https://docs.google.com/presentation/d/1VPAYconnbkJ8HdiiaLYXNnK3NqQmHY38T78c-oJHzcU/edit)

1. 表紙：大阪市OPAS スマートフォンUX改善提案
2. 提案要旨：モバイルの共通課題と対象限定の改善
3. 調査方法とスコープ：iPhone 16実機・連続SS・事実と仮説の区別
4. 実機調査で見えた横断課題
5. ログイン前トップ：お知らせの前に主要タスク
6. 空き照会・通常予約：横長表→カード／1日固定
7. 抽選申込：お気に入り＋複数日の独立申込候補
8. 抽選結果照会・確定：結果カード＋一括確認
9. 抽選業務全体フロー
10. 予約照会・取消：簡易改善
11. 利用者設定変更：簡易改善
12. 想定改善効果と評価指標
13. 実装方針：段階導入
14. 未確認事項・設計上の注意
15. 次のステップ／提案範囲

**現時点は骨組み／ラフ。** 複数ページに渡る本物のAs-Isスクリーンショットを組み込み、具体的な比較と提案として見せるための体裁調整はこれから。

### 最終版の視覚表現ルール（ユーザーと合意済み）

- **As-Is：実機SSそのものを使う。画面の再描画・生成AIでの作り直しはしない。** 切り出し、注釈、矢印、強調枠の追加は可。
- **To-Be：モック／ワイヤー。** 実際の業務ルールを忠実に反映し、画面の内部構造を勝手に変えない。
- 原則、**現行（実物）を左、改善後（提案）を右**に配置。違いが即座に分かる構成。
- 完成前の画像は**「ラフ」**として扱い、提案先へ完成品として提示しない。
- 個人情報が残る実機SSはマスキングしてから対外使用する。

---

## 7. 未確認事項・注意すべき設計リスク

1. **現行バックエンド未確認**：DB、API、採番の元データ、申込上限算定、ロック／トランザクション方式等は見えていない。
2. **一括抽選申込はTo-Beの新機能案**：最大5件、同施設・同種目・同時間帯の複数日、all-or-nothing等は検討案。現行にある機能ではない。UIのみで済むと断定しない。
3. **抽選結果一括確定／辞退もTo-Be案**：状態更新や期限チェック、部分失敗の設計は要検証。
4. **通常予約の複数日同時申込は現行不可**。抽選の複数日候補選択案を通常予約へ横流ししない。
5. **通常予約側のお気に入り保持内容、最終確定・料金・予約番号単位は未確認**。
6. **抽選時間帯任意の適用条件、画面内数値の正確な意味は未確認**。
7. **会員更新**：オンライン申請窓口は存在せず、窓口での資料受取・捺印→郵送のみ。資格継続と暗証番号変更は別物。
8. **成果指標は目標と実測を区別**。約13スクロールは実測。To-Beの改善後タップ数・所要時間・問い合わせ減少等はまだ測定していない。
9. **提案の立場**：OPASシステムの改修権限も契約上の情報もない外部の自主提案。内部仕様を知っている前提で資料を作らない。

---

## 8. 実機・Workのアクセス制約／安全方針

Workのクラウドブラウザから

- `https://reserve.opas.jp/osakashi_ren/Welcome.cgi`
- `https://reserve.opas.jp/osakashi/Welcome.cgi`

を開いた際、ログイン前に `502 Bad Gateway` / `OpenSSL Error: unsafe legacy renegotiation disabled` が発生した。**OPASサイト自体の障害を示すものではない**。Workでは直接実画面を調査せず、ユーザーのiPhone 16実機SSを利用する。TLS回避・認証回避はしない。

- 実OPASへの大量アクセス、スクレイピング、非公開API探索、予約自動化をしない。
- ID／パスワード／暗証番号／個人情報をChat・Git・提案書に入れない。
- 実環境での予約確定、取消、登録変更、更新手続き、メール送信等は、明示的なユーザーの承認なく行わない。
- **将来の独立デモはダミーデータのみ**で動作させ、実OPASと接続しない。
- GitHubの`yukki0113/GPT`は公開リポジトリとして扱う。生SSや認証情報、未マスクの個人情報をコミットしない。

---

## 9. 次のスレッドで着手する順序（推奨）

### **最優先：提案資料のAs-Isを本物へ差し替える**

1. [Google Slidesの15枚骨組み](https://docs.google.com/presentation/d/1VPAYconnbkJ8HdiiaLYXNnK3NqQmHY38T78c-oJHzcU/edit)を起点に作業する。**新しい提案書をゼロから作り直さない**。
2. スライド **5:ログイン／6:通常予約／7:抽選申込／8:抽選結果** に対応する実機SSを上記Driveフォルダから選ぶ（必要なら5〜9で連続導線図）。
3. 現行SSをそのまま使用し、要所だけ赤枠・注釈・矢印で問題点を強調。実機フルページ画像の幅とスクロール量の意味を誤解させない。
4. 右側に既存To-Beモックを置く。**既存のTo-Beが仕様違反／不正確ならGit正本に沿って修正**する。
5. 同じデザインルールを全4導線に適用し、「現行＝実物／改善後＝提案」を瞬時に区別できるようにする。

### その後

6. As-Is→To-Beの画面遷移数、タップ数、横スクロール回数、同条件2件目以降の操作数を**モデルケースを固定して比較**する。計測していない効果は推定値として表示。
7. 改善案を **UIのみ／バックエンド改修あり／制度変更が必要** に分類。特に一括抽選申込・結果一括処理は実装リスクを別枠で明示。
8. スライドを提案先向けの構成・文言へブラッシュアップし、根拠のSS参照先を付ける。
9. 必要なら、スマホで実際に触れる**独立デモ（ダミーデータのみ）**を作成。提案先への接触や営業方針は別途検討。

現段階では**実機SSの追加収集を延々続ける必要はない**。不足が明確になった画面だけ補完する。

---

## 10. 新スレッド開始時に使える指示文

```text
この会話は「OPAS改修Project」の継続スレッドです。
添付の OPAS_Project_Handoff_20261207.md を引き継ぎ資料として読み、
GitHub main の opas/ 配下の最新仕様、Google Drive の実機SS、
Google Slides の「OPAS_改善提案書_骨組み_v0.1」を正本として作業を再開してください。

次に進めるのは、15枚構成の提案資料を実機SSで仕上げる工程です。
現行（As-Is）の画面内部を画像生成で描き直さず、実機SSをそのまま利用してください。
改善後（To-Be）は既存Git仕様に沿ったモックを用い、
通常予約と抽選申込の業務ルールを混同しないでください。
既に決まった内容は再確認なしで引き継ぎ、必要な未確認事項のみ明示してください。
```

---

## 11. 特に忘れてはいけない結論（短縮版）

- **本件は大阪市OPASの自主UX改善提案。** ユーザー自身が実利用者でSE。
- **主課題はスマホ表示と毎月の抽選業務の反復。** iPhone 16の実機SSで主要機能を監査済み。
- **4導線のTo-Be設計済み**：ログイン前／通常予約／抽選申込／抽選結果確定。
- **通常予約**：同日複数時間帯は可、**異なる日を同時申込不可**。
- **抽選**：現行のお気に入りは施設＋種目まで固定できる。1申込1区分・1番号。**複数日をまとめて候補選択・個別申込化するのはTo-Beの新提案**。
- **抽選結果**：一括確定／辞退はTo-Beの新提案。
- **比較用に生成したAs-Is画像はラフであり、最終版では実機SSを使う。** これはユーザーからの明確な修正要望。
- **15枚のGoogle Slides骨組みまで完成**、ただし最終的な比較ビジュアルはこれから。
- **Git＝確定テキスト仕様、Sheets＝ライブ監査台帳、Drive＝SS／画像／Slides**。

**この文書を読んだ次の一手：`OPAS_改善提案書_骨組み_v0.1` のスライド5〜8に、実機SSを使ったAs-Is／To-Be比較を組み込む。**
