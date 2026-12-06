# M1-U5 / Gen14 derived-index regeneration / pending-4 reinvestigation — handoff completion audit — 2026-12-07 JST

Status: handoff steps 1-4 executed on Muse side. Production remains **Gen14** (no card changes, no generation advance). Governing M1-U v1.1. Aggregates only; no private card text, inventory or deck data in this document.

## Step 1 — canonical re-verification (PASS)
- GitHub `main` HEAD at verification: `f558c36b2c251b9717bbccd0f0784855eaa827a0`. The `master-duel/` path's latest commit is still the U4 audit commit `ce3f12129a72886ecde5af1812210ef7e5c42a7c` (implementation `d7f22b4b7240c5d7f878d49858366cc54fcbe72a`).
- Drive `MD_CURRENT_HEAD.json` re-fetched first, then its referenced ZIP and SQLite: generation **14**, snapshot `md-prod-014-ur8-inventory-20261203`, schema v4, ZIP SHA-256 `80f5520473bd5e922ce21052568ccee72f69497a089ba68125e3021e2b199491`, SQLite SHA-256 `d4c803183574343971fc3a8b1d682b3db0c7bd987b20bd44150a8312e05802d8`, integrity/FK PASS, cards/texts **13,982**, EX material rows 2,135, inventory **301 types**, banlist entries 215, decks 0. All values equal the 2026-12-07 handover record; the DB folder listing shows no newer generation.
- Gen13 vs Gen14 full-table comparison re-run independently: only `inventory` / `inventory_batches` / `inventory_history` differ; the other 14 tables are identical.

## Step 2 — Gen14 derived indexes, formally regenerated (PASS)
- M4 / M5-A / M5-B were rebuilt from the Gen14 production SQLite with new source pins (never a SHA rewrite of the Gen13 files). New M5-A seed preserves the Gen13 seed's `as_of` and payload, changing only the two source pins.
- Counts reproduce the U4 audit exactly — M4: 13,982 cards / 12,904 tagged / 76,220 facets. M5-A: 3 themes / 150 relations / 3 engines. M5-B: 587 name groups / 2,290 property-support rows / 6,764 members / 7,888 refs — and every derived table's ordered logical dump hash is identical between the Gen13 and Gen14 indexes (metadata pins excepted).
- New index SQLite SHA-256: M4 `8ff5be8b3ca0a394dc0a4a77865f70442e72a9c8ec3ee152d36fb8827963b35e`, M5-A `655d92dba3cecff1d22061aa455440bcb2fb8a1bd0535c9cad6d2d9f49dd1074`, M5-B `1cfaebc9926495bc7ba4df77e49b6d28154df46cdc4750de10026bdf387c7ad7`. Private assets, seed and registry were saved to the canonical Drive DB folder and independently re-fetched with matching ZIP SHA-256.
- Method note: repository code fetched in this environment was flagged by an execution-risk check and was **not executed**. The builders were re-implemented equivalently from the published schemas/logic, and equivalence was proven by the table-by-table logical identity above. The 34 U4 cards were re-verified by an equivalent direct production search (34/34, N7/R6/SR12/UR9, MAIN 28 / EXTRA 6) rather than by running `engine_m6/discovery.py`. M5-C bundle and the 15-engine expansion remain `STALE_HISTORICAL`, not rebound.

## Step 3 — M1-U5 reconciliation (PARTIAL PASS, no production change)
- Regulation: the accepted regulation JSON's 8 dated changes (2026-11-24 ×2, 2026-12-04 ×6) all match the yaml-yugi limit-regulation Master Duel current vector dated 2026-12-04. No newer vector existed at fetch time.
- Registered 34: 34/34 present in Gen14 with U4-identical rarities and sections; the Game8 Trinity pack rarity list showed no contradiction for name-matchable new cards. A full automated per-card comparison against a newer MD aggregate JSON was not possible (Drive source still holds only the 2026-11-09 aggregate; yaml-yugi per-card files are password-addressed and the U2 batch does not record passwords for these 34). Nothing was deleted or changed on absence of evidence.
- Observed, **not** registered: a new Selection Pack "Chaotic Horizon" was added in-game on 2026-12-04 — a post-Gen14 implementation event requiring a fresh M1-U run under a separate instruction. A social-media capture of a game notice about limit regulation applying to newly added cards (effective 12/04) was also observed and left unverified.

## Step 4 — pending 4 reinvestigation (0 added, 4 remain pending)
- Current yaml-yugi master per-card files (fetched 2026-12-07) still carry `text.ja = null` for all four CIDs, while Japanese names, basic attributes and `master_duel_rarity` (SR/UR/R/R) match the U2 records. Wiki Japanese texts for three of them are explicitly labelled translations of the English text and were not used.
- `konami:23419` (Odd-Eyes Override Dragon): a KONAMI official press release for the 2026-11-24 update did publish a Japanese rendering of the material/effects. Registration is nevertheless blocked because U3 `apply.validate()` requires every identity/attributes/ja_text source to be classed `OCG_SHARED`; reclassifying press text would falsify provenance. Resolution requires a user-approved design amendment (a source class for official MD press text) or the Japanese text reaching yaml-yugi / the OCG database.
- The other three remain `MISSING_JAPANESE_EFFECT`. No text was fabricated or translated in. With zero substantive card changes, the production generation was not advanced, per U4 rules.

## Not done / blockers
- New M1-U run for the 2026-12-04 "Chaotic Horizon" event (out of scope for this handoff completion).
- Source-class design amendment decision for `konami:23419`.
- Full-deck M6 build on Gen14 (M5-C still STALE; no gate was bypassed).
