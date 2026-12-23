**Type: how far a law can go in every parameter, worked out where it can be and run where it cannot; on the law's page, its class's page and in the dex. The fleet runs it where a study asks. No reading moves.**

# Build 1138: the limits of a law

The operator, 2026-12-22 20:03: "is the zoning/classing already scanning for where the boundaries are of the central law? so that eventually we may fold all laws into the central candidate + some math formulas around that
describe its edges", and "basically, sweep all parameters of all the laws that are currently classified". Until now the zone search stepped weights only, and since 913 it steps nothing at all in the studies that ran.
The sixth of ten builds approved at 13:39 and 16:08 (`docs/ROADMAP.md`); 197's bundle has not come, so what stood as 1139 is made first. No schema change; it goes over a running folder.

## What changed

- **At zero temperature the edges in the weights need no run.** A lattice is locked where every single move raises its energy, and each move's rise is a sum of the weights times whole numbers of that lattice. So each
  edge is one inequality: fcc stays while 7825 w(degree_fourth_sum) + 12 w(square_count) > 0. All 822 laws of dex 195 at zero temperature take three seconds.
- **Each class's page says how far its centre can go**, weight by weight: down to where, up to where, and what happens there. Every law's page says the same of that law.
- **What the paper cannot tell can be run**: every start with one parameter changed, stepped out and halved until it ends otherwise. The weights, the temperature, the locality and the share of swaps.
- **The fleet does it by itself where a study asks**, with no more than the share of the workers it names: the centre of every class first, then every other law with a class. Study 198 will ask (1139). 197 does not.
- **The limits travel in the dex**, so no folder runs them twice.

## Tried

RESULTS

## Code

- `research/class_limits.py` (new), `research/limit_sweep.py` (new), `operations/limit_sweeps.py` (new), `tools/class_limits.py` (new).
- `classes/pages.py`: `gsd-class-pages-3`. `operations/dex.py`, `operations/dex_press.py`, `operations/law_place.py`: `limits`. `services/executor/main.py`, `scheduling/memory.py`, `db/repo_candidates.py`,
  `observability/workers_now.py`, `services/api/overview.py`: a sweep is a worker's work, counted and shown as a film is. `scheduling/limits.py`: `limit_sweeps_share` is checked.
- `resources/ui/system.js`: `limitsHtml`, one table for both pages.
- Tests: `test_how_far_a_class_s_centre_can_go_in_each_weight.py`, `test_the_limits_of_a_class_are_run_where_paper_does_not_tell_them.py`, `test_the_fleet_finds_the_limits_of_every_classed_law_postgres.py`, page
  checks named 1138.

## What the operator decides

Nothing new. Merge 1135, 1136, 1137, then this.

## Verification

GATE_RESULT
