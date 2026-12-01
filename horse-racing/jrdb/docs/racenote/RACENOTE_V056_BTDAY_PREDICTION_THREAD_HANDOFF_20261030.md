# RaceNote v0.5.6 — 予想スレッド引継ぎ / 初回BTDAY受入運用

**2026-11-21 単一指示化の上位追記**：ユーザーのT1/T2入力は `RACENOTE_UNIFIED_T1_T2_INSTRUCTION_CONTRACT_20261121.md` に従う。内部request JSON・producer acceptance Issue・Freezeの二段階指示をユーザーへ要求せず、ChatGPTが既存orchestratorとLLM著述/検証を遂行する。この文書以下のBTDAY・二段階Freezeの科学的境界は不変更。
# RaceNote v0.5.6 — 予想スレッド引継ぎ / 初回BTDAY受入運用

更新 2026-10-30。**運用区分: 実戦試験候補（正式昇格は初回BTDAY成功後）**。

## 2026-11-05 Confidence B/C定義訂正（新規未Freezeのみ）

初回Shadow v2.2昇格時の「B/Cを3着内軸の可否で分ける」定義変更は撤回。正式ConfidenceはA＝◎を勝ち馬として積極支持、B＝◎が最有力だが他にも勝ち負けできる馬がいる、C＝最終5頭の勝利候補の優劣が付きにくい、Z＝従来の別枠。Shadowの着内軸評価は補助レビューに限る。正本は `docs/racenote/RACENOTE_V056_CONFIDENCE_BC_V22_PROMOTION_20261105.md`。Predictionでordinary five→◎○→Challenger→最終印を決定しFreezeした後、Confidenceは印を変更せず独立評価する。

## 守るべき設計

- BTDAY / FORWARD のLLM判断、Prediction Freeze、Confidence Freezeは単一共通処理。印選定はv0.5.5 r6同様、全頭比較LLM著述。Confidenceは勝ち切りの確信度(A/B/C)、対象外Z。
- Predictionは `decision_core` 内に `prediction_audit_comment` を含み、Confidenceを入れない。
- Prediction Freezeをmainに永続化・verifyした後にだけ、凍結済み◎を見て `confidence_review`（勝ち切り根拠、強敵との比較、敗北シナリオなど）を独立著述する。Confidence Freeze完了まで結果/配当/当日市場を開かない。
- BTDAY：後から結果照会・評価。新聞短評清書工程は起動しない。
- FORWARD：PACI専用T1とBTDAY共通の二段階Freezeは接続。両Freeze完了後の新聞短評清書/掲載工程は別マイルストーン（未導入）。
- 旧v055のセッション/Frozenに手を触れない。v056実装をv055の既存ルートへ挿し込まない。

## 現時点の入口

- v056専用T1 Orchestrator: `.github/workflows/racenote_v056_t1_orchestrator.yml`
- リクエスト: `horse-racing/jrdb/backtests/requests/orchestrator-v056/<unique>.json`。JSON形式 `{"mode":"NEXT","selection_id":null}` または `{"mode":"EXISTING","selection_id":"BTDAY-NNNN"}`。
- `NEXT` は統合poolの**未使用・eligible日付から年/sourceを事前固定せず1日をランダム選定**する。選定後、`selection.json.sources[0]` のcanonical source contractで取得経路を分岐する。`historical_warehouse` は受入済みHistorical Warehouse、`paci` はcanonical Drive PACIを使用する。対象日が当日以降の場合はPACI必須。共有 `racenote_v056_btday_turn1_shared.yml` でmarket-blind T1を作成後、`racenote_v056_racezip_delivery.py` でArtifact `racenote-v056-orchestrator-BTDAY-NNNN` を公開する。
- v056 T1パス `horse-racing/jrdb/backtests/BTDAY-NNNN/YYYYMMDD/v056`。
- 新T2の機械的実行器: `src/racenote_v056_turn2_two_phase.py`。LLM著述した全レースの `incoming/llm_decisions.json` 提出後 `racenote_v056_llm_prediction_freeze.yml` → mainの `frozen/day_handoff.json` と `frozen/records.json` を照合。
- 独立したLLM Confidenceを `incoming/llm_confidence.json` 提出後 `racenote_v056_llm_confidence_freeze.yml` → mainの `confidence_frozen/day_handoff.json` と `turn2_summary.json` を照合。
- フローは1ルートずつ。GitHub Actions起動と正常終了、実際のmain反映をそれぞれチェックする。CIの構造テスト成功だけではBTDAY成功とみなさない。
- 指示 `T2_ONLY` は次BTDAYの先行T1を起動しないモード。初回v056の受入ではまず単独T1→T2_ONLYが安全。

## 予想スレッドが最初にすべきこと

1. mainにv056 tools/workflowsがmerge済みか、CI実行結果と直近SHAを検証。未mergeならT1を起動しない。
2. 統合BTDAY poolの未使用適格日から新v056 orchestratorでランダム選定する。年やsourceを先に固定しない。選定後のcanonical source（Historical Warehouse / Drive PACI）と日付区分（PAST / UPCOMING）を確認する。既存v055 T1 Orchestratorと**リクエスト先を混同しない**。
3. NEXTのreserve/t1/deliver各job・Artifact・index/全レースSHAを監視。失敗時は原因を修正して同一BTDAYを再開し、日付を勝手に変更しない。
4. 全36RのReaderでLLM独立予想・圧縮短評を生成。全レースを揃えてPrediction Freezeを確定。凍結済みPredictionを再予想・変更しない。
5. 全36Rの◎についてLLMが独立したConfidenceを構造記録付きで判断。Confidence Freezeを確定。結果はこの後の既存cohort gateに従って解禁。
6. 両Freezeのsession, contract, roster, SHA, commit, workflow成功、Confidence件数、印の一貫性を報告。2段階目の完了前に結果を開かない。

## 未検証として扱うもの

- Historical Warehouse / canonical Drive PACI の双方をBTDAY sourceとして扱う統合NEXTは、変更後の実データ初回起動で受入確認する。PACI経路も結果・当日市場をPrediction/Confidence Freeze前に開かない。
- FORWARD PACI T1は `racenote_v056_forward_turn1.py` と `racenote_v056_forward_paci_t1.yml` で実装。PACIは既存Driveの `PACI` フォルダを正本とし、`racenote_v056_forward_drive_paci.py` で指定Drive IDから取得。JRDB直接再取得は禁止。日次の本番入力受入は未実施。新聞清書・PWA連携は未実装・未受入。指示書 `RACENOTE_V056_FORWARD_PACI_RUNTIME_20261030.md` を参照。
- T1の直後に生成したReader ZIPを受けたLLMの実予想作業は、予想スレッド側の責務。
- `config/racenote_forecast_logic_current.json` の古いresearch pointerに依存せず、初回実験は明示的v056のworkflow/contractを指定する。成功までcurrentを一括変更しない。

## 切戻し

v056の新規起動を止め、旧v055 r6の旧root / Freeze / workflowは保持する。いずれのFrozenも上書きしない。

## B/C軸固定Shadow研究（オプトイン・正本無変更）

A/B/C/Z正本の意味・閾値・Freeze・T2完了条件は**変更しない**。新規BTDAYで明示的にShadow研究を行う場合のみ、PredictionとConfidenceの両Freezeをmainで検証した後、**結果・当日市場を見る前**に別系統のB/C軸固定判定を作成する。A/ZはShadow対象外。新規BTDAY実行はこの節だけでは許可されない。

定義・著述手順・結果非参照宣言・独立研究成果物の固定は [RACENOTE_V056_BC_SHADOW_RESEARCH_OPERATION_20261104.md](RACENOTE_V056_BC_SHADOW_RESEARCH_OPERATION_20261104.md) を参照する。提出検査器は `src/racenote_v056_bc_shadow.py`。自動生成・本番Confidence上書きはしない。Shadow完了を既存の結果解禁ゲート／TURN2_COMPLETEの条件に**追加しない**。
