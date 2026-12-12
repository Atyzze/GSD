# Build 1069: the floor read where a run ends, and the push's three mends

**Type: a rule's reading moved from a job's making to a run's end, in a frozen source, re-anchored; three mends of the
push's scheduling; no engine, no schema, no score and no decision** (`docs/agent/PLAN_1068.md`, its row 1069, as
adjusted at 12:19; the proposal's 1068; 1066's notes, "193 must not start before the floor is read where a run ends";
the comparison the operator sent at 12:07). Made on 1068. A frozen source moves, `scaleflow/one_shot.py`,
re-anchored with `tools/science_freeze.py --write`; `tools/outputs_of_a_law.py --against` 1068's tree, both written
here after 1068's release: **0 outputs changed** (1068's outputs written before its release differ from its own
written after in 1,194 last digits, so the two are compared in one environment). The floor changes nothing a running
folder runs: 192's design names no floor, so its campaigns arm none and its jobs carry nothing new; the push's three
mends change how 192's push schedules.

## Why

1066 started 193 in the sandbox and found its floor armed in all nine campaigns and on no job: the floor was read when
a job was made (`job_creation.enqueue_simulation_rung`), from the analysis (`measurements`), and the blind draw makes
its base block, 64 to 4,096, at once, so 4,096 was made before any 1,024 had run; where a size was made after the one
below ran, the analyzer had not yet written it. 193's R1 would have failed on its own mechanism.

## What changed

- **A job carries the size its floor is armed from, not a floor** (`scheduling/job_creation.py`, `one_shot_policy`;
  `scheduling/run_length_floor.py`, `of_policy`, `gsd-run-length-floor-2`): `one_shot.run_length_floor_from` on every
  job of an armed campaign above that size, and no `min_sweeps_multiplier` fixed when it is made. The kept-runs key
  reads the same policy, so a twin of an armed campaign is matched as before.
- **The worker keeps the law's floor beside its child** (`services/worker/main.py`, `keep_the_floor`;
  `run_length_floor.keep`): `floor.json` next to the child's `job.json`, written before the child starts and every 15
  seconds while it runs: the most moves a node of the law's simulations that have ended at a smaller size from that
  size, in any campaign, read from the chains each run's committed result wrote into `seed_chains`
  (`floor_now`), in the multiplier's units, and how many of those smaller runs are still running, or queued where a
  worker may take them (an active campaign with workers, the law not ended there). A floor it cannot read is written
  as one waited on.
- **The run asks where its certificate passes** (`scaleflow/one_shot.py`, `run_one_shot(floor_now=...)`;
  `services/worker/child.py`): under its floor, or with a smaller size of its law still in flight, it runs its next
  doubling; the ceiling rises to the floor; a frozen chain still ends, and a budget in work still ends a seed below
  its floor and says so. The terminal record says `floor_read` (how often it asked, how often it waited, its last
  answer), kept in the compact evidence (`artifact_store/retention.py`).

## The push's three mends

The comparison the operator sent at 12:07 asked of 1068 three things it did not do; each was read in the code first.

- **A refusal stands against every push but the operator's own** (`operations/push_ladder.py`, `_held(operator=...)`,
  `ended_by_the_push`, `_let_stand`): 1068 reopened a law the push had ended done or stopped on any push. A law the
  push stopped (refused, or every seed failed) is now reopened only by a push the operator made; a push the folder
  makes of it (a zone, a scout, a class) ends at once, queues nothing, and says "the push stopped it before (...); a
  push the folder makes leaves that standing, and only the operator's own push asks for it again". A law the push
  ended done, at its ceiling or its ladder's top, is reopened by any push, as at 1068.
- **A seed the memory hold waits for asks no slot** (`scheduling/pressed.py`, `pushed_waiting`): a seed of the pushed
  law that the memory hold keeps (`memory_hold.active`) would not run in a freed slot, so no run gives its slot up for
  it (1068 asked room for it as for any other seed of the push). The push says it
  (`push_ladder.memory_wait`): "one waits for memory, asking X GiB, the smaller runs admitted after it".
- **A queued twin elsewhere makes room** (`push_ladder._step_law`, `modes.pressed_push`, `pressed.pushed_waiting`):
  a seed of the pushed law queued in another campaign, which the push counts as its own (`kept_runs.elsewhere`), is
  named in the push's mode by its job and asked for as the push's own seeds are.

## The tests

- `tests/unit/test_a_size_runs_no_shorter_than_a_smaller_size_of_its_law.py`: a run asks its floor where its
  certificate passes, and where it ends at its ceiling on a pass, and doubles to it; it doubles while a smaller size of its law still runs, then ends (four chunks
  where it ran two, asked three times, waited twice); a floor of nothing with nothing waiting leaves every chunk as it
  was; the policy, the file and the moves a node.
- `tests/integration/test_a_size_s_floor_is_read_from_the_law_s_measured_runs_postgres.py` (rewritten): the floor is
  the most moves a node a smaller size from 1,024 ran, in any campaign, from the committed chains; a size's own runs
  never set it; a smaller run leased or queued where a worker may take it is waited on, and one queued where its law has
  ended is not; a job of an armed campaign carries the size and no fixed floor, and the worker writes its floor beside
  it.

- `tests/integration/test_a_law_the_operator_pushes_again_runs_and_leads_like_a_press_postgres.py` (three tests
  added or changed): a stop is reopened only on the operator's own push, a state the push did not write never; a push
  a zone makes of a law the push refused ends at once and queues nothing; a twin queued in the law's home campaign is
  asked for, and a seed the memory hold waits for asks no slot, its wait said.

## Started in the sandbox

193's design was started here on 1069 (schema `st1069`, two workers, 42 minutes) with the operator's dex of 10:31Z in
its import folder: 606 laws read in at the start; ten campaigns arming the floor at 1,024; 648 of 981 jobs from 1,024
carrying the size the floor is armed from, none a fixed floor. The dex's campaign climbed a rung at a time, so no
4,096 run had a smaller size in flight: the waiting is shown by the tests alone.

- **The floor acted.** Of the 37 runs measured at 4,096, 33 asked their floor: 25 once, where they passed, the floor
  already met (mostly at the multiplier their 1,024 had reached); **8 more than once, running on past their pass**:
  five completed at their floor (753ef61923a5's seed 12 asked four times and completed at x256), two of 246a3c88676f
  ended by their budget at x249 under their x256, as the floor's rule allows and says, one at its raised ceiling.
- **R1 by hand on the folder's chains**: 288 pairs of a 4,096 chain and its law's 1,024 at the same start, 27 ran
  fewer moves a node, **none unexplained**: 24 are 246a3c88676f's, ended by their budget, and 3 are 2d87fd916fbd's
  fcc chains ended at the mean-degree cap; R1 leaves both out by its rule.
- **Four did not ask**: one ended at its ceiling uncertified, and three ended at their ceiling on a pass, short of the
  passes they needed, none under its floor. **Mended after the run**: a run that ends at its ceiling on a pass reads
  its floor too, and its ceiling rises to it (`one_shot.py`; the new unit test fails on the code the sandbox ran).
- **Two seeds failed, not by the floor**: 246a3c88676f's replay at 4,096 at x256, twice the moves of a run the floor
  had taken to its budget, passed its budget inside its first chunk (`past_budget_first_chunk`; 943's rule parks the
  law over budget at that size). For 1071 and R3: a cell whose run ended at its budget cannot be doubled within it.

The folder and the schema were removed.

## What the operator does

Nothing on 192's folder: applying 1069 changes nothing it runs but the push's three mends. It is what 193 runs on;
193 is committed again and started at 1071.

## On GitHub

`build-1069` on `main` at 1068 (#106 and #107 merged at 11:46Z), as #108: the released tree with `import/README.md`
beside it. From 1069 the archive carries the pages GitHub holds beside it, so an archive and `main` say the same.

## Verification

5432 passed, 41 skipped in 1630.51s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.48s (0:03:03)
