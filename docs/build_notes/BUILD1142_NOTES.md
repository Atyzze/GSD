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

On five of dex 195's central laws, all their weights from the four starts a sweep takes, N=1,024, the vector engine, on a cloud machine of two cores with other work beside it. Processor seconds.

| law | halving as before: seconds, runs | as now: seconds, runs, told |
| --- | --- | --- |
| `08fa2a61` | 144.7, 501 | 60.1, 239, 257 |
| `1ed9893f` | 115.8, 512 | 82.3, 494, 54 |
| `06233137` | 248.3, 584 | 187.1, 471, 104 |
| `093da188` | 240.8, 620 | 140.0, 407, 233 |
| `0dd7c475` | 77.3, 371 | 98.6, 332, 85 |
| all five | 826.9, 2,588 | 568.1, 1,943, 733 |

So 31% less processor time over the five, and more of it on one of them: a watched run costs a little more than a plain one, and that law's runs tell few others. Every told run was checked by making it, on other laws and sizes: at N=1,024, 1,523 of
3,010 asked runs of 11 laws were told and none wrong; at N=256, 4,617 of 8,437 and none wrong.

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

## What comes with it

- **1140 and 1141 are released in this build**, their notes beside these (the operator, 2026-12-23 14:41: "finish up all the threads because we had too many hanging at the same time"; at 15:53 yes to one pull request). The number goes from 1139 to 1142.
- **`main` as of 14:15 is in it**, with what the rules turn away (164).
- **`tests/fixtures/committed_readings.json` moved at 1140**, with study 196 closed in `studies.json`.
- `research/side_by_side.py` takes its list of counts from `operations/dex.py`, which had the same one: the first full lane on the three builds together found it set twice.

## What the operator decides

Nothing new.

## Verification

5323 passed, 41 skipped in 3943.17s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.15s (0:03:03)
