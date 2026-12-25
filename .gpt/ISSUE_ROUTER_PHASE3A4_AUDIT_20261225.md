# Phase 3-A4 — Issue Router consolidation, wave 1 (2026-12-25 JST)

Baseline: `37505bcb586b43b564edd762969a93dd7339cae4`. Repository workflow inventory: 316 YAML files (all trigger headers read). Phase 3-A3 actual Issue #2862 had 83 issue-event run records (Router success + 82 skipped). All 83 files were read in full. Existing registry had 15 routes / 14 target workflows; none of the 82 legacy workflow paths overlapped with those targets. No deletion or assumed retirement.

## Wave 1

37 single-job, single-prefix workflows with no additional write permission beyond issues:write, no non-GitHub secrets, and no event-context/manual special handling were selected. Change only trigger transport and request resolution, preserve original job name, steps, result/artifact contracts, permissions, existing concurrency, and business logic. Owner-only routing is enforced consistently, including workflows previously using prefix-only guards. Canonical prefix case required. Legacy titles with empty or free-text suffix remain accepted (single-line printable suffix <=256); new requests should use unique IDs. Issue body is fetched from the current Issue through GitHub API, not forwarded by router. Request title, open state, owner, issue number and router payload metadata validated before any old step; failure/always steps cannot write on rejected identity. Manual fallback accepts an existing open owner request Issue number, main only and owner actor only. Do not manually dispatch an already running request; use the existing retry policy.

| Workflow | Prefix | New event |
|---|---|---|
| keibailuka_settlement_issue.yml | `[KEIBAILUKA_SETTLEMENT_REQUEST]` | `legacy_keibailuka_settlement_request` |
| jrdb_newspaper_day_issue.yml | `[JRDB_NEWSPAPER_DAY_REQUEST]` | `legacy_jrdb_newspaper_day_request` |
| racenote_mark_policy_research_v0_1.yml | `[RACENOTE_MARK_POLICY_V01]` | `legacy_racenote_mark_policy_v01` |
| racenote_semantic_author_research_v0_2.yml | `[RACENOTE_SEMANTIC_AUTHOR_V02]` | `legacy_racenote_semantic_author_v02` |
| jrdb_pwa_fact_lite_build.yml | `[JRDB_PWA_FACT_LITE_BUILD]` | `legacy_jrdb_pwa_fact_lite_build` |
| jrdb_fact_lite_dual_shadow_issue.yml | `[JRDB_FACT_LITE_DUAL_SHADOW]` | `legacy_jrdb_fact_lite_dual_shadow` |
| racenote_betting_audit_issue.yml | `[RACENOTE_BETTING_AUDIT_REQUEST]` | `legacy_racenote_betting_audit_request` |
| jrdb_pwa_delivery_audit_issue.yml | `[JRDB_PWA_DELIVERY_AUDIT]` | `legacy_jrdb_pwa_delivery_audit` |
| jrdb_debut_ability_smoke_issue.yml | `[JRDB_DEBUT_ABILITY_SMOKE]` | `legacy_jrdb_debut_ability_smoke` |
| jrdb_warehouse_research_materialize_issue.yml | `[JRDB_WAREHOUSE_RESEARCH_MATERIALIZE]` | `legacy_jrdb_warehouse_research_materialize` |
| nar_backfill_issue.yml | `[NAR_BACKFILL_REQUEST]` | `legacy_nar_backfill_request` |
| racenote_archive_resolver_test_issue.yml | `[RACENOTE_ARCHIVE_RESOLVE_TEST]` | `legacy_racenote_archive_resolve_test` |
| racenote_archive_test_issue.yml | `[RACENOTE_ARCHIVE_TEST]` | `legacy_racenote_archive_test` |
| jrdb_training_stage2b_parquet_issue.yml | `[JRDB_TRAINING_STAGE2B_PARQUET]` | `legacy_jrdb_training_stage2b_parquet` |
| keirin_historical_probe_issue.yml | `[KEIRIN_HISTORICAL_PROBE]` | `legacy_keirin_historical_probe` |
| jrdb_official_existing_ability_smoke_issue.yml | `[JRDB_OFFICIAL_ABILITY_SMOKE]` | `legacy_jrdb_official_ability_smoke` |
| racenote_semantic_pairwise_research_v0_2.yml | `[RACENOTE_SEMANTIC_PAIRWISE_V02]` | `legacy_racenote_semantic_pairwise_v02` |
| racenote_gen0_g001_manifest_issue.yml | `[RACENOTE_GEN0_G001_MANIFEST]` | `legacy_racenote_gen0_g001_manifest` |
| racenote_gen0_result_acquire_issue.yml | `[RACENOTE_GEN0_RESULT_ACQUIRE]` | `legacy_racenote_gen0_result_acquire` |
| jrdb_newspaper_current_audit_issue.yml | `[JRDB_NEWSPAPER_CURRENT_AUDIT]` | `legacy_jrdb_newspaper_current_audit` |
| keirin_historical_racelist_probe_issue.yml | `[KEIRIN_RACELIST_PROBE]` | `legacy_keirin_racelist_probe` |
| racenote_gen0_3_day_author.yml | `[RACENOTE_GEN03_DAY_AUTHOR]` | `legacy_racenote_gen03_day_author` |
| keirin_historical_structure_probe_issue.yml | `[KEIRIN_STRUCTURE_PROBE]` | `legacy_keirin_structure_probe` |
| keibailuka_shadow_issue.yml | `[KEIBAILUKA_SHADOW_REQUEST]` | `legacy_keibailuka_shadow_request` |
| keirin_historical_month_poc_issue.yml | `[KEIRIN_MONTH_POC]` | `legacy_keirin_month_poc` |
| jrdb_runperf_smoke_issue.yml | `[JRDB_RUNPERF_SMOKE]` | `legacy_jrdb_runperf_smoke` |
| racenote_semantic_author_research_v0_3.yml | `[RACENOTE_SEMANTIC_AUTHOR_V03]` | `legacy_racenote_semantic_author_v03` |
| keirin_historical_annual_audit_issue.yml | `[KEIRIN_ANNUAL_AUDIT]` | `legacy_keirin_annual_audit` |
| jrdb_retry403_test_issue.yml | `[JRDB_RETRY403_TEST]` | `legacy_jrdb_retry403_test` |
| eval_ocr_chat.yml | `[EVAL_OCR_REQUEST]` | `legacy_eval_ocr_request` |
| jrdb-race-review-acceptance.yml | `[JRDB_RACE_REVIEW_ACCEPTANCE]` | `legacy_jrdb_race_review_acceptance` |
| racenote_schedule_issue.yml | `[RACENOTE_SCHEDULE_REQUEST]` | `legacy_racenote_schedule_request` |
| keirin_crossyear_structure_audit_issue.yml | `[KEIRIN_CROSSYEAR_STRUCTURE_AUDIT]` | `legacy_keirin_crossyear_structure_audit` |
| jrdb_analysis_parquet_canonical_issue.yml | `[JRDB_ANALYSIS_PARQUET_CANONICAL]` | `legacy_jrdb_analysis_parquet_canonical` |
| racenote_gen0_3_realdata_author.yml | `[RACENOTE_GEN03_AUTHOR]` | `legacy_racenote_gen03_author` |
| gpt_git_binary_read_issue.yml | `[gpt-git-binary-read]` | `legacy_gpt_git_binary_read` |
| jrdb_newspaper_poc_issue.yml | `[JRDB_NEWSPAPER_POC_REQUEST]` | `legacy_jrdb_newspaper_poc_request` |

## Remaining 45 legacy workflows

These retain their existing triggers until individual compatibility/lifecycle review. A skipped run is not evidence that a workflow can be deleted. Prioritize production dependency paths; do not blindly remove active triggers. Any complete retirement needs documented replacement/usage evidence. Mixed event, multiple job, payload context, secrets, repository writes, Pages/releases, and compatibility fallbacks need separate targeted checks.

| Workflow | Prefix(es) | Review reason |
|---|---|---|
| keibailuka_historical_chat.yml | `[KEIBAILUKA_HISTORICAL_REQUEST]`, `[KEIBAILUKA_ANALYSIS_REQUEST]` | multiple jobs; multiple/exact/nonstandard title |
| jrdb_ability_snapshot_audit_issue.yml | `[JRDB_ABILITY_SNAPSHOT_AUDIT]` | external secrets |
| keirin_historical_10y_backfill_issue.yml | `[KEIRIN_10Y_BACKFILL]` | multiple jobs |
| jrdb_newspaper_kensho_merge_issue.yml | `[JRDB_NEWSPAPER_KENSHO_MERGE_REQUEST]` | write permissions |
| racenote_btday_freeze_runner_temp.yml | `[RACENOTE_FREEZE_RUNNER_SMOKE]` | historical/one-off lifecycle review |
| jrdb_newspaper_external_merge_issue.yml | `[JRDB_NEWSPAPER_EXTERNAL_MERGE_REQUEST]` | write permissions |
| jrdb_ability_holdout_issue.yml | `[JRDB_ABILITY_HOLDOUT]` | external secrets |
| jrdb_legacy_source_probe_issue.yml | `[JRDB_LEGACY_SOURCE_PROBE]` | external secrets |
| data_storage_fallback_issue.yml | `[DATA_STORAGE_FALLBACK]` | external secrets |
| jrdb_analysis_win5_migrate_issue.yml | `[JRDB_ANALYSIS_WIN5_MIGRATE]` | external secrets |
| jrdb_runperf_holdout_issue.yml | `[JRDB_RUNPERF_HOLDOUT]` | external secrets |
| racenote_v11p_repeat_settlement_issue.yml | `[RACENOTE_V11P_REPEAT_SETTLEMENT]` | write permissions |
| gpt_git_update_issue.yml | `[gpt-git-update]` | write permissions |
| jrdb_pwa_publish_data.yml | `[JRDB_PWA_DATA_PUBLISH]` | write permissions |
| jrdb_post_race_refresh_issue.yml | `[JRDB_POST_RACE_REFRESH]` | external secrets |
| jrdb_bac_duplicate_inspect_issue.yml | `[JRDB_BAC_DUP_INSPECT]` | external secrets |
| jrdb_runperf_compare_issue.yml | `[JRDB_RUNPERF_COMPARE]` | external secrets |
| jrdb_legacy_daily_annualize_issue.yml | `[JRDB_LEGACY_DAILY_ANNUALIZE_REQUEST]` | external secrets |
| eval_jrdb_dataset_issue.yml | `[EVAL_JRDB_DATASET]` | external secrets |
| jrdb_newspaper_skeleton_publish_issue.yml | `[JRDB_NEWSPAPER_SKELETON_PUBLISH_REQUEST]` | write permissions |
| jrdb_pwa_redeploy_issue.yml | `[JRDB_PWA_REDEPLOY]` | write permissions |
| jrdb_document_oneshot_20261015.yml | exact/nonstandard | multiple/exact/nonstandard title; event-context/manual compatibility; historical/one-off lifecycle review |
| eval_media_chat.yml | `[EVAL_MEDIA_REQUEST]` | event-context/manual compatibility |
| jrdb_post_race_parquet_dry_run_issue.yml | `[JRDB_POST_RACE_PARQUET_DRY_RUN]` | external secrets |
| jrdb_runperf_audit_issue.yml | `[JRDB_RUNPERF_AUDIT]` | external secrets |
| boatrace_pre_race_issue.yml | `[BOATRACE_PRE_RACE_REQUEST]` | event-context/manual compatibility |
| jrdb_document_fetch_issue.yml | `[JRDB_DOCUMENT_FETCH]` | external secrets |
| racenote_btday_0042_0043_temp.yml | `[RACENOTE_DAILY_BTDAY0042_0043]` | write permissions; historical/one-off lifecycle review |
| jrdb_momotaro_newspaper_publish_issue.yml | `[MOMOTARO_NEWSPAPER_PUBLISH_REQUEST]` | write permissions |
| jrdb_official_existing_ability_audit_issue.yml | `[JRDB_OFFICIAL_ABILITY_AUDIT]` | external secrets |
| jrdb_pwa_fact_lite_publish.yml | `[JRDB_PWA_FACT_LITE_PUBLISH]` | write permissions; external secrets |
| boatrace_results_chat.yml | `[BOATRACE_RESULTS_REQUEST]` | event-context/manual compatibility |
| jrdb_historical_warehouse_family.yml | `[JRDB_WAREHOUSE_FAMILY]` | event-context/manual compatibility |
| jrdb_analysis_parquet_shadow_issue.yml | `[JRDB_ANALYSIS_PARQUET_SHADOW]`, `[JRDB_ANALYSIS_V14_SHADOW]`, `[RACENOTE_TREND_SMOKE]` | external secrets; multiple jobs; multiple/exact/nonstandard title; event-context/manual compatibility |
| jrdb_cha_duplicate_inspect_issue.yml | `[JRDB_CHA_DUP_INSPECT]` | external secrets |
| jrdb_daily_403_probe_issue.yml | `[JRDB_DAILY_403_PROBE]` | external secrets |
| jrdb_prerace_duplicate_inspect_issue.yml | `[JRDB_PRERACE_DUP_INSPECT]` | external secrets |
| jrdb_ability_compare_issue.yml | `[JRDB_ABILITY_COMPARE]` | external secrets |
| jrdb_ukc_availability_probe_issue.yml | `[JRDB_UKC_AVAILABILITY_PROBE]` | external secrets |
| jrdb_debut_ability_snapshot_audit_issue.yml | `[JRDB_DEBUT_ABILITY_SNAPSHOT_AUDIT]` | external secrets |
| jrdb_post_race_parquet_refresh_issue.yml | `[JRDB_POST_RACE_PARQUET_REFRESH]` | external secrets |
| jrdb_debut_ability_coverage_issue.yml | `[JRDB_DEBUT_ABILITY_COVERAGE]` | external secrets |
| racenote_v11p_settlement_issue.yml | `[RACENOTE_V11P_SETTLEMENT]` | write permissions |
| maintenance_reclassify_stale_issues_20260917.yml | exact/nonstandard | multiple/exact/nonstandard title; historical/one-off lifecycle review |
| racenote_gen0_3_realdata_prepare.yml | `[RACENOTE_GEN03_PREPARE]` | event-context/manual compatibility |

## Verification

- Read-only baseline API query: [Issue #2862](https://github.com/yukki0113/GPT/issues/2862), [Router run](https://github.com/yukki0113/GPT/actions/runs/51704404509).
- Local YAML parse and structural comparison: 37 original business step sequences, permissions, job settings and existing concurrency preserved after normalizing Issue context replacement and verification guards.
- Actual existing Router resolve script exercised offline: 111 title variants (bare prefix, legacy free-text and unique ID), all routed to correct target.
- New github-script preflight executed against mock GitHub API: 481 cases, correct routed/manual requests accepted; wrong source/owner/title/request/workflow/number, closed issue, pull request, disallowed event rejected before outputs.
- No production execution, branch deletion, historical run deletion or legacy workflow retirement in this wave.
- Expected opened-Issue run records for unrelated smoke: 46 (Router + 45 legacy; previously 83), excluding target repository_dispatch run. Actual GitHub execution must confirm before claiming measured reduction.
- Phase 3-A4 remains PARTIAL until remaining routes are safely classified/migrated and representative runtime verification completes.

## Runtime verification and correction

- Wave 1 deployment: `f0d1cba7093432d24ac1524f54482f39988e3909`. Initial push exposed invalid YAML run-name semantics: an unquoted space before # in the manual run-name expression caused the remainder to be parsed as a YAML comment. 37 workflow validation-only push failure records were observed, not executed business jobs.
- Fixed in `96158e3a9966c07b20c441d3b0216b40ca7969b1` by removing the hash character. All 37 run-name expressions parsed in full, original structural/Router/mock JS tests repeated and passed, and all 37 files read back byte-identically. Fixed commit push workflow list: only pre-existing Common data storage CI, [run 51708817544](https://github.com/yukki0113/GPT/actions/runs/51708817544), success; no workflow validation failure records.
- Exactly one existing synthetic regression request: [Issue #2863](https://github.com/yukki0113/GPT/issues/2863), creator yukki0113. No second Issue/retry. Its opened-event Router run started on the first deployment; subsequent repository_dispatch target used the corrected main commit.
- Actual issue-event run records for the exact title: **46** (1 Router success + 45 skipped), versus baseline 83 (1 success + 82 skipped). Reduction 37/83 = 44.6% of all Issue records; 37/82 = 45.1% of skipped records.
- [Router run 51708704596](https://github.com/yukki0113/GPT/actions/runs/51708704596) success/attempt 1, [RESULT](https://github.com/yukki0113/GPT/issues/2863#issuecomment-8053315800) dispatch accepted.
- [RunPerf target run 51708834691](https://github.com/yukki0113/GPT/actions/runs/51708834691) repository_dispatch, corrected head, success/attempt 1. New request guard and existing synthetic tests succeeded; [RESULT](https://github.com/yukki0113/GPT/issues/2863#issuecomment-8053333465) PASS. Issue closed/completed automatically. 
- No production job intentionally invoked; Common data storage CI ran on the changed workflow path, using default test-only push settings. No real data or publication in the synthetic Issue test.
- Wave 1 **PASS for representative routed regression and measured reduction**; all 37 business workloads individually are not runtime-verified. Manual fallback is mock tested only. No arbitrary retry or wholesale disablement of remaining workflows.
- Remaining 45 by mutually exclusive review group: 11 additional write permissions, 24 external secrets (without additional write permissions), 10 other complex/one-off paths. Phase 3-A4 overall remains **PARTIAL**; do not proceed to Phase 3-A5 as though consolidation were complete. Separate review/migration waves required.

## Phase 3-A4-2 — External credential-bearing workflow migration (wave 2)

Baseline: `1211ab101912d6efc84aa5bcc19ffc6484d97f77`. Reviewed all 24 remaining workflow files in the external-credential group (without extra repository write permissions). Migrate 24 workflow files / 26 existing prefixes / 25 jobs. No secret values are requested, logged, copied, or read by this migration. Existing secret bindings, step order, business commands, artifact/result contracts, permissions, job timeout, and job-specific permissions remain unchanged. No real JRDB or authenticated bridge call is made for the migration validation.

- Route transport uses the already established repository_dispatch + owner manual fallback.
- Routed entry additionally requires the actual GitHub Actions bot actor (observed in wave 1 target run 51708834691), correct Router payload, target path, owner-only open non-PR Issue, exact current title and prefix, numeric identity. All original steps including always/failure conditions remain behind the guard. Secret references unchanged; no new credential scope.
- `jrdb_analysis_parquet_shadow_issue.yml` has three prefixes across two jobs: the two shadow prefixes stay in the migrate job and Trend smoke stays separate. The manual fallback requires an explicit route_prefix choice and verifies it against the actual Issue.
- Previously prefix-only entry points are now owner-only consistently with the repository Router policy. Canonical case and existing title suffix compatibility maintained. Manual fallback is an owner-only recovery path, not a second automatic trigger.

| Workflow | Prefix | Event |
|---|---|---|
| jrdb_ability_snapshot_audit_issue.yml | `[JRDB_ABILITY_SNAPSHOT_AUDIT]` | `legacy_jrdb_ability_snapshot_audit` |
| jrdb_ability_holdout_issue.yml | `[JRDB_ABILITY_HOLDOUT]` | `legacy_jrdb_ability_holdout` |
| jrdb_legacy_source_probe_issue.yml | `[JRDB_LEGACY_SOURCE_PROBE]` | `legacy_jrdb_legacy_source_probe` |
| data_storage_fallback_issue.yml | `[DATA_STORAGE_FALLBACK]` | `legacy_data_storage_fallback` |
| jrdb_analysis_win5_migrate_issue.yml | `[JRDB_ANALYSIS_WIN5_MIGRATE]` | `legacy_jrdb_analysis_win5_migrate` |
| jrdb_runperf_holdout_issue.yml | `[JRDB_RUNPERF_HOLDOUT]` | `legacy_jrdb_runperf_holdout` |
| jrdb_post_race_refresh_issue.yml | `[JRDB_POST_RACE_REFRESH]` | `legacy_jrdb_post_race_refresh` |
| jrdb_bac_duplicate_inspect_issue.yml | `[JRDB_BAC_DUP_INSPECT]` | `legacy_jrdb_bac_dup_inspect` |
| jrdb_runperf_compare_issue.yml | `[JRDB_RUNPERF_COMPARE]` | `legacy_jrdb_runperf_compare` |
| jrdb_legacy_daily_annualize_issue.yml | `[JRDB_LEGACY_DAILY_ANNUALIZE_REQUEST]` | `legacy_jrdb_legacy_daily_annualize_request` |
| eval_jrdb_dataset_issue.yml | `[EVAL_JRDB_DATASET]` | `legacy_eval_jrdb_dataset` |
| jrdb_post_race_parquet_dry_run_issue.yml | `[JRDB_POST_RACE_PARQUET_DRY_RUN]` | `legacy_jrdb_post_race_parquet_dry_run` |
| jrdb_runperf_audit_issue.yml | `[JRDB_RUNPERF_AUDIT]` | `legacy_jrdb_runperf_audit` |
| jrdb_document_fetch_issue.yml | `[JRDB_DOCUMENT_FETCH]` | `legacy_jrdb_document_fetch` |
| jrdb_official_existing_ability_audit_issue.yml | `[JRDB_OFFICIAL_ABILITY_AUDIT]` | `legacy_jrdb_official_ability_audit` |
| jrdb_analysis_parquet_shadow_issue.yml | `[JRDB_ANALYSIS_PARQUET_SHADOW]` | `legacy_jrdb_analysis_parquet_shadow` |
| jrdb_analysis_parquet_shadow_issue.yml | `[JRDB_ANALYSIS_V14_SHADOW]` | `legacy_jrdb_analysis_v14_shadow` |
| jrdb_analysis_parquet_shadow_issue.yml | `[RACENOTE_TREND_SMOKE]` | `legacy_racenote_trend_smoke` |
| jrdb_cha_duplicate_inspect_issue.yml | `[JRDB_CHA_DUP_INSPECT]` | `legacy_jrdb_cha_dup_inspect` |
| jrdb_daily_403_probe_issue.yml | `[JRDB_DAILY_403_PROBE]` | `legacy_jrdb_daily_403_probe` |
| jrdb_prerace_duplicate_inspect_issue.yml | `[JRDB_PRERACE_DUP_INSPECT]` | `legacy_jrdb_prerace_dup_inspect` |
| jrdb_ability_compare_issue.yml | `[JRDB_ABILITY_COMPARE]` | `legacy_jrdb_ability_compare` |
| jrdb_ukc_availability_probe_issue.yml | `[JRDB_UKC_AVAILABILITY_PROBE]` | `legacy_jrdb_ukc_availability_probe` |
| jrdb_debut_ability_snapshot_audit_issue.yml | `[JRDB_DEBUT_ABILITY_SNAPSHOT_AUDIT]` | `legacy_jrdb_debut_ability_snapshot_audit` |
| jrdb_post_race_parquet_refresh_issue.yml | `[JRDB_POST_RACE_PARQUET_REFRESH]` | `legacy_jrdb_post_race_parquet_refresh` |
| jrdb_debut_ability_coverage_issue.yml | `[JRDB_DEBUT_ABILITY_COVERAGE]` | `legacy_jrdb_debut_ability_coverage` |

### Local validation

- YAML parse (including full run-name expression), exact normalized comparison of 25 jobs / 266 original steps, 26 credential-bearing steps, no altered Secret bindings or permissions.
- Existing Router resolver offline: 78 title variants, all correct.
- Executable GitHub-script mock: 393 accepted/rejected cases, including forged dispatch actor, wrong target/owner/request ID, closed or changed Issue, wrong manual prefix. No external authentication performed.
- Registry: old 52 entries retained, 26 appended; 78 entries / 75 distinct target workflows. No router core change. Expected issue-event records: 22 (Router 1 + legacy 21), target repository_dispatch separate.
- Remaining after wave 2: 11 extra write-permission workflows, 10 special/one-off workflows. No legacy removal or production invocation.
- Actual Actions validation and measured fan-out recorded separately below after deployment. This wave does not claim real credential-consuming business runtime verification.

### Runtime evidence (wave 2)

- Deployment [94709d8](https://github.com/yukki0113/GPT/commit/94709d8090df6583437806dbb0ccaead0ab6e007), atomic 26-file change, all 26 exact readback verified.
- Push CI: [JRDB Analysis Parquet post-race tests 51709483573](https://github.com/yukki0113/GPT/actions/runs/51709483573) success; no invalid-workflow push records observed. It is a compile/regression-only workflow, no production publication.
- [Issue #2864](https://github.com/yukki0113/GPT/issues/2864) one synthetic RunPerf smoke request by owner, no duplicate or rerun. Exact title: 22 issue-event records (21 skipped, Router 1 success) vs wave 1 46 and baseline 83. Separate target repository_dispatch run.
- [Router 51709516921](https://github.com/yukki0113/GPT/actions/runs/51709516921) success, [Router RESULT](https://github.com/yukki0113/GPT/issues/2864#issuecomment-8053445278) accepted.
- [Target 51709621832](https://github.com/yukki0113/GPT/actions/runs/51709621832) success/attempt 1 at wave 2 head, [RunPerf RESULT](https://github.com/yukki0113/GPT/issues/2864#issuecomment-8053467871) PASS, Issue closed/completed automatically.
- 61/82 old direct workflows migrated, 21 remain. Issue-event fan-out reduction 61/83 (73.5%). Wave 2 representative routing/fan-out PASS. Existing regression suite PASS. New 24 credential-consuming business workflows and manual fallback were not executed live; their transport/guard behavior was locally tested with mock data and their unchanged bindings verified. No external authenticated requests, actual race-data acquisition or publication for test.
- Phase 3-A4 overall PARTIAL. Next wave: 11 extra-write-permission workflows, then 10 special or one-off workflows. Phase 3-A5 not started.

## Phase 3-A4-3 — Additional write-permission workflows (wave 3)

Baseline: `0569ba317e78e061721bb85a1833df6866486d40`. Migrate 11 workflow files / 11 existing prefixes / 11 jobs. No publication, settlement, Git update request, Pages redeploy, data acquisition, or one-off reproduction is intentionally executed as a test. Existing owner-only gates retained; previously prefix-only PWA data publish, Fact Lite publish, and BTDAY temp become owner-only. The repository policy's manual fallback requires an explicit existing open owner Issue and owner actor on main. This is a new owner-only recovery entry, not a second automatic trigger. Existing permission scopes, deployment environments, release and commit operations, job-level and workflow-level concurrency are unchanged; three previously unconstrained workflows gain per-Issue serialization. All steps, including unconditional/failure handlers, are gated by validated Issue identity. No new secret scope.

| Workflow | Prefix | Event |
|---|---|---|
| jrdb_newspaper_external_merge_issue.yml | `[JRDB_NEWSPAPER_EXTERNAL_MERGE_REQUEST]` | `legacy_jrdb_newspaper_external_merge_request` |
| racenote_btday_0042_0043_temp.yml | `[RACENOTE_DAILY_BTDAY0042_0043]` | `legacy_racenote_daily_btday0042_0043` |
| jrdb_newspaper_skeleton_publish_issue.yml | `[JRDB_NEWSPAPER_SKELETON_PUBLISH_REQUEST]` | `legacy_jrdb_newspaper_skeleton_publish_request` |
| racenote_v11p_repeat_settlement_issue.yml | `[RACENOTE_V11P_REPEAT_SETTLEMENT]` | `legacy_racenote_v11p_repeat_settlement` |
| jrdb_pwa_redeploy_issue.yml | `[JRDB_PWA_REDEPLOY]` | `legacy_jrdb_pwa_redeploy` |
| jrdb_pwa_publish_data.yml | `[JRDB_PWA_DATA_PUBLISH]` | `legacy_jrdb_pwa_data_publish` |
| jrdb_pwa_fact_lite_publish.yml | `[JRDB_PWA_FACT_LITE_PUBLISH]` | `legacy_jrdb_pwa_fact_lite_publish` |
| jrdb_momotaro_newspaper_publish_issue.yml | `[MOMOTARO_NEWSPAPER_PUBLISH_REQUEST]` | `legacy_momotaro_newspaper_publish_request` |
| jrdb_newspaper_kensho_merge_issue.yml | `[JRDB_NEWSPAPER_KENSHO_MERGE_REQUEST]` | `legacy_jrdb_newspaper_kensho_merge_request` |
| racenote_v11p_settlement_issue.yml | `[RACENOTE_V11P_SETTLEMENT]` | `legacy_racenote_v11p_settlement` |
| gpt_git_update_issue.yml | `[gpt-git-update]` | `legacy_gpt_git_update` |

### Local validation

- YAML parse, exact normalized comparison of all 117 existing steps in 11 jobs, permissions, environment, existing concurrency, business commands and secret references (one secret-bearing step). PASS.
- Actual existing Router resolver offline: 33 title variants; executable GitHub-script mock: 165 accepted/rejected cases (including actor and owner mismatch, target mismatch, closed/changed Issue, forged trigger). PASS. No live write operations in these tests.
- Registry: 78 entries retained, 11 appended, 89 prefixes / 86 distinct targets. Expected Issue records: 11 (Router 1 + 10 remaining legacy), separate repository_dispatch target. No Router core change.
- Before deployment: main matches baseline; returned in-progress and queued pages contained no affected workflow (one unrelated queued repository_dispatch run).
- Runtime evidence pending representative synthetic smoke only. All 11 write-capable business paths and manual fallback remain unverified in live execution. Phase 3-A4 remains PARTIAL; 10 special/one-off workflows remain. Phase 3-A5 not started.

### Runtime evidence (wave 3)

- Deployment [f821d6c](https://github.com/yukki0113/GPT/commit/f821d6c30276d650fb563a9a63cba027e07586f9), atomic 13-file change, exact readback for all 13 verified. Only intended workflow, registry and audit files changed, no business data or PWA source files.
- [Issue #2865](https://github.com/yukki0113/GPT/issues/2865) opened 11:35:30 JST by owner, exactly one synthetic request. 11 Issue-event runs matched exact title/head (10 skipped + Router 1 success); separate target repository_dispatch. Router [51710446852](https://github.com/yukki0113/GPT/actions/runs/51710446852) and [RESULT](https://github.com/yukki0113/GPT/issues/2865#issuecomment-8053596818), target [51710556507](https://github.com/yukki0113/GPT/actions/runs/51710556507) success/attempt 1, actor github-actions[bot], [RESULT](https://github.com/yukki0113/GPT/issues/2865#issuecomment-8053619370) PASS. Issue auto-closed/completed at 11:37:26 JST. No reruns or additional requests.
- Push CI [JRDB Analysis Parquet post-race tests 51710422085](https://github.com/yukki0113/GPT/actions/runs/51710422085) success. **Unintended side effect:** existing `jrdb_pwa_pages.yml` push-path filters include four of the migrated workflow paths. It triggered [JRDB PWA Pages 51710422076](https://github.com/yukki0113/GPT/actions/runs/51710422076); focused tests and Deploy to GitHub Pages step succeeded. No production request was intentionally issued, but actual Pages redeployment occurred. The migration itself did not change business data/PWA source; exact deployed content equivalence was not verified. Connector lacks cancel capability; browser session was logged out; user was notified while deployment was in progress. This is a pre-deployment push-trigger audit omission, not a clean no-publication validation. Do not rerun or roll back a successful deployment without separate authorization. For next wave, inspect all push/workflow_run paths and downstream effects before updating main.
- 72/82 direct workflows migrated (87.8%); 10 remain. Issue fan-out from 83 to 11 (86.7% reduction) measured; representative Router/RunPerf regression PASS. All 11 newly migrated business paths and manual fallback not live-executed. **Wave 3 routing/fan-out PASS; overall PARTIAL due to unintended Pages redeploy and unverified individual production runtime.** Phase 3-A4 continues with 10 special/one-off workflows; Phase 3-A5 not started.

## Phase 3-A4-4 — Special paths and retirement (wave 4)

Baseline `4701589c7b4de13ba1163b06228f54a2ba848ca3`. All remaining 10 direct Issue listeners reviewed. 7 migrated to Router (8 prefixes, 9 jobs); 1 retains existing manual trigger only; 2 archived byte-for-byte outside `.github/workflows` with no executable trigger. No code/data deletion or real operation run. No historical backfill, collection, prediction, publication, or bulk Issue edit is intentionally executed.

| Workflow | Disposition | Evidence |
|---|---|---|
| boatrace_pre_race_issue.yml | Router + owner fallback | reusable pre-race contract; Issue search returned no matches, not proof of disuse |
| boatrace_results_chat.yml | Router + owner fallback | [#1176](https://github.com/yukki0113/GPT/issues/1176) completed; reusable result reconciliation |
| eval_media_chat.yml | Router + owner fallback | [#19](https://github.com/yukki0113/GPT/issues/19) completed; reusable collector |
| keibailuka_historical_chat.yml | Router + owner fallback with explicit prefix choice | [#2753](https://github.com/yukki0113/GPT/issues/2753) completed; preserve both historical fetch and analysis ([#1267](https://github.com/yukki0113/GPT/issues/1267)) |
| racenote_gen0_3_realdata_prepare.yml | Router + preserve existing direct structured manual inputs | [#1597](https://github.com/yukki0113/GPT/issues/1597) completed; issue path keeps logical EVENT_NAME=issues for existing parser; issue comments/closure only on routed validated Issue |
| jrdb_historical_warehouse_family.yml | Router + preserve existing families manual input | [#1177](https://github.com/yukki0113/GPT/issues/1177) completed; retain frozen-inventory repair path, matrix and no Issue writes; add minimal issues:read for preflight |
| keirin_historical_10y_backfill_issue.yml | Router + owner fallback | [#1189](https://github.com/yukki0113/GPT/issues/1189) completed; retain repair capability; each matrix job and aggregate independently verifies the Issue; existing needs/always behavior preserved |
| jrdb_document_oneshot_20261015.yml | Existing manual trigger only; remove historical exact-title Issue event | [#2032](https://github.com/yukki0113/GPT/issues/2032) closed/not_planned; no new automatic route or expanded manual ability |
| racenote_btday_freeze_runner_temp.yml | Archive original, remove direct listener | [#1778](https://github.com/yukki0113/GPT/issues/1778) closed/not_planned; only echo ok (registration smoke), superseded by shared smoke |
| maintenance_reclassify_stale_issues_20260917.yml | Archive original, remove opened/edited listeners | [#1053](https://github.com/yukki0113/GPT/issues/1053) completed; hard-coded 2026-09-17 time window and bulk Issue state mutation; no new trigger |

Archives: `.gpt/retired-workflows/phase3a4/`; exactly same original blob; restoration requires deliberate new commit. Historical closed status is evidence only, not proof that all artifacts are still accessible. Individual workflow run-list endpoint returned connector HTTP 400; no inference of runtime history beyond cited Issue evidence. Existing manual-only doc job unchanged except removing Issue trigger and dead gate branch. Previously prefix-only routes now owner-only; previous direct manual input contracts (Gen0.3 and warehouse) are unchanged, so existing manual callers are unaffected. Three legacy status writers and the Gen0.3 input parser preserve logical issue-event semantics where applicable; actual Actions event is repository_dispatch or workflow_dispatch. Add per-Issue concurrency for these targets; for dual existing direct manual flows use run ID to retain independent manual operation. Strict request ID patterns match existing parsers; broad legacy pattern retains historical descriptive titles for other routes.

| Prefix | Target event |
|---|---|
| `[BOATRACE_PRE_RACE_REQUEST]` | `legacy_boatrace_pre_race_request` |
| `[RACENOTE_GEN03_PREPARE]` | `legacy_racenote_gen03_prepare` |
| `[JRDB_WAREHOUSE_FAMILY]` | `legacy_jrdb_warehouse_family` |
| `[EVAL_MEDIA_REQUEST]` | `legacy_eval_media_request` |
| `[BOATRACE_RESULTS_REQUEST]` | `legacy_boatrace_results_request` |
| `[KEIRIN_10Y_BACKFILL]` | `legacy_keirin_10y_backfill` |
| `[KEIBAILUKA_HISTORICAL_REQUEST]` | `legacy_keibailuka_historical_request` |
| `[KEIBAILUKA_ANALYSIS_REQUEST]` | `legacy_keibailuka_analysis_request` |

### Pre-deployment validation

- 316 YAML workflow trigger headers pinned to baseline (including complete longer common-reader trigger); parsed all, exactly 11 direct Issue listeners including Router; conservative push-path matching against every planned changed/deleted/added path found **zero** matches (including audit-only follow-up). Both workflow_run listeners inspected: neither subscribes to changed targets or Router/RunPerf smoke. No existing push/PR/Pages file changes planned. This avoids previous wave's Pages side effect; actual run verification still required.
- Existing business steps: 9 jobs / 95 steps exact normalized comparison; conditions and original manual inputs preserved as specified; one minimal issues:read permission addition to warehouse. Original two archives byte-equivalent. YAML PASS.
- Existing Router resolver offline: 24 valid title variants, 3 retired/manual-only prefixes not routed. Executable JS guards: 135 accepted/rejected cases, including owner, spoofed actor, closed/edited Issue, wrong source and target; real-data/credential-consuming paths not invoked. PASS.
- Registry: old 89 preserved, 8 added (97 prefixes / 93 distinct target workflows). No core Router changes. Head confirmed baseline; in_progress 0, waiting 0, queued one unrelated daily history workflow. No affected active jobs returned.
- Expected Issue-event records after deployment: exactly 1 (Router); separate target repository_dispatch run. 79 legacy workflows migrated, 3 legacy direct listeners retired or made manual-only; 82/82 direct listeners resolved. Runtime and actual push effects pending.

### Runtime evidence and Phase 3-A4 closure

- Deployment [0409468](https://github.com/yukki0113/GPT/commit/040946890d7545632ba02166d8fd6db4e0c4b89c); 12 files exact readback, two original paths no longer in workflow directory, 314 active workflow-definition paths vs 316 before. Comparison confirms both retired files renamed without byte changes.
- [Issue #2866](https://github.com/yukki0113/GPT/issues/2866), owner yukki0113, unique request opened 11:48:20 JST. Exact title/head verified. **One Issue-event run only**: [Router 51712068541](https://github.com/yukki0113/GPT/actions/runs/51712068541) success/attempt 1, [Router RESULT](https://github.com/yukki0113/GPT/issues/2866#issuecomment-8053864624) accepted. One separate [target 51712172505](https://github.com/yukki0113/GPT/actions/runs/51712172505) repository_dispatch, actor github-actions[bot], same head, success/attempt 1. [RunPerf RESULT](https://github.com/yukki0113/GPT/issues/2866#issuecomment-8053888564) PASS, Issue auto-closed/completed at 11:50:23 JST. No reruns or duplicate requests.
- Push and workflow_run records for deployment head: zero observed after smoke completion. No unintended Pages deployment or business data update observed for this wave. Prior wave 3 incident remains documented; it is not erased by this result.
- **Final measured Issue fan-out: 83 → 46 → 22 → 11 → 1** (82 fewer Issue-event records, 98.8% reduction; 82 → 0 skipped records). Target run remains separate, so the representative valid request now creates 2 total runs (Router + target), not one total. No claim of proportional time or billing savings.
- **Phase 3-A4 consolidation PASS / COMPLETE in scope:** 79 legacy direct listeners Router-migrated, 2 archived, 1 retained manual-only (82/82 resolved). Router is sole Issue-event workflow at audited head. 97 prefixes / 93 targets total in registry; new routes and individual live business runtimes remain locally verified only except representative synthetic smoke; previous incidental Pages deployment content equivalence remains unverified. No production work intentionally tested. Do not infer full production migration readiness from fan-out alone. Phase 3-A5 may start as a separate stage; no schedule or live acquisition enabled by this wave.
