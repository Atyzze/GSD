# Babe drawn from its first move, at every size

`services/worker/drawn_at_every_size.py` ("phase 4") beside what the studies have. Made 2026-12-25 on build 1152 with `at_every_size.py`; Intel Xeon at 2.1 GHz, one job at a time for the times, both of its two shared cores in use for the rest. The law is `a283415b` at beta 4, from the empty graph.

## One run, CPU seconds, one seed

| nodes | sweeps | the vector engine | phase 2 (study 203) | phase 3 (study 204) | phase 4 |
|---|---|---|---|---|---|
| 64 | 64,000 | 2.11 | 0.21 | 0.20 | 0.09 |
| 256 | 64,000 | 7.30 | 2.57 | 1.14 | 0.24 |
| 1,024 | 64,000 | 29.27 | 30.55 | 5.33 | 0.27 |
| 4,096 | 16,000 | 27.76 | 27.81 | 13.85 | 0.70 |
| 4,096 | 64,000 | | | 17.10 | 0.92 |
| 64 | 1,000,000 | | 0.31 | 0.31 | 0.18 |
| 256 | 1,000,000 | | 7.81 | 2.55 | 1.16 |
| 1,024 | 1,000,000 | | | 8.35 | 0.93 |
| 4,096 | 1,000,000 | | | 26.08 | 3.65 |

A run made whole as study 204 makes it, with its chunks, its checks and its report, to 204's own budget of work (another run on each side, so not the same number of changes):

| nodes | sweeps | phase 3 | phase 4 |
|---|---|---|---|
| 256 | 4,096,000 | 13.1 | 5.4 |
| 1,024 | 2,048,000 | 33.5 | 4.5 |
| 4,096 | 1,024,000 | 111.6 | 10.8 |

65,536 nodes to 1,000 sweeps: 12.5 s, the vector engine 28.3 s. **1,048,576 nodes to 20 sweeps: 42.8 s, the vector engine 32.7 s**: while a third of all tries are taken there is nothing to save, and it is the slower one.

## The same results

7 nodes, all 2,097,152 graphs, 4,000 seeds to 20,000 sweeps (`exact 7 20000 4000`):

| energy | links | the law asks | phase 4 |
|---|---|---|---|
| 10 | 12 | 0.9161 | 0.9175 (+0.3 sigma) |
| 11 | 12 | 0.0671 | 0.0650 (-0.5) |
| 11 | 11 | 0.0168 | 0.0175 (+0.4) |

Beside phase 2 or 3 (`alike`), the distance of the means in sigma:

| nodes | sweeps | seeds | beside | energy | links | squares | triangles |
|---|---|---|---|---|---|---|---|
| 64 | 16,000 | 400 | phase 2 | -1.0 | -1.7 | -1.9 | 0.0 |
| 64 | 16,000 | 2,400 others | phase 2 | +1.3 | +1.8 | +1.8 | -0.6 |
| 64 | 16,000 | 200 others | phase 2 | +1.8 | +1.4 | -0.7 | -2.1 |
| 256 | 16,000 | 300 | phase 3 | +0.9 | +1.4 | -0.7 | +0.2 |
| 1,024 | 4,000 | 80 | phase 3 | +0.2 | +0.4 | +0.4 | +0.6 |

The last way of counting points (change by change) came after all but the third row; it changes no run, only what a point costs.

## Not shown

Whole runs to the sheet at 1,024 nodes and more. Any temperature but beta 4 in the comparison. Another processor.
