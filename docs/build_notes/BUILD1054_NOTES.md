# Build 1054: the healing of a law's own space, built and priced

**Type: an experiment's harness, its criterion committed before its known answers ran, and its price; no vote,
nothing on the host moves** (`docs/agent/PLAN_1049.md`, its 1054; the operator's file
`docs/roadmap/measurements/measurement_register.md`, "The healing experiment"; the operator's answers 3 and 4). Made
on 1053. No engine, no schema, no frozen source, no decision rule and no output of a law moves; nothing runs on the
host: the harness and its tool run here.

## What changed

- **The harness** (`graph_scale_dynamics/research/own_space_healing.py`, `gsd-own-space-healing-1`). A law's own end
  state and a damaged copy of it are each run on by the law as a declared start, on the same seed and so on the same
  random streams (the chain from empty held to no room): 250 sweeps, then on to 2,500 from the short run (the long arm
  is the straight run of 2,500 to the byte, on python and rust). The damages are the operator's: scattered, 1 in 256 or
  1 in 16 of the edges rewired as the earlier screens did; local, the edges inside a ball of whole shells around a node
  the seed draws, the ball holding 1 in 256 or 1 in 16 of the nodes. Ten readouts at the start, at 250 and at 2,500:
  mean degree, the largest component's share, triangles and squares per node, the mean edge curvature, the half-volume
  radius, d_s, d_V, d_B, d_w.
- **The words**, over a law's seeds at a size and damage: each readout's difference between the damaged and the
  undamaged run, counted in the pooled seed spread of the two runs' ends, the largest over the readouts every seed
  read; collapses (the largest component under half the undamaged run's), frozen (nothing moved, where the damage took
  something out), restores (within two spreads), eases (nearer than the damage put it), spreads (farther); and the
  length by which it restored. The spread is pooled over both runs' seeds, so three seeds a side give four degrees of
  freedom, not two. Recorded, no vote.
- **Its criterion, committed before its seeds ran** (`own_space_healing_criterion.json`, 14:36Z): K0, nothing taken
  out reads the same bytes on two laws; K1, the ideal gas (energy 6 an edge at beta 1, its own state grown from empty)
  restores every damage by the long arm at 1,024 and 4,096 (one cell of eight may miss); K2, P1 at beta 2 does not
  restore 1 in 16 of the square torus rewired in 250 sweeps (924: none of 320 came back). **It failed one check as
  written**: K2's K0, nothing taken out of the torus P1 keeps whole, read "frozen" at a distance of exactly 0, since
  the harness gave frozen before restores and a law that moves nothing leaves an undamaged copy unchanged. Every other
  check held: K1 restored all eight cells (distances 0.14 to 0.91 spreads), K2 spread (486 and 2,809). Criterion 1 is
  kept as it was with its judgement (`own_space_healing_1_judged.json`); the harness is mended (frozen only where the
  damage took something out) and criterion 2 (`own_space_healing_criterion_2.json`, 15:16Z) asks the same on new seeds.
- **Criterion 2 holds every check** (`own_space_healing_2_judged.json`): nothing taken out reads the same bytes on
  both laws (distance 0); the ideal gas restores all eight cells by the long arm (0.22 to 0.71 spreads), and already by
  250 sweeps; P1 spreads the torus's 1 in 16 rewiring (645 and 3,675). Two things the runs show of the harness: a
  scattered damage of the gas is not even seen (its own space is random, rewired or not: the damage puts it 0.2 to 0.8
  spreads away), where a hole is (3.5 at 1,024); and a readout every undamaged seed reads alike (the gas's largest
  component, whole at 4,096) counts any difference as unbounded (capped at 10^9), so a hole that cuts nodes off is
  seen at once.
- **The register**: "healing of the law's own space" built since 1054, its criterion named.

## Its price

On the classed laws of the folder's dex of 2026-12-11T14:56:19Z (309 laws, 2,233 starts their certified seeds moved,
three seeds each; a move costing at a size the law did not run what it cost at the largest it ran), five continuations
of 2,500 sweeps a start and seed: **17 core-hours at 4,096 and 79 at 16,384 in the engine**. The readings cost far
more: 15 a start and seed, each 8 s at 4,096 and 19 s at 16,384 as measured here beside the release's lanes, the four
probes 98% of it (the census and the curvature 0.1 s at 4,096): **240 core-hours at 4,096 and 609 at 16,384 in all**.
Reading the probes only at the start and the long arm's end would take a third off; reading them at the long arm alone,
two thirds. Which, and where it runs, is the next question: the host holds the archive, and the fleet takes no healing
job yet.

## The tests

- `tests/unit/test_the_healing_of_a_law_s_own_space_reads_its_damage_against_its_undamaged_run.py`: a local damage
  takes out the edges inside a ball of whole shells, drawn by the seed, a scattered one rewires its share; the five
  words in seed spreads; a readout a seed could not read left out and said; the pooled spread; a graph and its copy run
  on the same streams, the long arm the short one run on; a run of one start reads every damage at each length; the
  price; each criterion kept as committed, criterion 1's failure with it; an undamaged copy of a state the law keeps
  exactly restores and is not frozen; the judge.
- `tests/unit/test_the_measurement_register_names_every_value.py`: the healing entry built at 1054.

## Verification

311 passed in 148.04s (fast lane, 53 test files); the capacity lane, alone after it: 6 passed in 183.72s (0:03:03)
