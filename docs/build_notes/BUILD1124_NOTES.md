**Type: speed and words: a run no longer waits for a new Python to start, study 195 is read to its end, and "frozen" is said only of a start that moved nothing. No output of a law moves.**

# Build 1124: labels that say what was measured, and 195's reading

Approved by the operator on 2026-12-21 at 16:27 (`docs/ROADMAP.md`, "Planned builds, in order", item 3). No schema change: 1124 opens a folder of 1123.

## Study 195, read to its end

`tools/study_195_reading.py` on the bundle of 2026-12-21 15:33, against the criterion committed at 1107, before the study started
(`resources/readings/study_195_reading.json`):

| bar | holds | what was found |
|---|---|---|
| T1, no member differs from its record | yes | 0 of 754 laws differ on a chain of the same seed and length, 545 of them matched to 65,536 |
| T2, no archived law runs | yes | 0 of 306 |
| T3, the run-length floor holds | yes | 0 of 8,054 seeds missed it; 293 ended short of the longest smaller run, each as the rule allows |
| T4, no seventh word | yes | none |
| T5, read at 65,536 | yes | 654 members from at least one start (bar 619), 404 from all eight (bar 402) |
| T6, read again by a space probe at 4,096 or above | yes | 634 (bar 616) |
| T7, every chain carries its counts and they add up | yes | 99,403 chains, 0 broken |
| T8, every stored mean is its seeds' | yes | 45,407 means and errors, 0 differ; 69 could not be judged |

- 100 members ended below 65,536: 76 because a size could not be certified, 23 because it would have cost more than its budget, and one, law
  679b013f2996, parked at 64 for making no work. The operator counts that one as ended (16:27), and both readers now do.
- Scored, judging nothing: by the richer words, each law read at the largest size it reached, 340 of 718 laws would have another class than they have; 139 of
  them have none now and would get one. The degree predictor is within 0.05 on 63 of 63 readings, the worst 0.018 off.
- **Not read**: who leaves the dex against dex 194, because that dex is not at hand here (`tools/landscape.py <dex 194> <dex 195>` on the host says it).

So the dex 195's folder wrote is the dex. `tests/fixtures/committed_readings.json` moved: the reading pinned, 195's entry in `studies.json` closed.

## A run's child comes from a process that is ready

Measured on a fresh folder here, study 193's design, two slots, 64 nodes, the same way on both builds:

| | 1123 | 1124 |
|---|---|---|
| a run's attempt, on average (the least) | 1.28 s (0.76 s) | 0.70 s (0.28 s) |
| its chain | 0.05 s | 0.10 s |
| a run's probes, on average (the least) | 0.96 s (0.76 s) | 0.33 s (0.22 s) |

1124 ran 327 runs and probed 326 in six minutes. What is left beside the chain is the worker's own work around it: the job's files, the floor, the
database. At 1,024 nodes and above the chain is most of a run.


- `operations/ready_children.py`: every worker keeps one process with both children's modules loaded and forks one child a run. The child is a process of
  its own as before: its own session, output, CPUs and memory, killed the same way, ended with its run. btop shows it as "sim N64" or "probe N4096".
- The worker and the analyzer hear of its end at once; they looked every quarter of a second.
- The check that the program on the disk is the one a run was started from reads again only the files whose size or time changed
  (`version.source_fingerprint`): the same digest, 16 ms where it took 240 to 370 ms, five times a run.

## Words that say what was measured

- **"Frozen, not one edge changed" was said wherever the number of edges ended as it began.** In 195 it was said of 926 of 3,729 cells whose chains did
  accept moves. Now three words, each from what a run records (`observability/doubling.py`, `gsd-doubling-2`): no move accepted; the count unchanged;
  rearranged, where the count stayed and the pieces, loops, degrees or kept edges did not.
- **A longer run is asked only of a start that has not run that long** (`DecisionStore.enqueue_seeds`). 31 runs of 195 were asked again at a length they had
  already run, made no move and were refused, though certified before.

## The frozen sources

Moved: the readers `tools/study_194_reading.py` and `tools/study_195_reading.py` (a law parked for making no work has ended, on the operator's word). The
freeze is re-anchored. No engine, probe, score or decision source moved.

## What the operator decides

Nothing new.

## Verification

5755 passed, 41 skipped in 3829.53s (3 lanes at once); the capacity lane, alone after it: 6 passed in 184.52s (0:03:04)
