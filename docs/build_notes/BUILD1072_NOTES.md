# Build 1072: the blind draw stops what read nothing at 4,096, a let-through lasts one size, 193's dex on three seeds

**Type: 193's design and criterion committed a third time, the second kept; two of the blind draw's gates; a frozen
source moves (`decisions/`, re-anchored); the dex's readings and the Dex page's zone and push rows** (the operator,
2026-12-12 17:42 and 17:56, on 192's bundle `study_192_2026-12-12T16-22-50Z` and dex `dex_192_2026-12-12T16-42-03Z`).
Made on 1071 as released. The frozen sources move by the operator's word ("yes to all, make 1072 please"):
`decisions/engine.py`, `decisions/nothing_read.py` and `decisions/starts_rule.py`, re-anchored in
`tests/fixtures/science_freeze.json`.

## Why

The operator, 17:42, on their bundle and dex: "why arent we buy default already running 3 seeds at a minimum?? why are
there laws left at 1 seed??" and "this 2f0c blind draw? why in the hell is it being pushed to 64k??? way too many bad
ones are being pushed to 64k if you ask me ... but let the data/bundle speak"; and the Dex page's zone row at 99% and
push row at 55% "for a long time now". 17:56, to the five changes and the question below: "yes to all, make 1072
please". Read on the bundle's own tables (decisions, laws, runs, rung_readings, rungs) and the dex's columns:

- **What reaches 65,536 in the blind draw** (campaigns 1 to 4): 212 laws. 61 earned it by their reading, 58 of them
  scoring; 151 were let past a gate that would have stopped them, 10 scoring, and they took 53.8 of the 68.5 hours run
  at 65,536 and all 14 longer chains bought there. Past `nothing_read` (no probe read at any size to 16,384, a tenth
  let through): 61 laws, none scoring, 32.1 hours. Past `starts_apart_twice` (recorded, holding nothing back): 66, 9
  scoring, R2's law 23b6e2e4 among them. Past `starts_alike` alone: 11, one scoring (48f6e06c, 19). 50 of the 151 were
  let past the same gate at two sizes in a row, 2f0c among them, none scoring.
- **One size down**: 550 laws that read nothing through 4,096 went to 16,384 (`nothing_read` acted only from 16,384,
  the operator's word of 2026-11-22 for 174) and took 56.7 of its 80.6 hours; 12 read a probe there, 3 at 65,536,
  none scores.
- **Readings under three seeds in dex 192 of 16:42Z**: 1,540 of 7,566 rows, 1,529 on one seed and 11 on two. 1,327 were
  carried from 191's folder (1,296) and 190's (31), read on one seed there; 205 were read here by the class step at
  16,384, which 192's committed design ran on one seed (`focus_plan.search.second_seeds`), buying each law whole from
  64 on that seed; 8 are of the push on two. Every ladder, push and read-in runs three by default; 193 already
  classifies on three (1071), so what remains is the carrying.
- **The zone row**: its done mark waited until every law the check judged sat in a zone, parked, central or on paper.
  By the page's own counts (529 read in, 506 classed, 20 central) about three sat in none, and no step was left to
  place them, so the mark never came and an unfinished row stops at 99%; the class pushes wait for that mark
  (`class_pushes.keep`), so in 192 they could not begin. **The push row**: 11 of 20 is a true count, but no pace was
  ever computed for it, so "no pace yet" stood whatever it did.

## What changed

- **193's design and criterion committed a third time** (`study_193_design.json`, `study_193_criterion.json`; the second
  kept byte for byte as `study_193_design_2.json` and `study_193_criterion_2.json`): `decided.draw_gates`,
  `decided.dex_readings`; 193 starts at 1072; the predictions and bars unchanged but R3's missing doubling, scheduled at
  1077 (the plan's 1076 one number on); R7's D1 and D2 read on the sizes each law ran, which on 192's bundle gives D1
  878 of 902 and D2 73 of 704 against 881 of 905 and 71 of 704 as 192 ran (`docs/agent/STUDY_193_DESIGN.md`,
  "Committed a third time at 1072").
- **The committed readings' manifest moves** (`tests/fixtures/committed_readings.json`): the lines of
  `study_193_design.json`, `study_193_criterion.json` and `studies.json` take the third commitment's sha256, and two
  lines are added for the second, kept, so it stays checkable against exactly what it was. 193 has never run outside
  the sandbox.
- **The blind draw's own gates** (`campaigns[0].draw_engine`, merged after the entry's engine by
  `study_design.campaign_spec`; the focus's campaigns are built on the same entry without it,
  `study_design.around_the_draw`, so they and the dex read in keep the second commitment's gates, their policy
  fingerprints unchanged): `nothing_read` acts from 4,096 and lets no law through.
- **A let-through lasts one size** (`Policy.let_through_once`, `Policy.spends`): under the let-through rule, a law let
  past a gate that holds laws back is stopped where the same gate holds it again one size up, as 537's salt was; a gate
  that records and holds nothing back is never spent. The switch is off in every design but 193's draw, and a policy
  without it keeps its fingerprint (`SET_FIELDS`).
- **193's dex holds no reading on fewer than three seeds** (`dex_readings.seeds_at_least`,
  `register.at_least_seeds`): each reading judged on the seeds it summarizes; one left out is counted under the dex's
  `held_back.under_seeds` and said in its changes; its chains stay in the chain runs and the reading stays in the dex
  or bundle it came from. Dex 192 of 16:42Z so read keeps 6,026 rows and leaves out its 1,540.
- **The zone row ends when no zone is left** (`zoning.reading`): with the check done, no zone left or set aside and the
  classing with nothing left to read, a judged law in no zone is named (`in_no_zone`) and holds nothing open; a law
  let go is no law of the zoning (`study_seed.let_go`). **The push row has a pace** (`dex_groups.push_left`): the
  pushes listed at the pace of those ended since the first began. The class row's words say the seeds the design asks.

## The tests

- `tests/unit/test_193_s_blind_draw_stops_a_law_that_read_nothing_at_4096_and_a_let_through_lasts_one_size.py`: every
  blind law that read nothing through 4,096 stops there (the second commitment let every one on); a law drawn past
  `empty` at 1,024 and 4,096 stops at 4,096 with `salt_spent`, and its decision replays; a recording gate is never
  spent; the focus and the dex read in keep the second commitment's policy fingerprints; a policy without the switch
  keeps its own.
- `tests/unit/test_193_s_dex_holds_no_reading_on_fewer_than_three_seeds.py`: a reading judged on its own seeds and
  counted when left out; 193 asks three and 192 nothing; the register of 193's dex leaves them out, 192's keeps them;
  the written dex says how many.
- `tests/unit/test_the_zone_row_ends_when_no_zone_is_left_and_the_push_row_has_a_pace.py`: a judged law in no zone named
  once the classing has nothing left, waited for while it has; a law let go no law of the zoning; the zone row done and
  naming them, the push row with its pace.
- `tests/unit/test_a_law_this_folder_cannot_run_and_a_part_of_the_step_that_fails.py`: the law the check could not
  read, which held 183's zoning open for good, is now named in no zone and holds nothing open.

## The rehearsal

193's third design was started here on 1072 for 40 minutes (schema `st1072`, two workers, beside the integration
lane) with the operator's dex of 16:42Z alone in its import folder, then its bundle written (`tools/study_twice.py
--step bundle`) and read by its reader against that dex and 192's bundle of 16:22Z:

- **The campaigns take the gates meant for each**: the blind campaign (`laws free of N, drawn blind`) with
  `let_through_once` and `nothing_read` from 4,096 at a share of 0; the six campaigns the focus made with 192's gates (`nothing_read` from 16,384 at a tenth, no switch); the dex read in with its
  own, as committed.
- **What the dex wrote** (`dex_193_2026-12-12T18-01-47Z`): 48 readings, every one on three seeds; 18 left out under
  `held_back.under_seeds`, 16 on one seed and 2 on two, 15 read in from 192's folder and 3 run here and not yet
  whole, and said in its changes. At 1071 the same rehearsal wrote 11 one-seed readings carried from dex 192.
- **The class step bought three seeds a law** (291 runs at each size from 64 to 16,384 in its campaign).
- **The blind draw ran nothing in 40 minutes**: the dex read in takes the workers first, as designed, so its gates
  are shown by the unit tests on the design's own policy, not by a law here.
- **The reader on the rehearsal's bundle**: R1 holds (0 of 24 sizes from 1,024 under a smaller size's moves), R4 holds
  on 8 steps, R6 holds; R2, R3, R5 and R7 not yet. Every bar reads; none fails.

The folder and the schema were removed; the bundle and the dex are kept in the build's logs.

## What the operator does

**Start 193** on 1072, in a folder of its own, with the dex of 16:42Z (or a newer one) alone in its import folder:
`uv run python main.py run --allow-host <host> --study 193` in that folder (corrected at 1073: these notes first
gave the rehearsal's own command, with a `--var` the operator never needs). 192 then stops, its folder kept. 1072 changes nothing 192 runs
unless applied to it: its design names no draw engine and no dex floor, so only the zone row's end and the push row's
pace would show there, and the class pushes would then begin.

## On GitHub

`build-1072`, as #111: on `main` if #110 (1071) is merged by then, else on `build-1071`; the released tree with
`import/README.md` beside it.

## Verification

5459 passed, 41 skipped in 1501.48s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.66s (0:03:03)
