# The planted control, judged

Read by `tools/planted_control.py judge` from `planted_control_1_runs.json` against `graph_scale_dynamics/resources/readings/planted_control_criterion.json` (committed 2026-12-01T19:27:00Z, before any run of its seeds).

**The first failure is: neither.**

| | prediction | |
|---|---|---|
| C1 | as drawn, after one chain of 30 sweeps, the share of the target's edges present is within a factor of two of what counting gives, 30 N times the share of moves that are global adds over the number of pairs: 16% at 64, 4.0% at 256, 1.0% at 1,024 (the median over the seeds, at every size, for both graphs) | **holds** |
| C2 | no unwanted edge is held at the end of any step on any seed | **holds** |
| C3 | the square torus is recovered edge for edge on every seed at every size before the survey's budget is spent | **holds** |
| C4 | the random 4-regular graph is recovered edge for edge on every seed at every size before the survey's budget is spent | **holds** |
| C5 | the moves a recovery takes are within a factor of three of what counting gives, the pairs times the harmonic number of the target's edges over the share of moves that are global adds: 64 thousand at 64, 1.3 million at 256, 25 million at 1,024 (the median over the seeds that recover, at every size) | **holds** |
| C6 | the torus recovered at 1,024 on the first seed is read by the probes as the unpermuted torus is: its d_s within 0.1 of the plain torus's on the same probe seed, the same half-volume radius, one component | **holds** |

## Each graph at each size

A run's moves are counted where the harness found the graph whole, at the end of a step, each step a quarter longer than the run so far, and that is what C5 is judged on; the move the last target edge went in is the chain's own record of the last move that lowered its energy.

| graph | N | seeds | recovered | stopped at the budget (whole when stopped) | share present as drawn (counted) | moves where found whole, median (counted) | of the count | the move it came whole, of the count: least, median, most | most of the budget used | unwanted, most |
|---|---|---|---|---|---|---|---|---|---|---|
| square torus | 64 | 10 | 10 | 0 (0) | 14.8% (16.3%) | 57,536 (64,129) | 0.90 | 0.63, 0.85, 1.17 | 0.3% | 0 |
| square torus | 256 | 10 | 10 | 0 (0) | 4.1% (4.0%) | 1,373,952 (1,302,641) | 1.05 | 0.64, 0.98, 1.20 | 5.8% | 0 |
| square torus | 1,024 | 10 | 10 | 3 (3) | 0.9% (1.0%) | 26,212,352 (25,152,529) | 1.04 | 0.77, 0.92, 1.11 | 100.0% | 0 |
| random 4-regular | 64 | 10 | 10 | 0 (0) | 15.2% (16.3%) | 89,920 (64,129) | 1.40 | 0.80, 1.15, 1.31 | 0.3% | 0 |
| random 4-regular | 256 | 10 | 10 | 0 (0) | 4.1% (4.0%) | 1,373,952 (1,302,641) | 1.05 | 0.72, 0.95, 1.23 | 5.8% | 0 |
| random 4-regular | 1,024 | 3 | 3 | 2 (2) | 1.0% (1.0%) | 32,038,400 (25,152,529) | 1.27 | 0.83, 1.08, 1.18 | 100.0% | 0 |

At N=1,024 the engine stopped 3 of the square torus's 10 runs when the seed's budget was spent, 3 of them with the graph already whole: the engine does not know the target and runs on to the end of its step.

At N=1,024 the engine stopped 2 of the random 4-regular's 3 runs when the seed's budget was spent, 2 of them with the graph already whole: the engine does not know the target and runs on to the end of its step.

## Which moves built the target, and the chain beside it

Every move the chain from empty took that lowered its energy, over the seeds; and the seed's second chain, from a random graph of mean degree 8, under the same energy and inside the same budget.

| graph | N | target edges, all seeds | put in by a global add | by a local add | by a swap | swaps taken at no change | the second chain whole, of seeds | its most missing | its most unwanted |
|---|---|---|---|---|---|---|---|---|---|
| square torus | 64 | 1,280 | 1,280 | 0 | 0 | 225 | 8 of 10 | 3 | 0 |
| square torus | 256 | 5,120 | 5,120 | 0 | 0 | 726 | 7 of 10 | 2 | 0 |
| square torus | 1,024 | 20,480 | 20,480 | 0 | 0 | 2,577 | 7 of 10 | 1 | 0 |
| random 4-regular | 64 | 1,280 | 1,234 | 46 | 0 | 13 | 9 of 10 | 1 | 0 |
| random 4-regular | 256 | 5,120 | 5,077 | 43 | 0 | 17 | 9 of 10 | 1 | 0 |
| random 4-regular | 1,024 | 6,144 | 6,129 | 15 | 0 | 5 | 2 of 3 | 1 | 0 |

The local move toggles the edge between two neighbours of one node, so the only target edge it can put in is one that closes a triangle, and the square torus has none. A swap takes two edges a-b and c-d and puts a-c and b-d, or a-d and b-c, in their place; on a target full of squares it trades two sides of a square for the other two at no change of energy.

## By count alone, at the survey's sizes from the largest run (not run above it)

The count that C5 tests, carried to the survey's larger sizes for a target of 2N edges, with the work a move cost at the largest size run (6,865 units, each of the seed's two chains). A projection from a count that held where it was tested, not a measurement.

| N | moves from empty to the whole target | sweeps | chains as drawn, of 30 sweeps | the survey's budget for a seed | budgets a recovery would take |
|---|---|---|---|---|---|
| 1,024 | 25,152,529 | 24,563 | 819 | 400,000,000,000 | 0.86 |
| 4,096 | 470,795,850 | 114,940 | 3,831 | 400,000,000,000 | 16 |
| 16,384 | 8,623,385,929 | 526,330 | 17,544 | 2,000,000,000,000 | 59 |
| 65,536 | 155,410,084,122 | 2,371,370 | 79,046 | 24,000,000,000,000 | 89 |
| 262,144 | 2,765,468,207,635 | 10,549,424 | 351,647 | 96,000,000,000,000 | 395 |
| 1,048,576 | 48,709,692,065,332 | 46,453,182 | 1,548,439 | 290,000,000,000,000 | 2,306 |

The torus recovered at N=1,024 on seed 92301, read by the probes: d_s 2.025, half-volume radius 16; the unpermuted torus on the same probe seed: d_s 1.989, radius 16.

## What this control can say, and what it cannot

The target is one labelled graph: of all the pairs of nodes exactly 2N are right, and the energy says nothing of a pair until it is tried. A proposal that does not know the labels has to find a node's first right edge by drawing pairs, so the count above is the price of a labelled target and not of a geometry. P1 asks for less: every torus on every labelling lowers its energy alike. A failure here names what the moves and the budget cannot reach where the landscape gives no slope; it does not say a law cannot make a torus of its own, and holding here does not say that one can.

What follows, as the criterion committed it: neither: P1 is run from empty and from tori damaged more and more at matched budgets, to find how much of a torus the law must be given before it keeps and mends it. The move set: the proposal that fails is named and a remedy is put to the operator before any study leans on a law that must grow from empty. The probes: the reading that differs is named and the instrument's known answers are read again.
