**Type: one run of a sweep answers for the weights beside its own, exactly; five seeds of every swept law; two readers for 198's log. No reading of a law moves.**

# Build 1142: a sweep runs less and says more

Asked for on 2026-12-23 at 08:50 (`docs/roadmap/science/known_before_it_runs.md`, "The plan for 1139 and 1140", its first and fourth lines). The last of the ten builds. No schema change; it goes over a running folder, and a sweep under
way there begins again once, since its runs now have other random numbers.

## What changed

- **At zero temperature an edge is exact.** Such a run takes or refuses each move by the sign of what it changes in the energy, and the law enters nowhere else. So one run says between which values of each weight it would be the same run to
  the bit. A sweep does not run those again, and an edge lies between the last value of the one run and the first of the other, not somewhere in a halved step.
- **Every run of a sweep has the law's own random numbers.** They came from the changed law before, so two runs beside each other differed in their luck too.
- **The law as drawn runs on five seeds from every start**, and its page says which starts end more than one way. It decides nothing.
- **`tools/runs_side_by_side.py`** sets the runs of two folders beside each other: 198 makes again, on the vector engine, the runs of the dex's check that 196 made on Rust.
- **`tools/seeds_agree.py`** counts how often the seeds of one start end in different words.

A law's page says how many runs were told by others: "(192 runs, 109 more told by them)".

## Measured

MEASURED

## Code

- `engine_watch/watch.c`, `engine_watch/engine.toml` (new): the vector or the C engine's own source read in whole and unchanged, with two of its calls passed through a few lines. No frozen source moves, no run of the dex is made on it.
  `services/worker/engine_registry.py`: `WATCHES`, `library_of`. `tools/package_release.py` packs the folder.
- `research/watched_runs.py` (new); `research/limit_sweep.py`: `OnEngine`, `closed_in`, `span`, `seeds`; `operations/limit_sweeps.py`: words kept half-way are used only where they were made with the same random numbers.
- `research/side_by_side.py`, `research/seeds_agree.py`, `tools/runs_side_by_side.py`, `tools/seeds_agree.py` (new). `tools/class_limits.py` counts the split starts. `resources/ui/system.js`.
- Tests: `test_a_watched_run_says_between_which_weights_it_stays_the_same.py`, `test_the_limits_of_a_class_are_run_where_paper_does_not_tell_them.py`, `test_the_runs_two_folders_both_made_are_set_side_by_side.py`,
  `test_the_seeds_of_a_start_are_counted_where_they_end_otherwise.py`, page checks named 1138.

## What it does not do

- **Nothing at a finite temperature**, nor for the temperature, the locality or the share of swaps: there a run says little about its neighbours, and they are stepped as before.
- **The stored words "full" and "kept" keep their names.** The plan had them renamed here with their class numbers. Study 198 is about to run, and that would move the numbers of a running folder, so it goes with the first new study after it.

## What the operator decides

Nothing new. Merge 1138 to 1141, then this.

## Verification

GATE_RESULT
