# Build 1042: the register whole, and study 191 read for the last time

**Type: the dex's register and the Dex page's merge** (the operator, 2026-12-10 21:16, with dex
`dex_191_2026-12-10T20-07-57Z`: "does it fully validate? and if so, lets start compressing the classes/laws as much as
possible"; 21:40, with the final bundle: "now its time to say goodbye to study 191"; 22:17: "I mainly want to make
sure that we didnt lose any of the candidates so we finally have a reliable registr for all our findings"; 23:06:
"keep going until the handover build please, and yes, leave out the packing probe"). Made on 1041. No engine, no
schema, no frozen source, no decision rule and no output of a law moves. The road from here: `docs/agent/PLAN_1042.md`.

## Dex 191 validates

Read here on 1041 from the dex alone (`D.files`, `dex3.checked`, `zone_bench`, `proof_rehearsal.run_job`):

- **Intact**: the manifest's root, every table's sha256 and the calibration table it carries; the science
  `f5c045e1...` is this tree's.
- **Every law kept**: 524 laws, all 106 of dex 190, 375 of dex 187's 376 and 43 found by 191; the one left,
  S176-C15-G7, held back (its term `ollivier_curvature` is outside 191's design: it never ran there). 0 runs differ
  from their record; every one of 73,088 chain rows carries a verdict; no two of its 56 classes share their words.
- **Runs again to the bit**: 608 jobs (4,805 chains) of 69 laws, a law of every class, eight not classed and six of
  dex 190's, at N=64, 256 and 1,024: 607 to the bit (23 of them seeds continued from their saved state, run on their
  branch); the other is a chain its work budget cut inside a sweep, which a run on its branch cannot stop at the same
  move. 232 of 234 readings recomputed to every digit, the other two apart in `effective_samples` alone, on empty
  graphs.
- **Every class word on chains that passed their own tests**: 4,458 of the 285 classed laws' start words at 4,096 and
  16,384; the one more is an fcc start never run, its chain from empty at the degree cap ("full").

## Study 191 at its end

Its final bundle `study_191_2026-12-10T20-25-03Z` (`tools/study_191_reading.py`): M2 fails on its words (as at
1026); M6 fails, its last hour holding the operator's stop from 19:10 to 20:00Z (the fleet ran on either side); M1
is not read (the dexes went into the folder, not through an upload), M3 to M5 need dexes 187 and 190 beside it. The
heal at its last write: 1,112 seeds verified, 1,502 healed, 615 refused, 4,266 unread, none apart; 30
zero-temperature seeds ran longer here. Two laws scored after the dex was written (S191-C2-G4279, S191-C3-G4300,
score 1); the operator lets them go. The dashboard's soak over its last 33 minutes misses its target: the overview
and the landscape of the study at a p99 of 2.5 s (1044's work).

**Compression, measured** (1043's work): the 56 classes (29 of one law) are 33 behaviours where a class's unread
starts are taken as unknown, none read two ways. The 285 laws sit in 103 zones, one of 53: held out by random folds
13 rules tell 65% of the classes, held out by zone 37% at best; behaviours by zone 59% at 12 rules, 68% at 24.

## What changed

- **A law held back travels whole** (`dex_export.held_laws`): `held_back.held` names each law with its spec, code,
  source and why ("cannot run here: ..." from the dex check's `cannot_run`); a dex read in hands its list on
  (`part_of_dex`'s `held`) and a merge carries it (`dex_press.press`); `tools/dex.py register` names them; the Dex
  page's held-back count names them on hover, the page's record keeping no spec (`dex.held_said`).
- **The merge runs in the writer's process** (`dex_writer --merge`), its claim naming the process; a claim whose
  process is gone, or that names none, holds the merge button no longer.
- **The dex says which chain columns are the seed's verdict** (`certified`, `refused`, `seed_ended`) and which the
  chain's own (`held_back`, `held_by`), in both README texts.
- `docs/agent/PLAN_1042.md`: the road to the handover, the packing probe left out at the operator's word.

## The tests

`tests/unit/test_what_is_read_in_is_written_out_only_once_verified_here.py` (every held law with its spec, code,
source and why, a carried one kept); `test_the_dex_page_is_the_register_and_merges_the_dexes_ticked.py` (the merge in
a process of its own, a gone or nameless claim freed; a held law through a dex written, read and merged);
`test_the_dex_is_written_every_hour_a_seed_was_read_and_says_its_steps.py` (the page's record without specs);
`tests/integration/test_a_study_is_seeded_from_a_dex_and_writes_its_own_postgres.py` (a real merge process).

## Verification

5269 passed, 41 skipped in 1767.57s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.13s (0:03:03)
