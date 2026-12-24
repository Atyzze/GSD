**Type: a new engine for the quiet stretches of a run, switched on. Every run is the run it was, to the last bit.**

# Build 1149: the engine for sheets, switched on

The operator, 2026-12-24 17:49: "interesting asm tricks you can do with the big 512 bit registers to use them as an extra set of cache for the N64 edges [...] these extreme optimizations obviously need its own new engine so we dont risk bricking our current engines and have a direct already built in way to compare them"; 22:18: "id like to be able to start the broad
sweep/study on babe with the latest asm engine and initiate that for tonight before going to sleep".

## What it does

- **The same runs, for a fraction of the cost.** `research/sheet_moves.py` makes the quiet engine's runs to the last bit, to 256 nodes. A change of `a283415b` costs 41 to 47 times less at N=64 and 17 to 18 times less at 256 once the graph has grown; of the triangle law `ad81c988` 34 to 61 and 15 to 20 times. Early at 256, while the graph is still small, 4 to 5 times.
- **A whole run gains less than that**: at N=64 the quiet engine was a third to a half of a run's time, at 256 some three quarters of the one run measured. What is left is the vector engine's part, the probes along the way and the recording.
- **It touches no other engine**, and it is switched on by itself: put 1149 over a folder and its runs go on where they were, faster, to the same end.
- **Every run checks it again, on the machine it runs on.** The first 24 changes are made by both engines. Where they are the same the new one goes on alone; where they are apart, or it cannot be built, or the processor lacks AVX-512, the quiet engine makes the run and the run's report says so (`left_out`). It was built and timed on one Intel sandbox and never ran on the operator's
  machine before this.
- **The log shows it**: `tools/study_202_reading.py` sets the seconds and changes of a run side by side by engine and build.

Built by a session of its own (#177), whose description has the tables, the five formulas and what was not tried.

## Checked

- By its builder: 460 random runs of both laws and laws near them, and four long ones, all equal in every number the run tells; the five formulas on 36,420 random graphs, 6.9 million exchanges, none wrong; seven ways of breaking it, each caught.
- Here, before it was switched on: 150 more random runs on draws of this session's own, 25,007 changes, all equal; and six whole runs of `a283415b` at N=64, from empty, random and cubic, that ended at the same sweep on the same sheet as they did with the quiet engine, in 3 to 23 seconds of a core where they took 6 to 29.
- The switch: a run that changes engines on its way is the quiet engine's run; a sheet engine made to err in five ways is left and the record says so; one that cannot be built is stepped over (`tests/unit/test_the_quiet_engines_stand_in_for_each_other.py`).

## What it does not do

- When a run goes over to the quiet stretch is unchanged. The new engine would pay sooner, but that would make other runs.
- Above 256 nodes, and for laws with `degree_neighbor_gradient`, all is as before.
- **It starts no study.** Asked for tonight and made next: the dex finds by itself how far each parameter of a law can go before what was observed is lost (22:22; `docs/agent/NEXT_BUILD.md`).

## What moved

- New: `research/sheet_moves.c` and `.py`, `services/worker/quiet_engines.py`, `engine_sheet/measured/`, three tests. Changed: `services/worker/quiet_phase.py` (whom it asks), `tools/package_release.py` (`engine_sheet`).
- No committed reading moves: `tests/fixtures/committed_readings.json` is 1148's. No frozen source, no science fingerprint, no schema and no cell of the table changed.

## Verification

5711 passed in 3616.97s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.81s (0:03:03)
