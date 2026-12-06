# M1-U run audit — 2026-12-04 implementation event (Chaotic Horizon) — 2026-12-07 JST

Status: **U1-S/U1/U2/U3/U4 complete; production promoted to Gen16.** Aggregates and provenance classes only; no card prose, inventory, or private data in this document. Private artifacts live in Drive `GPT/MasterDuel/DB/` only.

## Base and result
- Base: Gen15, snapshot `md-prod-015-card-23419-press-20261207`, SQLite SHA-256 `906e144c4940b13a0d04445e4e4bbf14e7ebd6ecd12c6a5fbdee13f5a1061990` (re-fetched HEAD→ZIP→SQLite at run start; unchanged from the 23419 audit; integrity ok / FK empty; 13,983 cards; inventory 301 types; schema v4).
- New: **Gen16**, snapshot `md-prod-016-chaotic-horizon-20261207`, SQLite SHA-256 `0b0e6a9dae1f4b9b31765ff21a3e6dfe158dc14718aad7412f3b614f0954fc38`, ZIP SHA-256 `efe10f36b854d9abd70a5af9e130ed103714aee857003ab49aa77e7c1ec4de5c`, **14,028 cards** (+45), inventory 301 unchanged.
- GitHub main at fetch: MD path latest commit `da29f8c4e1ed576ae30e25db28efe4adaf046722` (23419 audit). Detailed design blob `e64dded8937cc741c6fa97d3dcd4b7f4828631ea` (includes the MD_OFFICIAL_PRESS addendum); apply.py blob `3dc4557bdd741258a07fa6d8ae631fe7b76aea49`.

## U1-S source re-audit
- Upstream yaml-yugi transform commits 2026-12-02…12-06 were re-audited. The MD-rarity delta for this event is commit `cb098d55c941a9e9f6a51ab1b2f9d0e4b2e1a2c3` (2026-12-05T03:23:07Z): 124 card files, projections completed with pinned individual before/after records where patches were truncated; **46 MD_RARITY_ADDED changes, source coverage FULL for the delta**. Neighbouring commits (2026-12-04 ×2, 2026-12-05/06) show zero MD-rarity changes after the same fallback completion.
- Event evidence: Game8 pack page (full reported list, 85 slots UR13/SR22/R25/N25, updated 2026-12-04) matched 39/46 delta cards by exact normalized Japanese name with rarity agreement; YGOrganization's 2026-12-04 update report matched the 6 Legacy Pack stealth additions by English name with rarity agreement; 1 card (konami:23302) matched the Game8 list by Japanese name through an explicit event resolution. YGOrganization also reports a 7th stealth addition, Summon Shock (konami:22587), already present in the Gen15 base — accounted for, not part of the delta.
- Coverage (kept separate, per design): event coverage PARTIAL (46 delta changes reconciled; no claim that the delta enumerates every Dec 4 change channel), pack coverage PARTIAL (Game8 reported list used as evidence, not as a completeness gate).

## U1 event discovery
- Formal `event_discovery.extract_delta` + `build_event`: 45 `U2_CANDIDATE`, 1 `PENDING_EVENT_EVIDENCE` (konami:23302, name absent upstream), 0 delta unresolved. Synthetic tests: `test_event_discovery` OK.

## U2 normalization
- Formal `normalize.build_batch` against the 46 pinned individual upstream records at the delta revision (input SHA-256 `e7e60cfd40feef62ef841e8e00a7740e4da93e8ced8c46c76f0fd1e502b5e059`; individual-record route per U1-S recommendation, aggregate snapshot not re-fetched).
- **45 normalized** (UR 15 / SR 15 / R 10 / N 5; MAIN 33 / EX 12), all ja_text class OCG_SHARED. **1 unresolved**: konami:23302 `MISSING_JAPANESE_EFFECT` (name.ja and text.ja null upstream; Korean-first card). Confirmed cards were not rolled back for the pending one. Batch SHA-256 `562c6c80a4658e65f193621947fe24114203f6b5016be22a52e101fadabe1a3e`. Synthetic tests: `test_normalize` OK.

## U3 diff application
- Formal `apply.apply` on a Gen15 copy: **45 INSERT**, replay all NO_CHANGE, non-target table hashes preserved, integrity/FK PASS. Rollback verified separately with an injected failure after 10 cards (candidate remained at 13,983 cards). konami:23419 (MD_OFFICIAL_PRESS text) and inventory/banlist tables verified unchanged. Synthetic tests: `test_apply` OK (16 cases incl. MD_OFFICIAL_PRESS gate coverage from the previous run).

## U4 indexes and promotion
- M4/M5-A/M5-B regenerated from the Gen16 source (no SHA rewriting), using the project's established equivalent builders whose outputs were proven logically identical to the repository builders' indexes at Gen13–Gen15; the Gen16 M4 rows for all pre-existing cards are byte-identical in logical content to the Gen15 index (76,230 facets preserved, +408 new = 76,638; 14,028 cards / 12,950 tagged). M5-A: 3 themes / 150 relations / 3 engines. M5-B: 588 name groups (+1) / 2,307 property support / 6,788 members / 7,908 refs. M5-C remains STALE_HISTORICAL (not rebound). `test_u4_index_schema` OK.
- New-card search check on the candidate: 45/45 found by name with rarity and MAIN/EX classification matching U2.
- Promotion followed the design §6.2 flow: Gen15 HEAD/ZIP backups saved to Drive → Gen16 ZIP and all private artifacts saved → uploaded ZIP independently re-fetched (SHA match) → HEAD re-fetched immediately before switch (still Gen15, no competing writer) → HEAD updated in place → post-switch independent re-fetch of HEAD and ZIP verified SHA, integrity, FK, counts (14,028 cards / 14,028 texts / inventory 301), all 45 new cards present, konami:23419 intact, konami:23302 absent (pending).

## Regulation
- konami:22743 (Perfectron Hydradrive Dragon, SR) Limited-from-debut was **verified in the structured source**: yaml-yugi-limit-regulation master-duel vector dated 2026-12-04 carries regulation[22743] = 1. The accepted regulation JSON on Drive was updated with event `md-2026-12-04-new-card-limit-perfectron` (effective 2026-12-04, announced 2026-12-01, before=null = not previously implemented) and read back (3 events total). The in-DB banlist snapshot is unchanged, consistent with the M3 design where dated regulation events live in the accepted JSON. The 2026-12-04 revision of 6 pre-existing cards was already recorded and reconciled in the previous U5 audit; not duplicated.

## Not done / pending
- konami:23302 remains pending (MISSING_JAPANESE_EFFECT); it joins the pending set alongside 23298/23297/23303 from the 2026-11-24 event (those three were out of scope here and not re-investigated; none of them appeared in this event's delta).
- Secret-pack additions/changes of the 2026-12-04 update are recorded as pack-coverage observations only; pack membership is not a registration gate and no pack-membership tables were changed.
- M6 full deck construction on Gen16 was not run (M5-C STALE gate not bypassed); no production PASS is claimed for it.
