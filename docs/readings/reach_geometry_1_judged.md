# Can the moves reach a geometry: P1 from empty, longer and cooled

Read by `tools/reach_geometry.py judge` from `reach_geometry_1_runs.json` against `graph_scale_dynamics/resources/readings/reach_geometry_criterion_1.json` (committed 2026-12-03T17:44:30Z, before any run of its seeds).

| | prediction | |
|---|---|---|
| R1 | the control as 931 read it: as run, the chain from empty ends below 0.85 of the torus's energy on every seed at both sizes, and the torus given beside it is kept (at least 0.99 of its energy on every seed) | **holds** |
| R2 | longer helps: at beta 2 the median share of the chain from empty rises from 250 to 2,500 to 25,000 sweeps, at both sizes | **holds** |
| R3 | cooling helps beyond length: cooled from beta 0.5 to 2 over 25,000 sweeps, the chain from empty ends above the same 25,000 sweeps at beta 2 (medians), at both sizes | **fails** |
| R4 | no arm reaches the lattice: at neither size does any arm end the chain from empty on every seed at 0.98 or more of the torus's energy with 0.95 or more squares a node | **holds** |
| R5 | it is harder the larger the graph: in the coldest arm the median share falls from 1,024 to 4,096 to 16,384 | **holds** |

## The best end by size

| N | arm | share of the torus's energy | squares a node | reached by |
|---|---|---|---|---|
| 1,024 | cooled to beta 8 | 0.832 | 0.800 | no arm |
| 4,096 | cooled to beta 8 | 0.794 | 0.722 | no arm |
| 16,384 | cooled to beta 8 | 0.732 | 0.637 | no arm |

## Every arm

| arm | N | start | seeds | share of the torus's energy, median (least to most) | at its energy | squares a node | degree 4 | mean degree | d_s (plain) | half-volume radius (plain) |
|---|---|---|---|---|---|---|---|---|---|---|
| as run | 1,024 | from empty | 3 | 0.525 (0.500 to 0.530) | 0 | 0.442 | 96.7% | 4.03 | 4.24 (1.98) | 6.2 (16.0) |
| as run | 1,024 | the torus given | 3 | 1.000 (1.000 to 1.000) | 3 | 1.000 | 100.0% | 4.00 | 1.98 (1.98) | 16.0 (16.0) |
| as run | 4,096 | from empty | 3 | 0.299 (0.295 to 0.301) | 0 | 0.237 | 97.9% | 4.02 | 5.86 (2.12) | 7.4 (32.0) |
| as run | 4,096 | the torus given | 3 | 1.000 (1.000 to 1.000) | 3 | 1.000 | 100.0% | 4.00 | 2.12 (2.12) | 32.0 (32.0) |
| ten times longer | 1,024 | from empty | 3 | 0.744 (0.731 to 0.745) | 0 | 0.649 | 98.6% | 4.01 | 3.98 (1.98) | 7.0 (16.0) |
| ten times longer | 1,024 | the torus given | 3 | 1.000 (1.000 to 1.000) | 3 | 1.000 | 100.0% | 4.00 | 1.98 (1.98) | 16.0 (16.0) |
| ten times longer | 4,096 | from empty | 3 | 0.644 (0.639 to 0.646) | 0 | 0.537 | 99.2% | 4.01 | 5.41 (2.12) | 8.0 (32.0) |
| ten times longer | 4,096 | the torus given | 3 | 1.000 (1.000 to 1.000) | 2 | 1.000 | 100.0% | 4.00 | 2.12 (2.12) | 32.0 (32.0) |
| a hundred times longer | 1,024 | from empty | 3 | 0.784 (0.773 to 0.787) | 0 | 0.703 | 99.2% | 4.01 | 3.86 (1.98) | 7.0 (16.0) |
| a hundred times longer | 1,024 | the torus given | 3 | 0.998 (0.998 to 1.000) | 1 | 0.996 | 100.0% | 4.00 | 1.98 (1.98) | 16.0 (16.0) |
| a hundred times longer | 4,096 | from empty | 3 | 0.748 (0.745 to 0.750) | 0 | 0.649 | 99.5% | 4.01 | 5.28 (2.12) | 8.8 (32.0) |
| a hundred times longer | 4,096 | the torus given | 3 | 1.000 (0.999 to 1.000) | 0 | 0.999 | 100.0% | 4.00 | 2.08 (2.12) | 32.0 (32.0) |
| cooled to beta 2 | 1,024 | from empty | 3 | 0.769 (0.766 to 0.771) | 0 | 0.685 | 99.0% | 4.01 | 3.95 (1.98) | 7.0 (16.0) |
| cooled to beta 2 | 1,024 | the torus given | 3 | 0.764 (0.760 to 0.771) | 0 | 0.692 | 98.6% | 4.01 | 3.87 (1.98) | 7.0 (16.0) |
| cooled to beta 2 | 4,096 | from empty | 3 | 0.714 (0.711 to 0.715) | 0 | 0.617 | 98.8% | 4.01 | 5.27 (2.12) | 8.2 (32.0) |
| cooled to beta 2 | 4,096 | the torus given | 3 | 0.710 (0.703 to 0.716) | 0 | 0.619 | 98.8% | 4.01 | 5.29 (2.12) | 8.5 (32.0) |
| cooled to beta 8 | 1,024 | from empty | 3 | 0.832 (0.829 to 0.838) | 0 | 0.800 | 99.0% | 4.01 | 3.70 (1.98) | 7.2 (16.0) |
| cooled to beta 8 | 1,024 | the torus given | 3 | 0.829 (0.829 to 0.832) | 0 | 0.791 | 98.6% | 4.01 | 3.72 (1.98) | 7.2 (16.0) |
| cooled to beta 8 | 4,096 | from empty | 3 | 0.794 (0.792 to 0.795) | 0 | 0.722 | 99.1% | 4.01 | 5.07 (2.12) | 9.0 (32.0) |
| cooled to beta 8 | 4,096 | the torus given | 3 | 0.792 (0.792 to 0.799) | 0 | 0.729 | 99.1% | 4.01 | 5.08 (2.12) | 9.0 (32.0) |
| cooled to beta 8 | 16,384 | from empty | 1 | 0.732 (0.732 to 0.732) | 0 | 0.637 | 99.4% | 4.01 | refused (1.92) | 10.0 (64.0) |
| cooled to beta 8 | 16,384 | the torus given | 1 | 0.732 (0.732 to 0.732) | 0 | 0.636 | 99.5% | 4.01 | refused (1.92) | 10.0 (64.0) |

What follows, as the criterion committed it: R4 holding: the survey's moves do not bring the chain from empty to P1's lattice at 4,096 even a hundred times longer or cooled, so a law the survey finds growing no dimension is bounded by its dynamics, and the paper says so; replica exchange and a growing N are named as the next ways to sample, outside builds 945 to 953. R4 failing at an arm and size: the moves can reach the lattice there, and the cheapest such arm is offered to the operator as a chain a design could add (the engines run cooling already), after 953. Any prediction failing is named with its numbers and no band is moved.
