# NAR地方競馬予想研究 — プロジェクト全体引き継ぎ書

> **作成日**: 2026-12-07（JST）  
> **引き継ぎ対象の研究状態**: CURRENT v1.5 / 2026-11-26確定  
> **ステータス**: `P95_RESEARCH_COMPLETE / READY_FOR_P10_DESIGN`  
> **正本リポジトリ**: [`yukki0113/GPT`](https://github.com/yukki0113/GPT) / `local-horse-racing/`  
> **このファイルの役割**: 新しいChatGPTスレッドへの入口・全体索引。Git保存予定パスは `local-horse-racing/docs/NAR_PROJECT_HANDOFF_20261207.md`。**本書そのものを仕様・データ・実行コードの正本に置き換えない**。差異があれば後述の優先順位で原資料を確認する。

---

## 0. 新スレッドで最初に知るべき結論

本プロジェクトは、NAR（地方競馬全国協会）の公式データを使い、**地方競馬ダート平地の予想を、未来情報リークを防ぎながら再現可能に研究し、最終的には実際の馬券選択の有効性まで段階的に確かめる**取り組みである。現在は予想順位の研究段階を終え、**P10「WIN/PLACE統合・馬券戦略・回収率の評価」の設計開始直前**にいる。

**確定した研究候補は二系統**。混同しないこと。

| 役割 | 固定モデル | 状態 | 意味 |
|---|---|---|---|
| **WIN / 本命・基礎能力** | `P8-Astar-r1` | P8Aで採用、以後変更なし | 1位馬・勝馬選択の基準スコア |
| **PLACE / 相手候補** | `P95-PLACE-JB-r1` | P9.5で別建て研究候補に昇格 | 上位3頭に実3着内馬を多く拾うための補正スコア |

**まだ決まっていないこと**: 本命WINと相手PLACEをどのように組み合わせて買うか、馬券種・点数・費用・回収率、勝率確率への校正、独立した2026年検証、予想の本番採用・自動運用。どれも未承認・未実施である。**P95のPLACE改善を、WIN+PLACE混合馬券の成績だと読み替えてはならない。**

### 新スレッド冒頭でそのまま使える指示

```text
添付の「NAR_PROJECT_HANDOFF_20261207.md」をこの地方競馬予想研究の引き継ぎとして読んでください。
GitHub yukki0113/GPT の local-horse-racing/docs/NAR_PREDICTION_RESEARCH_CURRENT.md（現行v1.5）、
research/p8/experiment_registry.json、docs/NAR_P10_HANDOFF_20261126.md、
上位入力契約 docs/CANONICAL_DATA_SPEC.md、各モデルのcandidate_config.jsonを実際に読み戻してください。
P8/P9/P9.5の過去の採否とFreezeを変更せず、P10の設計から進めてください。
WINはP8-Astar-r1、PLACEはP95-PLACE-JB-r1を別系統として扱い、
2026年データ・本番採用・買い目・ROIについては既存の承認境界を守ってください。
Git/Drive/Libraryの正本、SHA-256、未採用理由、再現性監査を引き継いでください。
```

---

## 1. プロジェクトの概要と目的

### 1.1 何を目指すか

- NAR公式月次レース情報を、取得時の原本から追跡できる**正規化Canonicalデータ**へ変換する。
- レース前に入手できたはずの情報と、レース後に初めて分かる情報を厳密に分離する。
- **馬そのものの能力**、**会場・距離・馬場条件との相性**、**騎手・厩舎・ライン・血統等の補助寄与**を分けて検証する。
- 的中数・順位精度・カバー率・年度別再現性を、同じ母集団で比較する。結果を見てから恣意的に係数を変えない。
- 最後に、予想能力と市場上の収益性を**別工程**として検証する。収益性が確認されるまでは「勝てる予想」と称さない。

### 1.2 対象と非対象

- **予想研究の本線**: 地方競馬の**ダート平地**、対象段階は`ENTRY`（出馬表段階）。ばんえい・芝は別体系。JRA中央競馬、競艇、競輪は共通ツールを共有することはあっても、この研究の評価母集団ではない。地方競馬研究は中央競馬側の作業を圧迫しない範囲で再開可能な基盤として維持する。
- **既存研究で使用したデータ期間**: 2016～2025年。2016年は主に履歴準備。
- **2026年**: Canonical拡張・独立評価手順の**別途明示承認まで使用しない**。現行の`2026_used=false`を維持。
- **禁止／別工程**: 市場Edge、オッズ・人気の直接的な予想特徴量利用、映像、払戻を用いた特徴量学習、未検証snapshot、結果を見た後の係数最適化、未承認の本番自動予想・購入・販売。
- 将来`RACE_DAY`（当日の馬場・天候）や`WEIGH_IN`（馬体重）を扱う場合も、**ENTRYとは別の時点契約・実験**が必要。

### 1.3 初期の経緯／古い版番号について

本プロジェクトは2026年9月からNARデータ基盤を整備し、2026年11月24日に予想研究の引き継ぎを再構成した。以前のスレッドで言及された旧`v0.1.0`・`v0.1.1`の原仕様書・係数・P0～P7研究の一部は一次資料が発見できず、完全復元できていない。**内容を推測して正式な過去の結論として扱わない。**

その後、ユーザー承認により**復旧後の新しいP8→P9→P10ルート**を正式研究経路とし、`RECOVERY-PILOT-r0.1-tie12`から再現可能な研究を積み上げた。旧版番号を新研究に再使用しない。旧P0～P7の未取得情報を今から無理に掘り直すことは次工程の前提ではない。

---

## 2. 正本と優先順位 — 最重要

**GitHub `main`にある以下の現物を毎回開き、内容・blob SHAを照合する。** ファイル名だけ・以前のチャット説明だけでは正本確認にならない。

1. **上位のデータ入力契約・訂正**  
   [`docs/CANONICAL_DATA_SPEC.md`](https://github.com/yukki0113/GPT/blob/main/local-horse-racing/docs/CANONICAL_DATA_SPEC.md) / [`docs/P0_1_CORRECTION_20261124.md`](https://github.com/yukki0113/GPT/blob/main/local-horse-racing/docs/P0_1_CORRECTION_20261124.md) / [`config/canonical_integrity_corrections.json`](https://github.com/yukki0113/GPT/blob/main/local-horse-racing/config/canonical_integrity_corrections.json)。公開済みCanonicalのオリジナルバイトはDriveが正本。
2. **現在の研究状態**  
   [`docs/NAR_PREDICTION_RESEARCH_CURRENT.md`](https://github.com/yukki0113/GPT/blob/main/local-horse-racing/docs/NAR_PREDICTION_RESEARCH_CURRENT.md) **v1.5**。2026-12-07照合時のGit blob: `ae81c8da442ba09148befa0b6df764d79ddd26fc`、ファイルSHA-256: `e1ba312a669e68951ecaedc3536e32bff1edaaa09494b82bbd1a3a05b10a36b1`。
3. **機械可読の実験契約**  
   [`research/p8/experiment_registry.json`](https://github.com/yukki0113/GPT/blob/main/local-horse-racing/research/p8/experiment_registry.json)（現行schema_version `6`）。2026-12-07照合時のGit blob: `39326a88d41172513976a43aa0dcc5bd119636c9`、SHA-256: `9fe299befbd9f8bf790454a45ae1d603214623c2ee058eddc9575bcacb258a3d`。
4. **P10への最新の引き継ぎ**  
   [`docs/NAR_P10_HANDOFF_20261126.md`](https://github.com/yukki0113/GPT/blob/main/local-horse-racing/docs/NAR_P10_HANDOFF_20261126.md)。旧`...20261125.md`ではなく**11/26版を優先**。
5. **実行するモデルの正確な定義**  
   WIN [`research/p8/a/candidate_config.json`](https://github.com/yukki0113/GPT/blob/main/local-horse-racing/research/p8/a/candidate_config.json) / PLACE [`research/p95/candidate_config.json`](https://github.com/yukki0113/GPT/blob/main/local-horse-racing/research/p95/candidate_config.json)。計算式はこれらと実際に実行したソースを最優先する。
6. **研究の歴史的設計・成績と不採用理由**  
   P8原設計、P8A/P8B/P9/P9.5各報告、shortlist、decision ledger、Freeze、証跡ZIP。これらは**過去のrunの不変記録**であり、現行状態を古いHOLD表示で上書きしない。
7. **共通運用方針**  
   [`.gpt/GITHUB_OPERATION_POLICY.md`](https://github.com/yukki0113/GPT/blob/main/.gpt/GITHUB_OPERATION_POLICY.md)、[`tools/data-storage/README.md`](https://github.com/yukki0113/GPT/blob/main/tools/data-storage/README.md)、[`tools/data-storage/config/chatgpt_offline_runtime_v1.json`](https://github.com/yukki0113/GPT/blob/main/tools/data-storage/config/chatgpt_offline_runtime_v1.json)。

**原則**: Git=ソース・仕様・構成・監査・要約、Drive=非公開の原本データと詳細研究成果、Library=携帯可能な証跡ZIP／引き継ぎ。既存runは上書きせず、実行・保存後にSHA-256と読み戻し一致を確認する。Gitの`README.md`には作成当時の古い進捗（例「次はP8A」）が残る場合がある。**現行のPhaseはCURRENT v1.5で判断する。**

---

## 3. データ基盤（NARDB Canonical）

### 3.1 出所と世代

- 一次ソースは**NAR公式月次CSV／ZIP**。Webスクレイピングは欠落項目の必要性が確定したときだけ検討。
- **公開済み・採用済み世代**: `nar_canonical_v1_201601_202512_g20260917`。
- Drive `10_canonical/CURRENT.json`が指す世代のみを基準とし、`manifest.json`／`ACCEPTED.json`／監査・台帳で整合性確認する。
- `manifest.json` SHA-256: `bdc6cc603f5a199fa513bffea3b0450588df828c0bdbac5c52e980f4ab6f926a`。
- `CURRENT.json` SHA-256（当時の採用済み版）: `611f16db902c1f619141bee6d0b71c83a5ad324e8a2616ade650677e55aef13a`。
- 2016-01～2025-12の120か月、7テーブル×10年=**70年別Parquet資産**。分析で実際に読み込んだ部分集合と、全世代の70資産は区別する。

### 3.2 テーブルと物理分離

```text
10_canonical/
├── CURRENT.json
└── generations/nar_canonical_v1_201601_202512_g20260917/
    ├── manifest.json               # 世代索引・SHA・件数
    ├── ACCEPTED.json               # 公開・採用記録（既知の台帳訂正あり）
    ├── pre/
    │   ├── race/race_year=YYYY/data.parquet
    │   ├── runner/race_year=YYYY/data.parquet
    │   └── runner_history_snapshot/race_year=YYYY/data.parquet
    ├── post/
    │   ├── race_result/race_year=YYYY/data.parquet
    │   ├── runner_result/race_year=YYYY/data.parquet
    │   └── payout/race_year=YYYY/data.parquet
    └── control/
        ├── race_status/race_year=YYYY/data.parquet
        ├── field_catalog.json
        ├── schema_registry.json
        └── CHECKSUMS.sha256
```

| 代表的な件数（全世代） | 件数 |
|---|---:|
| レース `pre_race` / `post_race_result` | 150,529 |
| 出走行 `pre_runner` / `post_runner_result` | 1,512,073 |
| 履歴snapshot行 | 1,512,073 |
| 払戻long行 | 1,794,828 |
| 状態内訳 `NORMAL` | 149,279R |
| `REFUNDED` | 1,051R |
| `CANCELLED` | 199R |

2018年22件＋2019年31件の計53件については、racelistの照合差分が監査記録にある。完全に消失した事実と決めつけず、出典監査の既知注意点として残す。

### 3.3 入力時点・特徴量の厳密な境界

- **対象レースDの`ENTRY`予想**では、D日の**00:00 JSTより前**の出馬表・許可済み項目だけを入力。履歴は`history_date < target_date`。同日別レース結果も不可。
- 対象の`post`結果・`control`結果・着順・走破タイム・上がり・通過順・払戻は**予想工程へ渡さない**。結果評価工程でのみ対象レースの結果を参照。
- **過去レースの結果**は、P0.1で許可された列（着順、時計、着差、上がり、コーナー／ラップ等）に限り、**過去のその時点までの情報から独立生成した履歴特徴量**として利用できる。歴史的基準タイム・平均・集計も各時点より前だけで作る。
- 人気・オッズ・過去払戻・8種類の`PENDING_VALIDATION`履歴snapshotは、現行の予想モデル入力から除外。**払戻は後段のP10評価専用**。
- 天候・馬場状態は`PRE_SAFE / RACE_DAY / ALLOW`だが**ENTRYでは使えない**。馬体重は`WEIGH_IN`段階。月次CSVから当日の正確な公開時刻までは保証できない。
- 0走／曖昧な馬を`score=0`にしない。**`UNKNOWN` / `NULL`を保持**。目標の出走全行をFreezeし、評価から都合の悪い行を黙って除外しない。
- `race_id = YYYYMMDD:競馬場:RR`、`runner_id = race_id:馬番`。`horse_key`は名前・生年月日・父名から生成したsurrogateであり公式恒久IDではない。異表記・所属変更・同姓同名の推測統合は禁止。騎手・調教師はname+affiliationの暫定キー。
- `NORMAL`等のレース状態や結果による対象抽出は**評価時のみ**。結果欠損・返還・中止と出走時点の予測不能は混同しない。同着勝馬はany winner、1レース最大1ヒット。

### 3.4 既知訂正P0-01と保留項目

`P0-01-20261124`は`control/CHECKSUMS.sha256`内の`ACCEPTED.json`の期待SHAが1件だけ異なる問題について、**世代・manifest・原台帳・publication audit・実バイトがすべて一致した場合に限るmetadata訂正**。原本／他Parquet／世代全体を再生成したわけではない。

- 原台帳 SHA: `40bc2c2c6e8b8a6a396411e7cb408ba997e28ed7f4d462ddbd4ca9f2f5ba8de1`。
- 原台帳の該当記録: `cb499f51cfcfdcd5ee116ef05c656f74f31051b9bfb2b9cce61f524ff45948ec`。
- 採用された該当実バイトSHA: `f1f946764a73b7a0c056eb4a33b43e763275fe52131e689fb6282075bfa400dd`。
- **P0-03**馬の同一性の完全解決／**P0-05**2026年カバレッジ拡張は別件の保留事項。snapshot累積成績の長期as-of保証も未完了。

---

## 4. 研究の方法・評価の共通契約

### 4.1 年度の役割

| 期間 | 役割 | 注意 |
|---|---|---|
| **2016** | ウォームアップ（過去履歴） | headline性能評価なし |
| **2017～2021** | 開発・時系列walk-forward | 日付ごとにそれ以前だけから特徴量作成 |
| **2022～2023** | 候補比較・validation | 必要なshortlistを開封前にfreeze |
| **2024～2025** | 固定後の回顧確認 | **P8ですでに開示済み**。独立ブラインド試験ではない |
| **2026** | 除外 | 別承認のCanonical拡張・予測freeze手順まで使用禁止 |

### 4.2 順位・再現性

```sql
ORDER BY round(score, 12) DESC, horse_no ASC
```

- **計算済みscoreは丸めず保存**、順位比較のキーのみ小数12位丸め（`tie12`）。非有限値はfail closed、UNKNOWNはNULL。
- 予想全出走行のキー／順位／NULL／適用数／評価件数は厳密照合。数値特徴量・scoreの許容差は絶対`1e-12`。1スレッド／4スレッド、年度境界prefix/full、同日・未来結果の極端値注入、禁止列注入、scoreとlabelの分離を各familyで監査。
- **旧pilotの順位は8行再現不一致**。それを黙ってPASSにせず、新版`RECOVERY-PILOT-r0.1-tie12`を別基準として採用した。旧Freezeとは30行順位差あり。旧版を上書きしない。
- 履歴生成→特徴量Freeze→予想score Freeze→**Freeze検証後にのみ**評価ラベルを結合するevaluator。labelを壊してもscore結果が変わらない監査を行う。
- 完了条件はコード・入力・出力のハッシュ、各種データ辞書／decision ledger／否定結果、Gitコミット、Drive/Library読み戻し一致。全資産監査を別研究に無条件に拡張したと主張しない。

### 4.3 評価指標の用語の違い

| 指標 | 定義・読み違い防止 |
|---|---|
| top1 wins / 勝馬選択数 | 順位1位にした馬が実際に勝ったレース数 |
| top1 top3 | 順位1位馬が実際に3着以内だったレース数 |
| winner-in-top3 | 実際の勝馬が予想上位3頭に含まれたレース数 |
| top3 hits / `hits` | **予想上位3頭に入れた各馬のうち、実着順3着以内だった延べ頭数**。1レース最大3件（通常） |
| P9.5 `place` / gross拾い上げ | Astar順位4位以下で実3着以内だった馬を、補正によって新たに予想上位3頭へ入れた件数。**純増ではない** |
| net hits | Astarの`hits`との差。拾い上げと入れ替わりで失ったヒットを相殺した純増 |
| `eligible`と`scored` | 対象レース全体と、モデルが順位を付けられたレース。比較時は**分母／共通support／全対象**を併記 |
| 収益率／ROI | **未計算**。上記の「3着以内」は**複勝の払戻的中・利益を意味しない** |

統計区間は主に対応のある日単位ブロックbootstrap、**2,000反復・seed `20261124`・年度層別**。会場×日単位の感度分析を併記。区間が正でも、事前登録した改善閾値を満たさなければ昇格させない。

---

## 5. 作業履歴と採否の年表

| Phase / 時期 | 行ったこと | 最終状態 |
|---|---|---|
| 2026-09～ | NAR公式月次データ取得、raw/Canonical/監査パイプライン整備。2016～2025年を公開済み世代へ | Canonical世代採用・公開済み |
| 2026-11-24 R1～R6 | 旧v0.1.x引き継ぎ探索、未取得事項を明示、2025 H2パイロットを新規再構成 | 旧版の完全復旧は不可。新P8以降を正式路線へ |
| P8.0 | 40資産監査、馬のsurrogate key監査、旧pilotの順位差を発見、tie12固定・再現 | **完了** |
| **P8A** | 近走時間重み、相手強度、時計基準、1走馬の縮約を段階的アブレーション | **WIN `P8-Astar-r1`採用** |
| P8B | 会場・距離・回り・条件・枠順・脚質・展開の46候補。10年のレース結果資産追加検証 | 会場適性Bstarは有効性確認も昇格閾値未達。**Astar維持** |
| P8.close | 2024～2025年を事前freeze後に一度回顧確認、採否を保存 | **完了** |
| P9.1～P9.4 | 騎手・調教師・ライン・父・母父のAstar期待順位からの残差、32候補と統合 | 独立した改善を確認できず**補正は全不採用** |
| **P9.5** | 騎手×会場/距離/脚質/能力帯、厩舎×能力帯、ライン固有効果、厩舎内騎手差、乗り替わり等9family・18候補。WIN/PLACE別指標で検証 | **WIN Astar維持、PLACE `P95-PLACE-JB-r1`を別建て研究候補に昇格** |
| **P10** | WIN/PLACEをどう使うか、買い目・払戻・回収率・独立確認 | **設計未着手（次工程）** |

### 5.1 復旧pilot（現在のWINではない）

2025年後半7,009 eligible / 6,810 scored。新しいtie12固定後のA/AC/ACJ勝馬選択数はそれぞれ**1,783 / 1,791 / 1,830**。正規化着順`p=1-(着順-1)/(完走頭数-1)`、過去180日・2走以上、会場適性／騎手×厩舎を試した。**2025年のみの復旧比較基準**でありP8Aの多年度A0や現行Astarとは別物。旧pilotのtop1 top3の丸め差（3892→3893等）はtie12へ別版切替した記録。

### 5.2 P8A: WIN `P8-Astar-r1`

過去365日の走歴から、**半減期60日で加重した正規化着順F**を作成し、相手強度O（有効2走以上なら係数0.20）と、過去時点の会場・距離・馬場別基準タイムから作る標準化スコアS（有効2走以上ならFとのブレンド0.30）を加える。厳密式はcandidate config参照。

```text
履歴2走以上: Astar = F + 0.20 * O (支持条件あり) + 0.30 * (S-F) (支持条件あり)
履歴1走だけ: Astar = (p + 1.5) / 4
履歴0走・同一性曖昧: NULL / UNKNOWN
```

- 2022～2023年: Astar **8,329勝 / 26,391 scored R = 31.56%**。A0は6,776勝 / 26,314 scored R。共通26,314R比較ではAstar **7,669勝** 対 A0 **6,776勝**、**+3.3936ポイント**、95%CI `[+3.0093,+3.7691]`。
- 2024～2025年: Astar **8,390勝 / 26,524 scored R = 31.63%**。A0は6,893勝 / 26,432 scored R。共通母集団では**+3.1326ポイント**、95%CI `[+2.7233,+3.5073]`。
- P8Aでは中央値、最良2走、賞金proxy、着差のみの案等は不採用。全国横断クラスコード対応はHOLD。

### 5.3 P8B: 適性Bstarは昇格せず

会場単位の前180日適性（`venue180/k3/w.25`）が最良補正。2022～2023年、Astar 8,329勝に対し会場補正は8,388勝。2024～2025年はAstar 8,390勝に対しBstar 8,449勝（**+0.2224ポイント**、95%CI `[+0.0766,+0.3628]`）。改善は正でも、あらかじめ定めた**+0.3ポイント以上**に届かず**不昇格**。枠順単体は2022年に悪化、クラス直接比較は未解決、脚質／展開も増分が不十分。Bstarを黙ってAstarへ足さない。

補助データとして`post/race_result`の10年**150,529件**を検証。2016～2023年の有効104,616Rでコーナー通過順の解釈・出走行照合は通過したが、ラップ記録ありは**25,838R（約24.7%）**。地点差・馬群表記などのパース制約に注意。

### 5.4 P9: 全体平均残差による騎手・厩舎・ライン・血統

`p=実際の正規化着順`、`q=固定Astarの同レース内正規化予想順位`、過去の残差`e=p-q`を同馬の過去走を除いて集計。少数件の平均は`w*sum(e)/(n+k)`で0方向に縮約。騎手・調教師はname+affiliation、ラインは両者組、父・母父はそれぞれ別キー。180/365日、騎手/厩舎min20、pair min10、父/母父min30などで32候補。

- 2017～2021年の騎手・調教師の補正は開発時点で不採用。
- 2022～2023年 Astar **8,329勝**に対して、父+母父の最良統合**8,346勝（+17）**も95%CI `[-0.0724,+0.2010]ポイント`で0を跨ぎ、構成する個別familyの年度別gateもFAIL。騎手×厩舎ラインは8,329勝（2022年−4／2023年＋4）で安定せず。
- **結論**: この全体残差方式では追加候補を昇格させない。騎手等に本質的な寄与がゼロという意味ではない。P9単独では2024～2025年の新たな候補確認を行っていない。

### 5.5 P9.5: 条件別相互作用とPLACE研究候補

P9で採らなかった「特定条件でのみ平均を上回る」という仮説を、4セルの差で切り分けた（騎手×会場、距離、脚質、能力帯、厩舎×能力帯、騎手×厩舎の固有組合せ、厩舎内の騎手差、ライン×能力帯、乗り替わり）。**選出のWINと相手のPLACEを別トラック**にした。

- WIN開発候補`tb_w10`（厩舎×能力帯）は2022年の増分0、2023年+11で両年改善gateを満たさず**不採用**。
- PLACE候補`jb_w20`（騎手×Astar相対順位能力帯）は、2022～2023年、Astar上位3頭の実3着内延べ数**41,539→41,653（+114純増）**、基礎順位4位以下からの新規拾上げ**850頭**。WIN勝馬選択数は8,329→8,309で下がるが、事前定義の許容範囲内。
- 2024～2025年の固定後回顧確認（26,524 scored R）では、`hits`: **41,602→41,700（+98純増）**、`winner-in-top3`: **16,477→16,541（+64）**、基礎4位以下からの新規拾上げ**856頭**、WIN: **8,390→8,378（−12）**、top1 top3は17,013→17,013で同数。
- `hits`純増は**100Rあたり+0.36948**、日単位paired bootstrap 95%CI `[+0.13873,+0.61581]`。grossの856頭は**100Rあたり+3.2273**であり、純増と区別する。
- 年度別`hits`純増: 2022 +56、2023 +58、2024 +60、2025 +38。四年連続で正（ただし独立未見とはいわない）。
- **PLACE研究候補だけ昇格**、WIN基準はAstarのまま。**実馬券の三連複・ワイド・複勝的中／ROIを評価した結果ではない**。

**PLACEの固定式の要点**:

```text
P95-PLACE-JB-r1 = Astar + 0.20 * clip(
    jockey × Astar相対順位の3分割能力帯についての4セル残差交互作用, -1, 1
) * n/(n+100)
```

過去365日・同馬除外、joint最小20件、他セル30/30/100件、欠損・支持不足なら補正0、Astar UNKNOWNならUNKNOWN、tie12順序。4セルとは`(騎手J∩能力帯B) − (J∩非B) − (非J∩B) + (非J∩非B)`それぞれの平均残差。**統計的交互作用であって騎手の因果効果ではない**。P95 PLACE scoreも勝率／3着内確率そのものではない。

---

## 6. 監査・再現性について確実に引き継ぐこと

- すべてのP8/P9/P9.5は**`ENTRY`の発走前予想情報と`POST`結果・評価を分離**し、score実行時に生結果列を読まない設計。**厳密なリアルタイム公開版出馬表の再現ではなく、月次確定版からの日付単位の保守的な回顧試験**。
- P8A: 2017～2023年939,724 ENTRY行に対応、1/4-thread feature／prediction Freezeはbyte parity。相手基準/時計基準も時点別に履歴参照。
- P8B: 46候補、追加レース結果資産・通過順parser、feature／prediction再現、2024～2025年の最終確認後も過去prefix不変。
- P9: 880,805件の過去残差、同一レース騎手キー重複46行は騎手・ラインを無効。**1-thread一括処理はtimeout**したためfamily別で全行整数／順位の論理一致を確認した。**P9全featureファイルのbyte一致を保証したとは書かない**。
- P9.5: 9family×7年度境界=63件の境界検査、同日／未来注入・同馬除外／直接集計照合、939,724 ENTRY行のfamily別feature **t1/t4 byte parity**、全候補予想順位一致。初回の一括timeout／並列メモリkill後、family別checkpointに切替（数式不変）。これはNumPyの逐次整数prefixとDuckDB読取threads 1/4の一致を意味し、任意のマルチスレッド演算まで保証しない。
- P9.5固定確認は2024～2025年のデータを追加しても2017～2023年のP9 target/historyとJB特徴量が不変であることを確認している。
- 禁止列のスキーマ注入や、labelなし／破損labelありでの予想hash同一を確認。**OSレベルのサンドボックスによる絶対的隔離ではない**。
- 補正係数や候補選択基準は開発／比較期間の後で勝手に書き換えない。都合のよいコホートだけを抽出しない。負例・HOLD・不採用理由は実験台帳に残す。
- **2024～2025年の回顧「確認」は独立ブラインド検証ではない**。2016～2025年で独立未見の最終区間を新たに作ったと主張しない。

---

## 7. どこに何があるか — 保存先一覧

### 7.1 GitHub（ソース・仕様・監査要約の正本）

**Repository**: https://github.com/yukki0113/GPT  
**プロジェクトディレクトリ**: https://github.com/yukki0113/GPT/tree/main/local-horse-racing

| パス（リポジトリルート起点） | 内容 |
|---|---|
| `local-horse-racing/README.md` | データ基盤・目的・利用コマンド。進捗欄の古さに注意 |
| `local-horse-racing/docs/CANONICAL_DATA_SPEC.md` | **最上位のデータ／時点入力契約** |
| `local-horse-racing/docs/P0_1_CORRECTION_20261124.md` | 採用済み世代の限定訂正 |
| `local-horse-racing/config/canonical_integrity_corrections.json` | 訂正の機械可読条件 |
| `local-horse-racing/docs/NAR_PREDICTION_RESEARCH_CURRENT.md` | **現行研究状態 v1.5** |
| `local-horse-racing/research/p8/experiment_registry.json` | **実験グリッド・ゲート・現行各Phaseのmachine-readable台帳** |
| `local-horse-racing/docs/NAR_P8_RESEARCH_DESIGN_20261124.md` | P8原設計・データリーク規約・採否ゲート |
| `local-horse-racing/docs/NAR_P8_0_REPORT_20261124.md` | 復旧基準とtie12修正の監査 |
| `local-horse-racing/docs/NAR_P8A_REPORT_20261124.md` | Astar採用までの検証 |
| `local-horse-racing/docs/NAR_P8B_REPORT_20261124.md` | Bstarを不昇格にした根拠 |
| `local-horse-racing/docs/NAR_P9_RESEARCH_DESIGN_20261125.md` | P9の事前登録 |
| `local-horse-racing/docs/NAR_P9_REPORT_20261125.md` | 補助平均残差モデルの不採用 |
| `local-horse-racing/docs/NAR_P95_RESEARCH_DESIGN_20261126.md` | P9.5の事前登録・WIN/PLACE別ゲート |
| `local-horse-racing/docs/NAR_P95_REPORT_20261126.md` | PLACE `JB`研究昇格の根拠 |
| `local-horse-racing/docs/NAR_P10_HANDOFF_20261126.md` | **P10の最新着手契約** |
| `local-horse-racing/research/p8/a/` | Astarの実行コード、設定、監査・Freeze関連 |
| `local-horse-racing/research/p8/b/` | B適性研究の設定、実行source bundle、判定 |
| `local-horse-racing/research/p9/` | P9実行コード、shortlist、decision、closure |
| `local-horse-racing/research/p95/` | P9.5実行source bundle、shortlist、PLACE config、decision、closure |
| `local-horse-racing/nar/canonical/` | NAR Canonical parser/build等 |
| `tools/data-storage/` | 他競技と共有のParquet/DuckDB CLI・validation・依存管理 |
| `.gpt/GITHUB_OPERATION_POLICY.md` | GPT↔GitHub操作・ローカル実行／Actions切替の上位方針 |

**実行source bundleの注意**: P8B/P9.5では`executed_sources.json`に実際の各スクリプト文字列を含め、必要時に検証して再配置する。Gitに原データParquetやPOSTラベルを持ち込まない。過去実験のコードが環境依存絶対パスを含む場合、新スレッドでは保存済みsourceとmanifestから作業ディレクトリを再構築し、原版を黙って変更しない。

### 7.2 Google Drive（非公開・データ正本と詳細証跡）

**論理ルート**: `/GPT/local-horse-racing/`  
**実ルート**: https://drive.google.com/drive/folders/1FPxtdPfLNy1EW_WoGtk9C867b7CfAmfI

| 保存領域 | Driveへのリンク | 内容 |
|---|---|---|
| `00_raw` | [raw](https://drive.google.com/drive/folders/1zp-fCA-vYsBiaaiismMJGQsUzOBXsauA) | 公式月次ZIP原本。再配布・公開しない |
| `10_canonical` | [Canonical](https://drive.google.com/drive/folders/12VaH2CzWtQY1ZipV3OzPGEXnmVB540il) | CURRENT.json、世代別Parquet正本 |
| `generations/<現行世代>` | [採用済み世代](https://drive.google.com/drive/folders/1xteMpcJpvIzCn5Azm_EHkT-bHN92usdw) | pre/post/controlの各年度Parquet、manifest等 |
| `20_audit` | [監査](https://drive.google.com/drive/folders/1C1xRCw8m9pTpwIjH7z4g6MHKYYUwbJco) | 出所、公開監査、世代の品質・SHA |
| `30_analysis` | [研究成果親フォルダ](https://drive.google.com/drive/folders/1m5dUqJFM8oHc0dL6Qv7AuhG4_pzw1Dme) | Phase別データ・Freeze・証跡 |
| `30_analysis/P8/P8.0_20261124` | [P8.0](https://drive.google.com/drive/folders/1T2B30iKJUNARvtISKnFHLsHuR2_g0ni2) | tie12・identity・ベースライン監査 |
| `30_analysis/P8/P8A_20261124` | [P8A](https://drive.google.com/drive/folders/1SNAOchX5htZrARZwgM-sBjwkq3J9mzEU) | 年度別Freeze、相手／時計参照、評価証跡 |
| `30_analysis/P8/P8B_20261124` | [P8B](https://drive.google.com/drive/folders/1H2-0ly-ly_6QLlr7NEdKu7xdETu2h5pE) | 46候補、2024–25一回限りの確認、保存監査 |
| `30_analysis/P9/P9_20261125` | [P9](https://drive.google.com/drive/folders/1MrH3jSAqKfGy7alio70sy9qmKwZcesum) | 補助32候補、予想Freeze、残差lineage |
| `30_analysis/P9/P95_20261126` | [P9.5](https://drive.google.com/drive/folders/1F0KwiqbZj2aCaoZXgVzKkln6gWxSTWDX) | 9family・18候補、PLACE研究候補、確認証跡（22ファイル約665MB） |

**重要なDrive内部ID（必要時のファイル探索用）**:

- `10_canonical/CURRENT.json`: `1pqjQtjO_7naVjRtRUZs2aUlmer1WXaV8`。
- 世代 `manifest.json`: `1ClW9516A0IDTG2Uv7o2erM_8hvCn_Xy2`（このIDの配置は現行世代に属するcontrol/manifestを実物で再確認すること）。
- 元世代`ACCEPTED.json`: `1mC1gBcwZ4CvATT3BbXp5n-IftNZ6C1zs`。
- `pre/runner`年度資産親: `1zGu1oV160Uy17lD1-1NbdJlcWJMpX3QZ`、`pre/race`: `1KkVAxu9nSgZtNbnlPNLLyVJqSkJx4rou`。
- `post/runner_result`: `1zoGWUyoxKk3EFBXcOmHOecyXJ8RRD_pU`、`post/race_result`: `1EXExdXLQ-Dp12aV0vxDA2fW0EbF8I1xU`、`post/payout`: `19s0vPeD15yBIOClzaA9XHLJsEh-5TM4h`。
- `control/race_status`: `1TELDIQ9XrXn-jvLUqXRtesPBjwc4oyeg`。

上記IDは接続済みDriveの検索・読み戻し用。親／対象が実際に一致するか、`CURRENT`指す現物か、各runのmanifestとchecksumを**実取得時に検証すること**。古い作業ディレクトリのキャッシュを正本とみなさない。

### 7.3 ChatGPT Library（携帯版の保存先）

Libraryの論理フォルダ:

```text
/地方競馬予想/
├── Recovery_20261124/
│   ├── NAR_RECOVERY_HANDOFF_20261124.md
│   └── NAR_RECOVERY_PILOT_20261124.zip
├── P8/
│   ├── P8.0_20261124/
│   ├── P8A_20261124/
│   └── P8B_20261124/
└── P9/
    ├── P9_20261125/
    └── P95_20261126/
```

各folder内に研究報告、portable ZIP、候補config、sha、判定、当時CURRENT、読み戻し監査などが保存されている。Libraryの**portable bundleは原Canonical全体を含まない**。入力データ実体が必要ならDriveの現行世代から、あるいはSHA確認済み一時キャッシュから取得する。

### 7.4 実行環境・共通Data Storage

- 共通`tools/data-storage`を優先し、DuckDBは**in-process query engine**として利用。永続`.duckdb`ファイルを正本にしない。Parquetが長期分析データ正本。
- 標準の承認済みオフライン依存セット（環境がPython 3.13/Linux x86_64の場合）: **DuckDB 2.0.1 / PyArrow 25.0.1 / NumPy 2.2.4**。
- private approved bundle Drive file ID: `1zsU9BGNUkWd4aHg2kDKMNh699tE2i9Db`、外側SHA `ceee50c7f3e7b2dc74bc8401320d1b69e96cee8d7809383b876677c74c7caa16`。毎回レジストリの**現行値**を読んで一致を確認し、動作済みvenvは無駄に再installしない。
- `data_storage check-deps`と実入力のsmoke／schema監査を行う。現在のsandboxに過去の`/mnt/data`や`/tmp/narvenv`が残っていることを次スレッドで**仮定しない**。
- 実装の可読性を優先し、処理単位のコメント・メソッド説明を明確にする（既存のユーザー方針として三項演算子・不要な型推論は避ける）。Gitの直接read/writeを優先。単なる監査でIssues/Actionsを起動しない。特別なrunner・Secrets・長時間処理・正式artifact chainが必要なときだけ共通ポリシーに従ってActionsを判断。privateデータを公開Gitやpublic Issueに置かない。

---

## 8. P10で何を行うべきか（次の作業）

**開始状態**: `P10.design = READY_DESIGN_NOT_EXECUTED`。いきなり回収率を集計したり、見栄えのよい馬券種を後から選んだりしない。

### P10.0 事前設計・固定（最初の成果物）

1. Git mainから**この引き継ぎ書・CURRENT v1.5・experiment_registry・P10 handoff 11/26・WIN/PLACE candidate config・各報告・P0.1・共通runtime policy**を読み、version/SHAを取得する。
2. 目的指標を分離: **WIN=1位勝馬評価**、**PLACE=実3着以内馬の候補選択**、**複合馬券=実際の買い目と払戻からの収益性**。一つの勝率やPLACEのgross件数をROIへ読み替えない。
3. **比較候補と馬券ルール**を結果を読む前に固定。例として「Astar上位3頭」「WIN1頭を軸にPLACEの別順位から相手を採用」などの**案**はあり得るが、現時点では未承認・未検証。馬券種、頭数、点数、重複・同着・取消・返還処理、1点あたり金額、総投資額、購入しない条件、最大支出、対象レース、未知馬の扱いを**先に定義**する。
4. 学習／選択／評価の境界と、2024～2025年まで複数回見ている問題を明文化する。2026年は現行契約では触らない。新しい独立試験にはユーザー承認のCanonical拡張・時点別予想Freeze・運用プロトコルが必要。
5. `post/payout`は**予想と買い目が凍結されてから**、専用evaluatorでのみ結合する。過去払戻・当日オッズ・人気で予測順位や買い目を後付け最適化しない（新たな市場モデルは別契約が必要）。
6. ベースライン／追加案の比較は同一レース母集団で実施し、当たりの数、券種別的中、投資、払戻、ROI、信頼区間、年間・会場・期間別の偏りと分母・coverageを報告。**スコアを勝率や確率として直接扱わない**。
7. 研究用のモデルカード、買い目Freeze、評価専用パイプライン、再現性・リーク監査、採否台帳、報告、Git/Drive/LibraryのSHA読み戻しを成果物として残す。未達ならHOLDとする。

### P10に対してしてはいけないこと

- P95-JBをAstarの**WIN**に上乗せして本命モデルを無断置換しない。
- P8B不昇格・P9不採用の係数を、説明なく統合し直さない。
- PLACEの上位3頭の実3着内ヒットが+98だったことを、**WIN1頭＋PLACE相手2頭のハイブリッド結果**だと断定しない。実際に組み合わせた順位と買い目のFreezeを作ってから測定する。
- 2024～2025年を「独立未見」と呼ばない。P10で都合のよい券種や金額を後から選ばない。
- 人気・オッズ・払戻・対象レース結果・同日／未来情報をモデル入力へ流さない。
- 2026の評価・2026 Canonical生成・本番自動購入を、今回の引き継ぎの承認に含めない。

---

## 9. 主要な証跡の照合用SHA-256

| 資料・モデル | SHA-256 |
|---|---|
| 現行研究CURRENT v1.5 | `e1ba312a669e68951ecaedc3536e32bff1edaaa09494b82bbd1a3a05b10a36b1` |
| 現行experiment_registry schema 6 | `9fe299befbd9f8bf790454a45ae1d603214623c2ee058eddc9575bcacb258a3d` |
| Canonical `manifest.json` | `bdc6cc603f5a199fa513bffea3b0450588df828c0bdbac5c52e980f4ab6f926a` |
| P8原設計 | `8ba456092f52642aa2c8a0a66b0f065e9a5bd83db13bd9a49957c2ca6fc906c5` |
| P8A WIN candidate config | `bea7046ab28aa1f18c11e387634f18d70e8687f38dd22cea54c5213b9f622bc2` |
| P8A報告 | `669ac59d93cc183d91d2552e2da373e3cc4dc30ad207c673edd0fa94377c1691` |
| P8A portable evidence ZIP | `209bd8ac6f333d5a7710513b21b8ebbc7d325e98a7b325241394abea9783b2dd` |
| P8B報告 | `e9de7bf7eccaeb89eeb18addeef8049946dddb4ad50d89a17960d90af8638b80` |
| P8B portable evidence ZIP | `c6a578868978c658ab0d7013fea17fdd67c42735c3bfc8dc82f07486ced22a41` |
| P9報告 | `00367ce4911af819e46160003d699d3633a494af829a02d9f8cd2c821e9907fc` |
| P9 portable evidence ZIP | `506a60106048f281225bafdb7b8554c9c3751f5826159372ec93224d6fdaa45a` |
| P95 PLACE candidate config | `be719a743c5773c941c81baf08fdff6a3f981def6b4b8e46c843f5acdcba6c78` |
| P95研究報告 | `82bbd179f1f664ffb164b2091c25264b5327473bb9eb58a37a63bb175cfb58d9` |
| P95 portable evidence ZIP | `00b54f542d78c494d43f951e5771e86628b7efb26afce871436033d7fe19a377` |
| P95確認結果 `confirmation_result.json` | `d84e247e9b80743c984a2b9765570d99d8cfea405df809964c4ea57cc7966997` |
| P95実行source bundle | `6785a05747c1194403fba91cb52c548f26f3d32be169bc3812fb67e7907421c4` |
| P10 handoff 2026-11-26 | `64f61fe8ed871897c193c74774e6df2fb4601d9429826349d49335b61fc67e20` |

**注**: Gitの`blob SHA`（SHA-1系）とファイル本文の`SHA-256`、ZIP外側SHAとZIP内各ファイルSHAは**別物**。Drive/Libraryへ戻したファイルのSHAは実物で比較する。保存されたportable ZIPの原データ不包含は設計どおりであり、欠損事故ではない。

---

## 10. 再開・監査の作業チェックリスト

- [ ] Git mainの`CURRENT`が依然v1.5か確認。進んでいれば**新しいCURRENTを優先**し、本書との変更点を抽出。
- [ ] `CANONICAL_DATA_SPEC.md`、P0.1訂正、Canonical `CURRENT.json` / manifestの世代とSHAを確認。
- [ ] `experiment_registry.json`、WIN/PLACEのcandidate config、P10 handoff 20261126を読み、固定候補と未承認範囲を復元。
- [ ] P8A/P8B/P9/P95各報告と不採用台帳を確認。古い版／基準を勝手に採用しない。
- [ ] 必要なParquet/FreezeはDriveから実取得し、各runの`delivery_manifest.json`・`SHA256SUMS`に照合。オリジナルは改変しない。
- [ ] 共通data-storage / Pythonランタイムの現行registryを確認。存在しないキャッシュやvenvを仮定しない。
- [ ] P10設計文書を**先にGitへ固定**し、モデル・馬券種・単価・対象・評価期間・閾値・欠損・返還などを明文化。
- [ ] 新しい特徴量・予想・買い目・評価の分離、1/4-thread parity、同日未来注入、label/payout隔離をテスト。
- [ ] 成果物はGit/Drive/Libraryへ別runで保存しSHA読み戻し、判定台帳とCURRENTを最後に更新。
- [ ] **2026・本番運用・自動購入・市場Edge**は現在未承認であることを維持。

---

## 11. 参考資料の読み順（最短経路）

**P10だけ進める場合**: ①[CURRENT](https://github.com/yukki0113/GPT/blob/main/local-horse-racing/docs/NAR_PREDICTION_RESEARCH_CURRENT.md) → ②[registry](https://github.com/yukki0113/GPT/blob/main/local-horse-racing/research/p8/experiment_registry.json) → ③[2026-11-26 P10 handoff](https://github.com/yukki0113/GPT/blob/main/local-horse-racing/docs/NAR_P10_HANDOFF_20261126.md) → ④[WIN設定](https://github.com/yukki0113/GPT/blob/main/local-horse-racing/research/p8/a/candidate_config.json)・[PLACE設定](https://github.com/yukki0113/GPT/blob/main/local-horse-racing/research/p95/candidate_config.json) → ⑤[Canonical契約](https://github.com/yukki0113/GPT/blob/main/local-horse-racing/docs/CANONICAL_DATA_SPEC.md) → ⑥[P9.5報告](https://github.com/yukki0113/GPT/blob/main/local-horse-racing/docs/NAR_P95_REPORT_20261126.md)。

**計算・データを再現する場合**: 上記に加えてP8原設計、P8A/B/P9各報告、Gitの実行コード／実行source bundle、各Drive研究フォルダの詳細Freeze、Canonical manifest/ledger/Parquet、共通data-storage設定まで読む。

**過去の復旧事情を調べる場合**: Library `/地方競馬予想/Recovery_20261124/` の引き継ぎとZIP、GitのP8.0監査を読む。以前の紛失したv0.1.xを再現できたと誤記しない。

---

**最終の引き継ぎ結論**: 現在の研究状態は **P9.5完了 → P10設計開始可能**。WINは`P8-Astar-r1`、PLACEは`P95-PLACE-JB-r1`。予想順位の改善と収益性は別問題。**既存の採用・不採用・未承認境界を維持したままP10を事前設計し、再現性と証跡を残して進める。**
