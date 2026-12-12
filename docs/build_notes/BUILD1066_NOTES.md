# Build 1066: study 193 committed

**Type: a study's design, its criterion on the design's hash, its reader, and a mend to where the floor is read; no
engine, no schema, no frozen source** (`docs/agent/PLAN_1061.md`, its row 1066; `docs/agent/STUDY_193_DESIGN.md`).
Made on 1065. Nothing a running folder runs changes: 192's design names no floor, so its campaigns arm none, as the
tests show.

## What is committed

- **The design** (`graph_scale_dynamics/resources/readings/study_193_design.json`): 192's, campaigns, grid, starts,
  ladder, budgets, gates, engine and focus plan the same, on four new search seeds drawn with `secrets.randbits(63)` at
  2026-12-12T02:42:10Z, the blind chains' seeds from 15; `limits.run_length_floor_from: 1024`; dex 192 in the import
  folder at the start, read in as recorded and read again to N=16,384 under the floor. Each decision of the proposal
  is written in its `decided`, with why.
- **The criterion** (`study_193_criterion.json`, R1 to R7), committed at 2026-12-12T02:47:35Z on the design's sha256,
  before any start, its numbers from the dry run below.
- **The reader** (`tools/study_193_reading.py`, `gsd-study-193-reading-1`).
- `studies.json` lists 193; `tests/fixtures/committed_readings.json` moved: 193's design and criterion added, and
  `studies.json` pinned again with 193's entry.
- The operations page says how to start it (`docs/OPERATIONS.md`, "Study 193"); nothing starts without the operator.

## The decisions, as taken

1, 2, 5 and 6 as advised. **3 and 4 by their other option**, each open to the operator's word before 193 starts:

- 3, the last doubling recorded everywhere and acting nowhere: R3 tests whether a cell's last doubling tells what a
  longer run finds, and a rule that refused cells on it before R3 is read would rest on the reading it tests.
- 4, three seeds everywhere: six on central and pushed laws would be a second change beside the run length; the
  design changes one thing on purpose (`docs/LESSONS.md`).

## A mend: where the floor is read

1064's floor read `run_length_floor_from` from a campaign's `policy`. No design writes one: a design's settings land
in a campaign's `engine.policy`, which the engine's `Policy` refuses unknown fields in, or in its `limits`. So 1064's
floor armed nothing a design could name. Since 1066 it reads the campaign's `limits`
(`scheduling/run_length_floor.py::armed_from`), where `study_design.campaign_spec` puts a design's `limits` in every
campaign it makes; every campaign 193's design makes arms the floor at 1,024 and every one of 192's arms none
(`test_every_campaign_193_makes_arms_the_floor_from_1024_and_192_s_arm_none`). 1064's tests moved with it.

## The dry run on 192

`tools/study_193_reading.py` on 192's bundle of 23:40:06Z and dex 192, read and not judged (30 s):

| bar | on 192 |
|---|---|
| R1, the floor | 7,665 of 25,521 sizes of a law and start from 1,024 ran a chain shorter than a smaller size of it (18,793 chains ended by their budget or frozen left out) |
| R2, the rings | 56.1 extra edges a chain, mean degree 2.0017, at 240 moves a node: the size |
| R3, the course | no cell of dex 192 run again at twice its moves |
| R4, d_B across a budget drop | 19.3% of 924 steps past three errors, the matched steps 8.6%: the bar for 193 9.6% |
| R5, the lead | not pressed to 1,048,576 |
| R6, the fleet | 17.9% of 276.0 core-hours given up; no pushed run waiting ten minutes behind a later tier; 34 runs over two hours |
| R7, the draw | D1 1,171 of 1,212 (97%), D2 85 of 837 (10%), E7 none missed of 3,099 |

R4's numbers are the reader's own: the proposal's 9.1% of 790 came from a session's computation that no reader in the
tree repeats; the committed bar is on what the committed reader reads.

## Started once in the sandbox: the floor does not act yet

193 was started here on this build (schema `st1066`, two workers, seven minutes) with dex 192 in its import folder:
nine campaigns, every one arming the floor at 1,024 (`run_length_floor.armed_from`); dex 192 read in at the start
(321 laws selected, checked by one reading a zone: 291 of 584 held), its campaign climbing 64, 256, 1,024 and 4,096
one rung after the other; the mode the zone search, "the dex read in is being checked". **But no job carried a
floor**: of 2,199 simulation jobs made, none named a `min_sweeps_multiplier`. Two reasons, both the floor's:

- the floor is read when a job is made (`job_creation.enqueue_simulation_rung`), and the blind draw makes its base
  block, 64 to 4,096, at once, so 4,096 is made before any 1,024 ran;
- where a size is made after the one below ran (the dex's laws here, made a rung at a time), the floor reads the
  law's measured runs (`measurements`), which the analyzer writes after the next rung is made.

So 1064's floor acts only on a size bought after the analysis of the sizes below it, and 193's R1 would fail on its
own mechanism. **193 must not start before the floor is read where a run ends** (the first row of the plan from
1068): the run asks the law's floor when its certificate first passes, from the simulations of the sizes below that
have ended, not from the analysis. The folder and the schema were removed.

## The tests

- `tests/unit/test_study_193_is_192_s_draw_again_at_a_run_length_that_does_not_fall.py`: 193 is 192's design on new
  seeds with one thing changed; every campaign it makes arms the floor at 1,024 and 192's none; its criterion is on its
  design's hash and names its reader; R1 counts a size run short and leaves out what the floor allows; R2 reads the
  rings as the budget, the size or neither; R5 is judged only where the lead was pressed.

## What the operator does

Nothing yet: 193 starts when you have 192's numbers and say so, and not before the floor is read where a run ends
(above). Decisions 3 and 4 above were taken by their other option; say if you want the advised ones before it starts.

## Verification

5419 passed, 41 skipped in 1722.53s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.82s (0:03:03)
