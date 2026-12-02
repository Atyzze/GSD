# Build 929: one story on the Dex page, the clock in your time zone, and the ladder's marks from their own counts

**Type: a page and accounting build, on the operator's words of 2026-12-02 09:24 to 10:08.** Made on 928, with study
184's first bundle (08:21Z) and its dex (08:09Z). It changes what the Dex, Top, law and Home pages draw and how the
dex pass judges a zone verified by its print alone; it moves no frozen source and no reading, class, score, gate or
decision of any law. **It may be applied to study 184's folder while it runs**: nothing it changes decides work.

## Study 184 at its first bundle, a progress reading

By its criterion 184 reads 3 of 9 holding, 2 failing, 4 not yet, its zoning 7 of 24 zones dealt with (4 searched, 3
passed over) at 2.3 hours, about 8.3 hours left at its pace. Not judged: the zoning is not done.

* **P1 fails on its premise, not on a build.** 927 wrote that a dex written by 916 holds no readings to carry, so
  184 would run every law again. It does hold them (each law's conditions and fingerprint), and `register.mode_for`
  took dex 183 **as recorded**: 298 laws trusted, not run; 12 run again and confirmed chain by chain (11 the record
  read from one seed, and S183-C5-G382); 1 that cannot run here (S176-C15-G7, the Ollivier curvature 184's design
  leaves out). So 184 checks the build on 12 laws and on what its zone search runs again, not on 311.
* **Nothing run again differs.** The dex 184 wrote at 08:09Z counts 0 chains that differ from the record and 33
  zones verified to the bit by this folder's runs.
* **P3 fails**: 23 zones offered once the second size was read, 24 to 40 predicted, 208 laws parked. The band moves
  into the next study's criterion, never into 184's.
* P2 holds (114 of 114 read at 16,384), P4 holds (9 of 15 edges, 60%), P6 holds (no part failing); P5, P7 (92% so
  far), P8 (3.9% so far) and P9 wait for the zoning's end.

## What the operator saw, and why (all read from 927's code and 184's data)

1. **"40%" beside "the dex read in 99%"**: the header was time spent over spent and left, over the phases that had a
   pace; the zoning had none, so it was left out. The bar's labels were laws read over laws.
2. **"310 of 311"**: the 311th law, S182-C5-f4d2f36e, was being probed; it was confirmed at 06:10:13Z, 96 chains to
   the bit. Nothing was lost.
3. **"36 of 39 seeds", "about 8 min left", "12 seeds left priced from the record's own timings"**: the table counted
   the laws to run here (13), one of them the law that cannot run; its 3 seeds at 4 sizes were owed for ever and
   priced from the record, and still listed after the check ended.
4. **Read in is not verified.** As recorded is trusted; the pages said so in three ways that disagreed: the Dex page
   "0 to the bit, 2 within the probes' tolerances" (from `register.verified`), the Top page "22 zones verified here",
   the dex "33". For four zones the register said agree 0, differ 0 while the dex found 96 to 120 chains agreeing to
   the bit: `zone_search.advance` notes a recorded centre with `check=None`, by its print alone.
5. **Numbers that did not match**: each line counted for itself ("3 of 23", "1 of 21 searched", "2 mapped" laws
   beside "1 mapped" zone, "204 parked" and "202", "zone 22" its number among all candidate zones).
6. **"The second size"** is the class's second reading (scheme 916: a class is the words that hold at 4,096 and
   16,384), not the zoning; *Working now* named its runs "scouting" and "a step of the zone's search, read to N=4,096".
7. **The bar split by phases** sized each segment by its time with a floor of 10; a phase with no pace took the
   floor, then nine tenths. A phase appeared only once it began; the push was none.
8. **UTC**: `map.js` cut its own times in eight places, the law page in two; `system.js` had local time.
9. **Working now jumped**: no fixed layout, every panel's HTML replaced each update, rows ordered by progress.
10. **The ladder's cut and ▲**: *cut* counted laws with a seed ended on its budget; ▲ drew where the heaviest seed
    reached the size's limit. A cut seed stops before a chunk that would not fit, under its limit (S182-C5-f4d2f36e:
    about 320 G of 400 G and 1.29 T of 1.6 T, all three seeds), so it never had ▲. The 1.72 T at 4,096 is a longer
    chain of 38e37bb1 in campaign 5, which 184's design gives twice the budget (`longer_chain_budget_scale: 2.0`):
    1.72 T of its own 3.2 T. No seed of the bundle's 2,442 passed its own budget.

## What changed

* **The five phases** (`dex_groups.timeline`, `PHASES`, `phase_now`; `map.js`): read in, verify, class, zone, push, every
  one a row from the first minute with its own bar, share, count, time, what is left and when it ends; the header
  names the phase now and its own share ("phase 4 of 5: zone, 7 of 24"); no blended share, no segmented bar. The
  second size is the class's second step; the push counts the central laws the zoning put on the list.
* **One ledger** (`zoning.reading`): every law under one word summing to the dex's laws, every zone offered dealt
  with (searched or passed over) or left, the searching ones with their place among those offered. The Dex page's
  head, card and zoning line read it, laws and zones each said as such.
* **Read in and verified said apart**: the check card and the verify phase say how many are trusted as recorded and
  how many run here; a law the folder cannot run is named, never owed, never called unmatched; the seeds table names
  the laws it counts. `dex_check.read_behind` reads the chains behind a zone verified by its print alone, once its
  chains are here: to the bit where they agree, read otherwise where one differs.
* **Local time and a clock**: every time on the Dex, Top and law pages in the viewer's zone (`GSD_SYSTEM.clockLocal`;
  the UTC kept in titles); a clock beside *admin*, `YYYY-MM-DD HH:mm:ss`, the server's time on its last answer, every
  four seconds, amber after twelve. The header reads every four seconds, as it did only without the event stream.
* **Working now holds still**: fixed column widths, long cells cut with their words in the title, rows in the order
  of their names; the second size's runs in their own lane (`zone_live.CLASSING`).
* **The Top page**: the ten deepest laws are no longer drawn; "in the record" is "in the dex", on every page.
* **The ladder's marks from their own counts** (`kappa_seconds`, `study_scope`, `app.js`): ▲ where a seed was cut by
  its budget, ↑ where one passed its own budget; each seed read against its own budget, the budgets seen at a size
  kept. This is the first half of what the operator chose at 10:08 (option C): the budget set in advance for every
  seed and noted when passed; the second half, every first chunk priced before it starts on the push and the zone
  search, is 933's.
* The zone choice's words: "searched again from what the dex recorded" where they said "from nothing it recorded".

## What moves

* The Dex page's sync, the zones' head and the zoning line; the Top page loses a panel; times on three pages; the
  header gains a clock and polls every four seconds; the ladder's work column marks.
* `focus.json`'s register may change from "within the probes' tolerances" to "to the bit" (or "otherwise") for a
  zone the search verified, once the dex pass reads its chains: on 184 the four of 06:26Z to 06:41Z.
* The kappa scan's contract (`gsd-kappa-seconds-3`): its flag is read again from a campaign's first measurement.
* No frozen source, schema, engine, reading, class, score, gate or decision.

## What it does not do

* **It does not make verify a gate**: the zoning still begins when the check ends, as in 927; verify before zoning is
  931. **It does not price first chunks** on the push or the zone search (933), nor group the register by class (932),
  nor update pages in place (930: this build still replaces each panel's HTML, at a steady layout).
* The law page still reads only this folder's database, so a law never run here shows no reading (930).

## For the operator

Apply it to study 184's folder if you want its pages now; nothing it changes decides work.

## Acceptance, line by line

| what | where it is held |
|---|---|
| five phases from the first minute, each its own share; the class's two steps; the push beside the zoning | `tests/unit/test_the_check_s_time_left_is_priced_from_the_record_and_the_phases_share_one_timeline.py` |
| a law the folder cannot run is never owed; the timeline's keys | `tests/integration/test_study_184_zones_to_its_end_and_takes_nothing_after_its_last_zone_postgres.py` |
| a zone verified by its print is read again by its chains: to the bit, otherwise, or left | `tests/unit/test_a_zone_verified_by_its_print_is_read_again_by_its_chains.py` |
| the 16,384 runs named as the class's | the same file |
| a seed past its own budget counted, one cut under it not | `tests/unit/test_the_ladder_s_work_is_a_spread_of_the_seeds_work.py` |
| the Dex page's rows, ledger lines, local times, ▲ and ↑, the Top page without the ten deepest | `tests/ui/dashboard_smoke.js` (its zone pinned to Europe/Amsterdam) |
| the law page's times in local time | `tests/ui/candidate_smoke.js` |
| the full lane green | the Verification below |

## Verification

4515 passed, 41 skipped in 1251.40s (3 lanes at once)
