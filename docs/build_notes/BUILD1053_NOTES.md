# Build 1053: the course of a run, read at each chunk's end

**Type: a metric recorded along every run; no vote, no rule moves** (`docs/agent/PLAN_1049.md`, the second half of its
1053, taking this number while 192's reading waits on the operator's bundle; the operator's file
`docs/roadmap/measurements/measurement_register.md`, "Readings along the run"). Made on 1052. No engine, no schema, no
frozen source and no decision rule moves: the child reads the graphs the run hands it at each chunk's end, and the
run's bytes are the run's without it (a test).

## What changed

- **The course of a run** (`graph_scale_dynamics/observability/course.py`, `gsd-course-1`). The one-shot doubles a
  run's length chunk by chunk (30, 120, 240, 480 sweeps in a run of the sandbox) and hands the child each chunk's state,
  every start's graph in it (`on_chunk`). The child (`services/worker/child.py`) now reads there the cheap metrics of
  the twin starts' graphs (empty and given): edges, the largest degree, components, the largest component's share and
  cycle rank, the assortativity and, to 16,384 nodes, the diameter's bounds (the census's own functions); past 65,536
  nodes the edges alone. The run's end is the last point. A resumed run keeps the points it had read (they are saved
  with its state).
- **Where it lands**: the run's envelope and compact evidence (`course`: its points, each with sweeps, moves, work and
  the seconds it took); the bundle's chain rows from 4,096 nodes (`course`, the chain's own points); not the dex.
- **The register**: "the course of a run" built since 1053, its cost measured, its reader of one graph
  (`metrics_of`), so it runs over the graph archive too.

## Its cost, measured

A point's metrics of one graph, here, on a random graph of mean degree 6 (the bcc lattice in brackets): 0.009 s at
1,024 (0.008), 0.028 s at 4,096 (0.022), 0.070 s at 16,384 (0.066), 0.19 s at 65,536 (0.16); past 65,536 nothing.
A seed reads two starts at about four chunk ends: 0.22 s at 4,096, 0.56 s at 16,384, 1.5 s at 65,536, against study
192's median engine seconds a seed of 4.7, 22.5 and 39.1 (the bundle of 2026-12-11T09:22:44Z): 2% to 5%, and less of
the run's wall. All eight starts would have cost four times that, 10% to 16% of the engine's time, so the six lattice
starts are left to a replay of an archived run.

## The tests

- `tests/unit/test_the_course_of_a_run_is_read_at_each_chunk_s_end.py`: a point's metrics, the census's own cycle rank
  and diameter, none past their sizes; a chunk's end a point and a save inside a chunk none; the bundle's rows from
  4,096; the compact evidence carries it; the child, run on the eight starts at N=256, reads the twin starts at every
  chunk's end, its last point the record's final edges, and its graphs the run's without the course to the byte; a run
  stopped and resumed keeps its points; a run resumed from a state carrying its course ends on the same bytes.
- `tests/unit/test_the_measurement_register_names_every_value.py`: the new entry's reader answers its keys.

## Verification

5340 passed, 41 skipped in 2394.67s (3 lanes at once); the capacity lane, alone after it: 6 passed in 184.04s (0:03:04)
