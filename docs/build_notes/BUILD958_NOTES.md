# Build 958: the handover, 186 read with the dex it read in, the proposer's count off Home

**Type: the handover** (the operator, 2026-12-04 21:46: "plan the coming 8 builds from here [...] so that the next
agent can do all the remaining work when given just the archive"), with their three points of 21:41 and dex 185.
Made on 957. No frozen source is touched, no decision rule moves, the schema is the same, and no output of a law
moves (`tools/outputs_of_a_law.py --against` 957's record: 0 changed). `tests/fixtures/committed_readings.json` does
not move. The plan for 959 to 966 is `docs/agent/NEXT_BUILD.md`.

## The operator's points of 21:41

1. **"320 proposal opportunities"** was the count of rows of `proposal_exposures` in the campaign: every law the
   blind proposer drew into a pool, chosen or not (`research/search_measure.py`, a measure of where the search
   looked). Nothing on the page used it. It is gone from Home's landscape header; the API still carries the count,
   for 963 to take out with its readers.
2. **No 3D law in the Einstein band, only 1D and 2D.** The 5th band asks all four probes to read at two sizes from
   4,096 and settle, and the Einstein relation to hold at both. On a 3D lattice d_B and d_w do not read at 4,096 (a
   graph of 4,096 nodes is 10 to 16 sites across, half its nodes within 7 to 10 steps): they first read at 16,384,
   so a 3D law's first pair with all four is 16,384 and 65,536, and none of 186's has run past 16,384. On 186's
   bundle of 17:24Z the five bcc lattices laws leave alone (S186-C5-G16, G118, G121, G142, G172) and the fcc start
   of S186-C5-G13 read d_s and d_V from 4,096 (2.9 to 3.1) and d_B and d_w only at 16,384 (G16: 2.86 and 1.94): 4
   of 15 points, the 2-probe band. The 2D point there, S186-C5-G217, is a triangular lattice the law leaves alone,
   all four read from 4,096 (half its nodes within 26 steps). The calibration table says the same: the exact bcc and
   fcc lattices hold d_B and d_w from 16,384, the cubic one d_w (`score_known_answers_criterion_3.json`). The band's
   mouse-over now says it. To see one: S186-C5-G16 pushed to 65,536 from its page.
3. **Bundle and dex first, then the presses.** 186's own plan is done (the verify, the class, 33 zones dealt with,
   the push); what still runs, the blind draw, is what its criterion leaves open. The ladder and ring and the
   recompute add runs a proof reading must not hold, and that dex is the record 187 reads in.

## 186 read with the dex it read in

The dex 185 sent is the one 186 read in, `dex_185_2026-12-04T07-55-10Z` (185's folder, 2026-12-04 07:55Z: 335 laws,
138 zones, its `dex.json` sha256 e167a717d2b53aa3...; 186's `focus.json` register names it), not the record's of the
3rd at 14:46Z that the criterion names (315 laws, 128 zones, 8b568d4a...). On 186's bundle of 17:24Z and dex of
10:00Z, against 185's bundle and it (`tools/study_compare.py`, `gsd-study-compare-5`):

- P1 holds: 27,148 of 27,148 chains under the same execution to the bit, 11,192 more under one recorded otherwise.
- **P2 fails as written, every difference caused**: 2,371 of 2,520 starts' numbers at 4,096 the same, 1,366 of
  1,366 rung readings on the very same chains; the 149 apart are 86 starts of 14 laws read here on shorter chains
  than the record, 8 of 1 law whose dex 185 number is one seed's (no spread), 55 of 7 laws dex 185 holds from
  another study's run (176, 181, 182), and 0 otherwise.
- P3 fails on 8 laws, all read on shorter chains (107 laws so read), as at 955.
- P4 holds: 294 of 295, the one decided by 185 under 942's price. P5 holds: 14 of 14 centres, 58 edges, 0 further.

13 of the 14 shorter-chain laws can be run again from dex 185 by the rehearsal: 143 runs, 2,413 s as recorded,
eleven of them the record's 128-sweep chain at 4,096. That run is 959's, on the last bundle.

## What changed

1. **Home**: the proposer's count left the landscape's header; the 5th band's mouse-over says why a 3D law needs
   65,536 (`app.js`).
2. **The comparison** (`research/study_compare.py`, `gsd-study-compare-5`): each start apart at 4,096 is given the
   first cause it has (read here on shorter chains than the record, the old dex's number one seed's, the old dex
   holding the law from another study's run, otherwise) and every law of each cause is named (`laws_by_cause`); the
   verdict stays the criterion's. P5 is read on the zones the new bundle's focus mapped, each against 185's own
   mapped zone of its class and terms, else dex 185's (`mapped`, `zones_read`): read against dex 185's zones first,
   32 of 71 edges were "further than a step", because a dex's mapped zone carries the edges of the study that first
   mapped it (178 to 184), not 185's.
3. **The rehearsal runs named laws** (`tools/proof_rehearsal.py --law <id>`, repeatable; `named_of`), saying which
   it cannot run from the dex.
4. **The handover**: `docs/agent/ZONE_MAP.md` leaves the read-first set (it held 119,380 of 120,000 bytes); the plan
   for 959 to 966 in `docs/agent/NEXT_BUILD.md`; the handoff, the operator's page, the operations and tools pages.

## Tests

`tests/unit/test_study_186_s_final_reading_names_each_cause.py` (each cause, the zones read against the old study's
own first, the named rehearsal), the landscape's smoke case (no count of draws, the 5th band's reason), and
`tests/ui/hero_check.js`'s header.

## For the operator

- **In 186's folder, now**: the study bundle and the dex first; then "run the ladder and ring beside the read-in",
  then "recompute them on the push list"; leave it running. Keep that dex: it is 187's record.
- **958 changes nothing 186 runs**: put it in when convenient (Home's header loses the count).
- **For the next session**: this archive, that bundle and dex, 185's bundle of the 3rd and dex 185 of the 4th
  07:55Z; once both presses are done, a dex and a bundle again.

## Verification

4685 passed, 41 skipped in 1453.43s (3 lanes at once)
