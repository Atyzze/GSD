# Build 1061: the Dex page in ten boxes, and a push that no longer waits on seeds no worker may take

**Type: a page made again, one mend to what the fleet runs, a reading, and the plan to 1070** (the operator,
2026-12-12 00:56: the Dex page "needs to be simplified, it is way too many long tables, bring it back down to
home-page in terms of boxes and then double it"; "it is time to design study 193 as well"; "a roadmap for the coming
next 10 builds with the last one 1070 being the handover build"; and at 01:04, of a pushed law: "this says the seeds
are under way but if I look on the homepage, no theyre not ... this issue should be resolved in the first build or
two", and whether the chunks are not already the doubling test, "how can we settle this question for good"). Made on
1060. No engine, no schema, no frozen source, no score and no decision of the decision engine changes; no output of a
law moves. What the fleet runs changes in one place, below, checked first with its PostgreSQL tests and started once
in the sandbox.

## What changed

- **The Dex page is ten boxes** (`resources/ui/index.html`, `map.js`, `system.css`; `docs/agent/DEX_PAGE.md`), twice
  Home's five: the dex, the import folder, the sync, working now, in focus, the push, classes, zones, the record read
  again, what the classes tell. Each opens on its numbers; a list that grows scrolls inside its box or waits behind a
  fold that says how many rows it holds; a how-to is its heading's mouse-over; every table of 1060's page is still on
  it. On the operator's bundle and dex of the 11th, at their window of 2,220 by 1,306: 35,842 px and 47 tables as it
  opened at 1060, 3,105 px and 6 tables now. The dex is said in tiles, not one sentence of every count. The zones'
  table, 29 px wider than its panel at 1,024 px on this data at 1060, fits at every width.
- **A push never waits on a seed only queued where the fleet's mode serves no run** (`operations/kept_runs.py`,
  `elsewhere` and `served`): such a twin is no seed of the push in flight, so the push queues its own, which are
  claimed first, and the twin is kept from them once measured, by the sweep that was there. A twin a worker holds
  counts wherever it runs, as before.
- **A seed the push waits on is taken first wherever it is queued** (`services/worker/main.py`, `pushed_seed_queued`):
  a worker's first claim for a pushed law looked in the push's own campaign alone, so a seed the push counted in its
  law's home campaign waited in that campaign's order, behind the blind draw; found by the start in the sandbox,
  below.
- **The push says queued and running apart** (`operations/push_ladder.py`, `seeds_said`): "its 3 seeds at N=64 are
  queued in campaign 41, none running yet", or "its seeds at N=65,536 are under way: 2 running, 1 queued". The list
  carries since when a law waits (`push.listing`, `waits_since`), and the Dex page says it on the push's first line
  and in the law's row, also for the law pushed now, which read "pushing now" while it waited.
- **A run's last doubling read from its course** (`tools/doubling_reading.py`, `gsd-doubling-reading-1`): for every
  certified cell off the cap whose course ends on an exact doubling, whether it was frozen, whether every seed moved
  the same way, whether the mean degree moved past twice its seeds' error, by size; and the probes where they were
  read at both ends. It reads a bundle; it has no vote.

## What was found, on the operator's bundle of 23:40Z and dex of 23:53Z

**The push that stood.** S192-Z27-G0 and S192-Z26-G0, first and second on the push list, said "its seeds at N=64 are
under way" from 18:12:30Z and 18:16:16Z to the bundle, 5 h 28 min, for seeds of 3 to 4 seconds. Their three seeds each
were queued in campaign 41, their class's own, by the decider at 13:07 and 13:14Z, and never started: the mode at the
bundle lists campaigns 8, 4, 2, 3, 1 and 59, a zone campaign only while a zone has work
(`operations/modes.py`, `compute`). The push counted them as its own in flight. Behind the two, 25 laws waited; from
18:16Z only the operator's two presses ended. The same bar holds 84 runs at 16,384 in campaigns 22, 25, 43 and 46,
zones' edges bought between 09:15 and 13:31Z to be read again at the larger size, and 4 more in campaigns 5 and 7: not
one attempt started. Those are build 1062 (`docs/roadmap/fleet/runs_queued_where_the_mode_serves_none.md`). The
operator's press on C8 at 00:53 is after this bundle and is not in it.

**Study 192 against its criterion** (the readers committed beside each): D1 holds, 361 of 369 finite-temperature
blind laws rise (98%, the bar 90%), and D2, 28 of 264 at zero temperature (11%, the bar 20%), both judged now; C1 and
C2 hold (52% of 29 zones told, the floor 35%; 45 points over the most common behaviour alone, the bar 15); E3 and E7
hold (3,099 laws read at 1,024 and 4,096, 25 held by the chosen setting, none missed); E6 fails, 49.41 of the last
hour's 276.0 core-hours in runs that gave their slot up (17.9%, the bar 5%; 9.1% at 14:38); E1 and E2 not judged and
E4 and E5 left out, as at 1055. The twin split alone refused 665 of 21,729 refused seeds (3.1%): 83 at 1,024, 29 at
4,096, 2 at 16,384, none above. Healing: of 67 central laws 8 hold some of it, none all three sizes.

**The last doubling.** 890 certified cells of 386 laws: 230 frozen; in 472 every seed moved the same way; 455 moved
by more than twice their seeds' error; by size the same-way share is 48% at 4,096, 57% at 16,384, 68% at 65,536,
where the median run is 240 moves a node against 960 below (`docs/agent/STUDY_193_DESIGN.md`).

## Measured here

Study 192's design on this build in a folder of its own (`.study_twice_1061`, schema `st1061`), two workers, started
as `docs/agent/ENVIRONMENT.md` section 9 says: four blind campaigns and the focus's two, the blind draw running at
N=64 within a minute, 77 seeds done after three. A law with its three seeds at 64 done (11a81d87bb6f, S192-C1-G1) was
then pressed onto the push list. **On the first of the two mends alone** the push said, in the new words, "its 3 seeds
at N=256 are queued in campaign 1, none running yet" from 00:49:16Z to the run's wall at 00:54:56Z: its next seeds
stood in its home campaign's queue, a blind one the mode serves, behind some 400 runs of the blind draw, and the
worker's first claim for a pushed law looked in the push's own campaign alone. That is a second way to the sentence
the operator saw, and it is mended here too: **a seed the push waits on is taken first wherever it is queued**
(`services/worker/main.py`, `pushed_seed_queued`, read by `claim_depth_for_owner`). The same folder started again on
the mended code for 240 s: within 75 s the law's seeds at 256 and 1,024 were done in campaign 1 and at 4,096 in the
push's own, one of three done at 16,384; at the wall it had three done at 16,384 and at 65,536 and two of three at
262,144. Both runs ended clean at their wall; the folder was removed and its schema dropped.

## The tests

- `tests/ui/dashboard_smoke.js`, the check named 1061: the dex in tiles before its button, the import box without
  the dex, a push that waits said first with since when, each fold's count, the zones dealt with and the dex's laws
  in their folds, a run-on list only when a bundle names one, ten boxes against Home's five. Eleven older checks read
  their fragments where they now stand (`groupingHtml`, `registerHtml`, `dexCheckHtml`).
- `tests/unit/test_the_dex_page_is_ten_boxes.py`: the shell is twice Home's boxes and names them; every place the
  page writes into stands in it once; a list that grows scrolls in its box or waits behind a fold, every fold closed.
- `tests/integration/test_a_push_keeps_the_seeds_a_law_already_ran_postgres.py`: a seed only queued
  where the mode serves no run is not waited for, the push queues its own three and the stranded ones are neither run
  twice nor cancelled, and one a worker holds is still counted (it fails on 1060's code); the push says queued or
  running, where, and since when; a seed the push waits on in its law's home campaign is the worker's first claim,
  and one told to wait for its twin is not taken early. Three tests added.
- `tests/unit/test_a_run_s_last_doubling_is_read_from_its_course.py`: frozen, the same way, within its seeds; only a
  certified chain off the cap with an exact doubling to its end counts; a probe at both ends against its seeds.
- `tests/unit/test_layout_check.py`: 115 tables at 1,024 to 1,920 px.

## What it does not make

The 94 runs queued where no worker may take them still stand (1062). The page's answer is as large as it was, 2.1 MB
on this data (1067). The last doubling is read on a bundle and written into no dex; it refuses nothing (1063). Study
193 is proposed, not committed: no design file, no seed, no criterion (1066).

## What the operator does

Apply 1061 to 192's folder: one restart, the running seeds saved, no reset. The two laws leading the push list queue
their own seeds at N=64 at the push's next step and the list moves again; the Dex page opens on ten boxes. To watch:
the push's first line on the Dex page. Then the seven decisions on study 193 (`docs/agent/STUDY_193_DESIGN.md`).

## Verification

5401 passed, 41 skipped in 1860.59s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.44s (0:03:03)
