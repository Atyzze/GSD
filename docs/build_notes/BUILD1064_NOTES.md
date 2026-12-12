# Build 1064: a size's floor, armed by a design

**Type: a rule a design may arm, in a frozen source, re-anchored; no study's run changes** (`docs/agent/PLAN_1061.md`,
its row 1064; `docs/roadmap/fleet/the_budget_tied_to_size.md`, items 1 and 4; study 193's decisions 1 and 2 taken as
advised, the operator having said at 02:58 on the 12th to go on to the handover). Made on 1063. No engine, no schema,
no score and no decision changes. A frozen source moves, `scaleflow/one_shot.py`, re-anchored with
`tools/science_freeze.py --write`; `tools/outputs_of_a_law.py --against` the tree before it: **0 outputs changed**.
Nothing a running folder runs changes: the floor acts only where a design names it, and no design does until 193's.

## Why

The run length fell with size. On study 192's bundle of 23:40Z the chains off the cap ran, at the median, 1,856 moves
a node at 1,024, 1,920 at 4,096, 960 at 16,384, 480 at 65,536 and 240 at 1,048,576. The design starts a seed's chunk
loop at a multiplier per size (192's: 4 at 64 and 256, 16 at 1,024 to 16,384, 1 from 65,536), the certificate passes
it, and the seed ends. A trend over N is then partly a trend over run length: d_B's steps across a size whose run was
shorter clear three standard errors four times as often as across a matched one (9.1% against 2.3%;
`docs/agent/STUDY_193_DESIGN.md`).

## What changed

- **The floor** (`scheduling/run_length_floor.py`, `gsd-run-length-floor-1`): a campaign whose policy names
  `run_length_floor_from` (study 193 will name 1,024) gives each seed of a law at a larger size a floor, the most
  multiplier any of the law's seeds reached at a smaller size from that size on, read from the law's own measured runs
  in any campaign (`measurements.metrics_json`, `health.rung_terminal.final_multiplier`). The law's declared sweeps are
  the same at every size, so the same multiplier is the same moves a node.
- **The loop** (`scaleflow/one_shot.py`): a run the certificate passes below its floor runs its next doubling; a frozen
  chain still ends; the ceiling never stands under the floor; a seed whose budget in work ends it below its floor ends
  at its budget as before. The run's terminal record says `floor` and `under_its_floor`, and the compact evidence keeps
  both (`artifact_store/retention.py`).
- **Job creation** (`scheduling/job_creation.py`, `enqueue_simulation_rung`) asks the floor of every rung it makes; a
  design that names no size gets none, and its jobs are the jobs they were to the byte.

## What 192's runs say it costs

Priced on every chain 192 ran (87.4 h of chain time in 271.9 h of simulations): the floor from 1,024 adds 47.9 h of
chain time, 55% more, on 4,400 law-starts (23.0 h of it at 65,536, 10.1 h at 1,048,576), about a sixth more of the
fleet's simulation time. A budget in work that ends a seed first keeps it under its floor, and says so; whether 193's
budgets are raised with the floor is its design's, at 1066.

## What it does not make

The law page's "budget differs" between two sizes more than 5% apart is the page build's, 1067. The course on every
start from 1,024 is about four times the course's cost of 2% to 5% of a run's engine seconds, 8% to 20%; it is put to
the operator with 193's design, not spent here.

## The tests

- `tests/unit/test_a_size_runs_no_shorter_than_a_smaller_size_of_its_law.py`: a run passed below its floor doubles on
  until it reaches it, with more chunks; with no floor the run is chunk for chunk the run it was; the floor is armed
  by the design alone, never set by the size's own runs, and the ceiling never stands under it.
- `tests/integration/test_a_size_s_floor_is_read_from_the_law_s_measured_runs_postgres.py`: the floor is the most a
  smaller size from 1,024 reached, in any campaign; 256 is not counted; a law with no smaller run has none.

## What the operator does

Nothing on 192's folder: applying 1064 changes nothing it runs. It is the mechanism study 193 is designed on.

## Verification

5406 passed, 41 skipped in 1735.55s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.68s (0:03:03)
