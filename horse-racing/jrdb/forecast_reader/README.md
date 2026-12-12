# Forecast Reader

The CLI supports deterministic plan/run execution and emits PASS, PARTIAL,
NEED_INPUT or BLOCKED according to verified source coverage. The Kyoto 菊花賞 2026 case has passed real-data acceptance through an immutable
pre-race Analysis manifest and accepted Warehouse conditions; see the report.

```
python horse-racing/jrdb/forecast_reader/forecast_reader_runner.py --request request.json --plan --output-dir OUTPUT
python horse-racing/jrdb/forecast_reader/forecast_reader_runner.py --request request.json --run --inputs inputs.json --output-dir OUTPUT
```

The request uses `forecast-reader-request.v1`, protocol `human_statistics_v1`,
10 history years, pre_race/historical_backtest, target date/venue/race_no,
timezone-aware as_of, and detail.previous_runs=1.

Input manifest `sources` maps `jrdb.paci.daily` and `jrdb.analysis.current` to
local path, sha256, size_bytes; PACI also requires snapshot_at. Acquire through
native Drive using the registered folder and exact expected filename. A keyword
search returning zero results is not evidence that data is absent. Follow
`tools/data-storage/docs/DYNAMIC_DRIVE_MANIFEST_RUNBOOK.md` for before/after
metadata and SHA pinning. Post-race current archives do not prove as-of provenance.

Sampling consumes verified normalized conditions only; it does not infer JRDB
codes. The configured S0-S5 policy targets ten **races**, allows multiple races
per year, stops at 10 or after S5, and keeps venue, surface, distance, course
and class code fixed. At S4 only, the class grade suffix may cross between
`5` (special race) and the empty suffix (plain race) within the same class
code; graded/listed suffixes are never crossed. S5 is the former ±42-day S4
and does not inherit the S4-only suffix relaxation. No web enrichment or
automatic distance-band expansion.
Previous runs use the common Parser and only KYI-linked ZED records before the
target date. No forecast marks or wagers are produced.

Tests: `python -m pytest horse-racing/jrdb/forecast_reader/tests -q`.

## Integrated execution

The CLI now connects verified sources through BAC resolution, historical sampling,
ten-axis aggregation, KYI→ZED (or declared immutable Raw SED archives), descriptive
runner comparisons, contract validation and atomic bundle publication. Normalized
fixture/export history is accepted as `jrdb.history.normalized` (forecast-history.v1).
Canonical Analysis archives are unpacked with the common helper and only the
manifest-declared prior-year partitions are hashed and queried with data_storage.
They require a verified `jrdb.historical_conditions` export (forecast-conditions.v1,
races array) to supply unavailable eligibility, class and weight conditions.
Absent coverage returns NEED_INPUT/UNKNOWN_CONDITION. Do not infer those fields
from grade alone. See the evidence contract for source metadata fields.

**ChatGPT-side wheel-first:** On a new Python 3.13 Linux x86_64 sandbox, inspect the current GitHub `main` runtime registry and Phase 2 runbook. Reuse a matching venv that passes `data_storage check-deps`; otherwise fetch the exact SHA-pinned **private Drive** three-wheel bundle through the native connector and run the canonical offline bootstrap in a new isolated venv. Verify archive/wheel SHAs, `check-deps`, immutable historical input provenance and all four output JSON files. Never substitute an unreviewed wheel or silently use DuckDB 1.1.3. A successful installation is distinct from Reader PASS/PARTIAL; the known technical PARTIAL for the Kyoto 11R 8/10 sampling case is tracked separately in Issue #2714.

On an unsupported runtime or inaccessible approved bundle, try the regular pinned requirements repair once. When blocked by managed-runtime network policy, the existing `DATA_STORAGE_FALLBACK` remains available **only** with reproducible permitted inputs. Its repository entrypoint is `horse-racing/jrdb/forecast_reader/forecast_reader_runner.py` with argv for request, inputs and output-dir. Inspect the Actions audit and all four JSONs. Never publish proprietary JRDB input in a public Issue/artifact; the live Actions fallback is not claimed to have been rerun for this Reader. See `tools/data-storage/docs/JRDB_CHATGPT_OFFLINE_RUNTIME_PHASE2_20261123.md` and root Git operation policy C-1.

### Immutable historical-generation route

`jrdb.analysis.current` may point to a previously published `jrdb_analysis`
manifest JSON, not only the mutable current archive. Stage its exact relative
asset paths below the manifest directory; the reader validates every historical
partition SHA/size/row count/year. Its native observation must bind the old
manifest, rather than assigning a pre-race timestamp to a newer current archive.

`jrdb.historical_conditions` can now point directly to the accepted final
Historical Warehouse manifest. Supply `asset_paths` mapping its relative asset
paths to local, connector-materialized files. Required ten-year BAC assets are
checked against that manifest. Declared SED assets may supply missing BAC race
conditions using only the shared parser's condition fields; contradictions between
horse rows fail closed. No new Raw byte parser or external client is introduced.

**Weight axes (reader 1.1.0):** the trend axes also include `carried_weight`
(斤量; one band per 0.5 kg value, `52.0以下` … `60.0`, `60.0超`) and `body_weight`
(馬体重; 10 kg bands, `400未満` … `550以上`). Analysis Lite carries neither field,
so both are joined from the same manifest-verified SED assets declared in
`asset_paths` (only key and weight columns are projected from SED; finish,
popularity and payouts are never read from SED here). The SED blood registration
number must agree with the Analysis horse_id. Undeclared SED assets leave the
weight fields absent: the axes report explicit missing counts and the bundle is
PARTIAL, never silently zero-filled. Target runners are matched on carried weight
from pre-race PACI KYI; a target runner's race-day body weight is unknowable
pre-race, so its body-weight comparison is always `unknown` with reason
`race_day_body_weight_unavailable_pre_race`. Evidence schema stays
`forecast-evidence.v1` (additive axes); the bundle manifest records
`reader_version: 1.2.0`.

The real Kyoto 菊花賞 2026 case reached CLI PASS using the 2026-10-18 Analysis
manifest and accepted BAC/SED assets. See final acceptance in IMPLEMENTATION_REPORT.
The older live NEED_INPUT notes in this README describe the initial current-only
route, not the reconstructed immutable-generation route.


## Operational acceptance for explicitly missing JRDB records

The Reader's technical `status` remains **PASS** or **PARTIAL** according to the
canonical evidence contract. Never rewrite a PARTIAL result to PASS. For a
user-approved missing-data policy, call `operational_acceptance.assess(evidence,
source_audit)` on the **validated, published evidence JSONs**.

- `ACCEPTED`: strict Reader PASS and all operational safeguards pass.
- `ACCEPTED_WITH_MISSING`: strict Reader PARTIAL, but sample years, target
  runner joins, sampling gate A, JRDB source provenance, and target-result
  exclusion pass. Preserve exact valid/missing axis counts and missing previous
  joins. Calculate statistical groups using only usable rows; never manufacture
  the missing observation.
- `REJECTED`: source/contract issues, incomplete target runner data, missing
  statistical years, unverified sampling, forbidden target results, or a Reader
  status other than PASS/PARTIAL.

**No Web search or external enrichment is an alternative data source.** Allowed
inputs are the verified JRDB PACI/Analysis/Warehouse records. The evaluator
does not query/download any input and never changes the canonical Evidence Bundle.

2026-10-31 Kyoto11R ファンタジーS acceptance observation:
historical S0 7 Kyoto races / 94 starts; 93 previous-run joins with 1 missing,
target 11/11 previous-run joins, 8 axes measured, Reader technical
`PARTIAL`. This is an example of `ACCEPTED_WITH_MISSING` when the full
audited source and result contracts pass; it is **not** a Reader PASS.

## S0-S5 sampling operation (revised 2026-12-12)

Historical population is the previous ten calendar years. Select up to **10 races**
(not ten years and not ten horses) in priority order, without duplicate race keys:

| Stage | Seasonal window | Matching requirements |
| --- | --- | --- |
| S0 | Any date | Same normalized name and all seven conditions |
| S1 | ±21 days | Name unrestricted; all seven conditions |
| S2 | ±21 days | As S1, but weight_rule may differ |
| S3 | ±21 days | As S2, but eligibility may also differ |
| S4 | ±21 days | As S3, and within the same class code the grade suffix may differ only between `5` (special) and empty (plain) |
| S5 | ±42 days | Revisit the former S4 scope (S1→S3 matching tiers, without the S4-only special/plain suffix relaxation) in order of fewer condition mismatches, then closest seasonal date |

The seven conditions are venue, surface, distance, race_class, eligibility,
course and weight_rule. **venue, surface, distance, the class code within
race_class, and course never change.** Only the special/plain grade suffix
exception at S4 can cross `5` and the empty suffix inside that same code.
For sampling comparisons, ordinary Open and Listed open-class identities
`OP:5`, `OP:6` and `OP:L` are treated as the **same open class**. This is
a class-equivalence normalization, **not a relaxed sampling condition**:
it applies at S0 through S5 and does not merge G1/G2/G3, three-win,
or unknown classes. The original `race_class` value is preserved in
condition records and candidate audit (`class_identity`), with
`class_equivalence_applied` identifying a cross-code match. The separate
eligibility and weight_rule fields still obey their original stage-specific
matching rules; venue/surface/distance/course remain strict.
 Unknown condition values cannot qualify for relaxation. There is no
±70-day search, no more-than-42-day widening, no automatic distance-band
extension, and no fallback to website data. Multiple races from one year may
qualify. Each stage records the candidate decisions, selected keys, added_count,
 and cumulative_count. The output also provides target_races,
total_selected, and sample_shortfall. A sample shortage after S5 is reported,
not silently treated as ten. Exact and supplemental trends remain separate.

For operational acceptance, never equate sample_shortfall with unknown data.
An S0+S1+S2+S3+S4+S5 pool smaller than ten is an explicit sampling limitation;
existing PASS/PARTIAL source-integrity gates still apply.


### Confirm-before-forecast operating rule (revised 2026-11-13)

Sampling and forecasting are separate processing steps, but **a user approval
pause is necessary only when the selected sample contains 0–5 races** after
S0–S5 (inclusive). The configured threshold is
`forecast_confirmation_max_samples: 5` in `config/sampling_rules_v1.json`.
The pure helper `sampling.needs_forecast_confirmation(selection, rules)` evaluates
this threshold against `total_selected`.

| Verified race count after S5 | User-facing action |
| --- | --- |
| 0–5 | Report the selected identities, counts, shortfall and limitations; pause for explicit approval before any forecast. Zero races cannot support a data-based forecast even with approval. |
| 6–9 | Report the selected identities, S0–S5 breakdown and shortfall, **then proceed directly to ten-axis analysis and forecast without asking approval**. |
| 10 | Proceed directly to forecast; report the ten selected races. |

After S0–S5 collection, disclose the exact race count, stage contributions,
selected race identities, and shortfall against ten. **Ten races remains the
sampling target, not the confirmation threshold.** S5 is the final boundary:
never widen dates beyond ±42 days, automatically expand distance bands, or
weaken venue/surface/distance/course/class to fill a quota. Preserve all
verified source, pre-race leakage, contract, operational-acceptance, and
missing-axis safeguards. Never report a missing sample as fabricated data,
or rewrite technical PASS/PARTIAL status due to user approval.

Examples: a seven-race Kyoto デイリー杯2歳S and a nine-race Kyoto
Halloween Stakes proceed automatically after the sample inventory; a five-race
sample requires confirmation before prediction.
