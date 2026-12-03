# The laws that clear a damage, run longer and larger

Read by `tools/healing_longer.py judge` from `healing_longer_1_runs.json` against `graph_scale_dynamics/resources/readings/healing_longer_criterion.json` (committed 2026-12-03T09:17:16Z, before any run of its seeds), on the 9 pairs of a law and a lattice that 940 and 926 found clearing a damage nearer the lattice than the damage put it.

**Failing: K3, K4, K6.**

| | prediction | |
|---|---|---|
| K1 | no pair mends, at either damage, at any size or length: no law puts the edges taken out back | **not read** |
| K2 | an edge taken out comes back only by lottery: over the nine pairs where anything moved, the median share of the edges taken out that are back is at most 0.2, at each damage, at each size and length | **holds** |
| K3 | the clearing holds with time: each of the eight pairs that cleared a damage of 1 in 256 at 250 sweeps clears it at 2,500 too, at 4,096 nodes, ending nearer the lattice than the damage put it | **fails** |
| K4 | and with size: each of the eight clears it so at 16,384 nodes, at 250 sweeps and at 2,500 | **fails** |
| K5 | the control does not heal: P1 from the square lattice neither mends nor clears, at either damage, at any size or length | **holds** |
| K6 | time and size do not heal a heavy damage: none of the eight ends nearer the lattice than the damage put it at 1 in 16, at any size or length | **fails** |

## Read so

Of the 8 pairs that cleared 1 in 256 at 250 sweeps, still clearing it nearer the lattice than the damage put it: 3 at 4,096 nodes and 2,500 sweeps, 8 at 16,384 nodes and 250 sweeps, 4 at 16,384 nodes and 2,500 sweeps; in every arm, S182-C5-G571 on square, S184-Z21-G0 on bcc. None of the 56 cells read mends. 4 cells were not read, their damaged start not begun within the seed's budget of work: S178-C15-G2194 on bcc at 1 in 256 (4,096 nodes, 2,500 sweeps), S182-C5-G616 on triangular at 1 in 16 (4,096 nodes, 2,500 sweeps), S178-C15-G2194 on bcc at 1 in 16 (4,096 nodes, 2,500 sweeps), S178-C15-G2194 on bcc at 1 in 16 (16,384 nodes, 2,500 sweeps).

## Each pair

Each cell: the word on the medians over the seeds, how far the damaged end lies from the whole start's end of the damage put (1 as far as the damage put it, 0.5 the edges put in gone, 0 mended), the median share of the edges taken out that are back, and whether the probes read the first seed's damaged end as the whole start's. The first column is 940's run (926's, for a pair 940 did not hold) at 4,096 nodes and 250 sweeps on seeds 94001 to 94003; the others are this criterion's, on seeds 94101 to 94103.

| law | zone | lattice | damage | 4,096 nodes, 250 sweeps (before) | 4,096 nodes, 2,500 sweeps | 16,384 nodes, 250 sweeps | 16,384 nodes, 2,500 sweeps |
|---|---|---|---|---|---|---|---|
| S178-C11-G520 | 37 | bcc | 1 in 256 | clears 0.56, 1.6% back, read whole (940) | eases 0.54, 14.1% back, read whole | clears 0.59, 0.4% back, read whole | clears 0.61, 4.7% back, not read whole |
| S178-C11-G520 | 37 | bcc | 1 in 16 | collapses 5.01, 0.1% back, not read whole (940) | collapses 5.97, 0.3% back, not read whole | collapses 4.88, 0.0% back, not read whole | collapses 5.24, 0.0% back, not read whole |
| S178-C15-G2194 |  | bcc | 1 in 256 | clears 0.55, 0.0% back, read whole (926) | not read: not begun within the budget | clears 0.58, 0.4% back, read whole | clears 0.58, 0.8% back, read whole, stopped by the budget at 1,143 sweeps on 3 of 3 seeds |
| S178-C15-G2194 |  | bcc | 1 in 16 | not run | not read: not begun within the budget | spreads 2.23, 0.2% back, not read whole | not read: not begun within the budget |
| S181-C5-94ec1d35 |  | bcc | 1 in 256 | clears 0.59, 3.1% back, read whole (926) | eases 0.60, 17.2% back, read whole | clears 0.58, 0.0% back, read whole | eases 0.97, 5.9% back, read whole |
| S181-C5-94ec1d35 |  | bcc | 1 in 16 | not run | collapses 6.13, 0.1% back, not read whole, stopped by the budget at 2,500 sweeps on 1 of 3 seeds | collapses 4.90, 0.0% back, not read whole | collapses 5.29, 0.1% back, not read whole |
| S182-C5-G229 | 7 | bcc | 1 in 256 | clears 0.95, 3.1% back, read whole (940) | eases 0.97, 21.9% back, read whole | clears 0.99, 0.4% back, read whole | spreads 1.02, 5.5% back, read whole |
| S182-C5-G229 | 7 | bcc | 1 in 16 | spreads 1.98, 3.6% back, not read whole (940) | spreads 4.37, 9.7% back, not read whole | spreads 1.83, 2.8% back, not read whole | spreads 2.62, 6.7% back, not read whole |
| S182-C5-G526 | 46 | square | 1 in 256 | clears -0.01, 0.0% back, not read whole (940) | clears 0.53, 6.2% back, not read whole | clears 0.64, 0.0% back, not read whole | spreads 2.05, 3.1% back, not read whole |
| S182-C5-G526 | 46 | square | 1 in 16 | clears 1.14, 0.6% back, not read whole (940) | clears 0.38, 1.4% back, not read whole | clears 1.02, 0.2% back, not read whole | clears 1.19, 1.3% back, not read whole |
| S182-C5-G571 | 68 | square | 1 in 256 | clears 0.19, 0.0% back, read whole (940) | clears -0.37, 6.2% back, not read whole | clears 0.50, 0.0% back, not read whole | clears 0.43, 1.6% back, read whole |
| S182-C5-G571 | 68 | square | 1 in 16 | clears 1.39, 0.6% back, not read whole (940) | clears 0.94, 1.0% back, not read whole | clears 1.28, 0.1% back, not read whole | clears 1.30, 0.5% back, not read whole |
| S182-C5-G616 | 40 | triangular | 1 in 256 | spreads 1.05, 0.0% back, not read whole (940) | fills -5.40, 14.6% back, not read whole, stopped by the budget at 2,301 sweeps on 3 of 3 seeds | clears 1.60, 5.2% back, not read whole | fills -2.30, 11.5% back, not read whole |
| S182-C5-G616 | 40 | triangular | 1 in 16 | clears 0.87, 1.3% back, not read whole (940) | not read: not begun within the budget | clears 0.97, 1.6% back, not read whole | fills -3.71, 3.7% back, not read whole, stopped by the budget at 1,624 sweeps on 3 of 3 seeds |
| S184-Z21-G0 | 22 | square | 1 in 256 | clears 0.18, 0.0% back, read whole (940) | clears 1.02, 6.2% back, not read whole | clears 0.59, 0.0% back, not read whole | spreads 1.13, 0.0% back, not read whole |
| S184-Z21-G0 | 22 | square | 1 in 16 | spreads 1.41, 0.4% back, not read whole (940) | clears 0.97, 1.0% back, not read whole | clears 1.19, 0.1% back, not read whole | clears 1.22, 0.8% back, not read whole |
| S184-Z21-G0 | 22 | bcc | 1 in 256 | clears 0.56, 1.6% back, read whole (940) | clears 0.53, 12.5% back, read whole | clears 0.55, 0.0% back, read whole | clears 0.53, 1.2% back, read whole |
| S184-Z21-G0 | 22 | bcc | 1 in 16 | clears 2.71, 0.2% back, not read whole (940) | spreads 3.63, 1.3% back, not read whole | clears 2.66, 0.1% back, not read whole | spreads 2.99, 0.3% back, not read whole |
| P1 (the control) |  | square | 1 in 256 | spreads 1.57, 0.0% back, not read whole (940) | spreads 1.75, 15.6% back, not read whole | spreads 1.57, 0.8% back, not read whole | spreads 1.46, 3.9% back, not read whole |
| P1 (the control) |  | square | 1 in 16 | spreads 3.28, 0.6% back, not read whole (940) | spreads 5.96, 1.2% back, not read whole | spreads 2.87, 0.3% back, not read whole | spreads 4.06, 0.5% back, not read whole |

## Edges taken out that came back

The median share of the edges taken out that are back at the end, over the pairs where anything moved (the control not counted): 4,096 nodes, 2,500 sweeps: 12.5% at 1 in 256, 1.0% at 1 in 16; 16,384 nodes, 250 sweeps: 0.0% at 1 in 256, 0.1% at 1 in 16; 16,384 nodes, 2,500 sweeps: 2.3% at 1 in 256, 0.5% at 1 in 16.

## The probes, on the first seed

d_s and the half-volume radius of the whole start's end, then of the damaged end.

| law | lattice | damage | 4,096, 2,500: d_s | radius | 16,384, 250: d_s | radius | 16,384, 2,500: d_s | radius |
|---|---|---|---|---|---|---|---|---|
| S178-C11-G520 | bcc | 1 in 256 | 2.97 / 2.96 | 10.00 / 10.00 | 3.05 / 3.07 | 16.00 / 16.00 | 3.05 / 2.96 | 16.00 / 16.00 |
| S178-C11-G520 | bcc | 1 in 16 | 2.97 / 1.01 | 10.00 / 7.92 | 3.05 / 0.97 | 16.00 / 19.58 | 3.05 / 1.08 | 16.00 / 9.17 |
| S178-C15-G2194 | bcc | 1 in 256 | none / none | none / none | 3.05 / 3.04 | 16.00 / 15.93 | 3.05 / 3.04 | 16.00 / 16.00 |
| S178-C15-G2194 | bcc | 1 in 16 | none / none | none / none | 3.05 / 3.51 | 16.00 / 12.82 | none / none | none / none |
| S181-C5-94ec1d35 | bcc | 1 in 256 | 2.97 / 3.00 | 10.00 / 10.00 | 3.05 / 3.03 | 16.00 / 15.93 | 3.05 / 3.04 | 16.00 / 16.00 |
| S181-C5-94ec1d35 | bcc | 1 in 16 | 2.97 / 0.99 | 10.00 / 5.92 | 3.05 / 0.96 | 16.00 / 14.29 | 3.05 / 0.97 | 16.00 / 8.79 |
| S182-C5-G229 | bcc | 1 in 256 | 2.97 / 2.92 | 10.00 / 10.00 | 3.05 / 3.01 | 16.00 / 16.00 | 3.05 / 3.03 | 16.00 / 15.93 |
| S182-C5-G229 | bcc | 1 in 16 | 2.97 / 2.73 | 10.00 / 8.00 | 3.05 / 2.81 | 16.00 / 9.50 | 3.05 / 3.08 | 16.00 / 9.68 |
| S182-C5-G526 | square | 1 in 256 | 1.65 / 1.51 | 28.62 / 30.33 | 1.97 / 1.94 | 58.96 / 58.96 | 2.00 / 2.02 | 49.21 / 50.00 |
| S182-C5-G526 | square | 1 in 16 | 1.65 / 1.01 | 28.62 / 21.92 | 1.97 / 2.04 | 58.96 / 57.14 | 2.00 / 1.67 | 49.21 / 65.32 |
| S182-C5-G571 | square | 1 in 256 | 2.03 / 2.04 | 27.75 / 28.29 | 1.90 / 1.92 | 61.14 / 61.04 | 2.00 / 1.96 | 54.46 / 54.36 |
| S182-C5-G571 | square | 1 in 16 | 2.03 / 1.36 | 27.75 / 44.33 | 1.90 / 2.00 | 61.14 / 67.11 | 2.00 / 1.89 | 54.46 / 61.71 |
| S182-C5-G616 | triangular | 1 in 256 | none / none | 2.50 / 2.67 | 1.23 / 1.25 | 147.46 / 96.58 | none / none | 2.50 / 2.71 |
| S182-C5-G616 | triangular | 1 in 16 | none / none | none / none | 1.23 / 0.85 | 147.46 / 15.21 | none / none | 2.50 / 5.04 |
| S184-Z21-G0 | square | 1 in 256 | 2.00 / 2.04 | 26.21 / 27.12 | 1.90 / 1.92 | 60.86 / 59.04 | 1.97 / 1.89 | 53.64 / 53.36 |
| S184-Z21-G0 | square | 1 in 16 | 2.00 / 1.37 | 26.21 / 47.25 | 1.90 / 1.96 | 60.86 / 61.14 | 1.97 / 1.86 | 53.64 / 64.71 |
| S184-Z21-G0 | bcc | 1 in 256 | 2.97 / 2.98 | 10.00 / 10.00 | 3.05 / 3.08 | 16.00 / 15.46 | 3.05 / 3.10 | 16.00 / 16.00 |
| S184-Z21-G0 | bcc | 1 in 16 | 2.97 / 2.50 | 10.00 / 13.75 | 3.05 / 3.26 | 16.00 / 16.36 | 3.05 / 3.25 | 16.00 / 18.54 |
| P1 (the control) | square | 1 in 256 | 1.93 / 2.40 | 32.00 / 17.04 | 1.92 / 2.99 | 61.57 / 21.54 | 1.82 / 2.86 | 61.00 / 22.14 |
| P1 (the control) | square | 1 in 16 | 1.93 / 4.83 | 32.00 / 8.88 | 1.92 / none | 61.57 / 10.14 | 1.82 / none | 61.00 / 10.25 |

Every run is called as a survey's job is, under its cap of mean degree and its budget of work for a seed at its size. 4,096 nodes, 2,500 sweeps: 30 runs, 7 stopped by the budget, 0 not read, the whole start at the cap in 0; 16,384 nodes, 250 sweeps: 30 runs, 0 stopped by the budget, 0 not read, the whole start at the cap in 0; 16,384 nodes, 2,500 sweeps: 30 runs, 6 stopped by the budget, 0 not read, the whole start at the cap in 0.

What follows, as the criterion committed it: K1 failing: a law that mends is the first found; its pair is run at 65,536 nodes before anything more is said of it, and its zone is put to the operator. K3 and K4 holding: clearing a light damage is a property of these laws on these lattices at the sizes and lengths a host runs, and a column of the healing board goes on the Top page's leaderboard once the operator has read this. K3 or K4 failing: each pair that stops clearing is named, clearing at 250 sweeps is said to be a passing state of it and not a property, and the board stays off the pages. K6 failing: a law that heals a heavy damage given time or room is named with its numbers for the operator. K2 or K5 failing: each is named with its numbers and no band moves.
