# Build 1052: the seed spread beside each readout, and the score board at the sizes a push ran

**Type: a metric recorded and a board extended; no vote, no rule moves** (`docs/agent/PLAN_1049.md`, the first half
of its 1053, taking this number while 192's reading waits on the operator's bundle: "As made"; the operator's file
`docs/roadmap/measurements/measurement_register.md`, "Seed spread", item 5 of its order). Made on 1051. No engine, no
schema, no frozen source, no decision rule and no output of a law moves; the score in force is the one that scores
the push's sizes.

## What changed

- **The seed spread** (`graph_scale_dynamics/observability/seed_spread.py`, `gsd-seed-spread-1`), as the operator's
  file defines it: for a readout read on k seeds of a law at a size, s, its standard deviation over the seeds (k - 1
  in the denominator), and r = s / |mean|; for a probe also s over the root mean square of the seeds' own errors.
  Recorded only, no vote.
- **Beside each readout**: a rung row (the bundle's `rungs`) carries each start's `[s, r, k]` for the seven readouts
  a start keeps (`spread`: d_s, d_V, d_B, d_w, mean degree, giant fraction, reach), read from the rung's summary as
  its se times the root of its seeds. The dex keeps no second copy: s is its `per_start` se times the root of k, and
  a reading carries `spread_seeds` only where a readout's k is not the rung's seeds (`seed_spread.of_dex_reading`
  gives the spread back). On the dex of 2026-12-11T09:20:37Z the spreads in full would have added 179 kB.
- **The check, read on a bundle** (`tools/seed_spread.py`): each law, size, start and readout's spread from the
  bundle's `readings` (the four probes with their own errors, the half-volume radius) and `chains` (final and peak
  edges, final mean degree, largest degree, accepted moves, work); and the slope of log s on log N over a law's last
  four sizes (log r for a count that grows with N), a slope at zero or above a red flag to research. A spread at
  rounding's size (below 1e-9, seeds reading a ring alike) is none.
- **The score board reaches the sizes a push ran** (`push_ladder.score_pushed`, once a minute from the push's tick):
  a law on the push list or done with it is scored on its home campaign's board under the score in force, over its
  home sizes and the push's sizes above them (`DecisionStore.law_score` takes the rows), again when the push reads a
  new seed or the engine pass wrote the home score alone. The law page's title, the bundle's `law_score` and the dex's
  claim read that board.
- **The register**: "seed spread" built since 1052 (its references, `spread` and `spread_seeds`).

## Read on the bundle of 2026-12-11T09:22:44Z

`python3 tools/seed_spread.py <bundle>`: 800,472 cells read on two seeds or more, 104,023 series over three sizes or
more. Every metric's spread falls about as a self-averaging quantity's should: the final mean degree's s with a median
slope of -0.59 (12,514 of 13,116 series falling), final edges' r -0.66, peak edges' -0.54, work's -0.70, accepted
moves' -0.51; the largest degree's barely (-0.09, 1,219 of 3,816 flat or rising). The probes fall slower: d_B -0.49,
d_V -0.32, d_s -0.26, d_w -0.17 (flat or rising: 81 of 887, 119 of 708, 198 of 1,154, 223 of 955). **A probe's spread
over seeds is its own error from 1,024 on**: d_s's spread is 1.61 of its error at 64, 1.01 at 1,024, 0.91 at 16,384,
0.79 at 65,536; d_V's 2.31 at 64, 1.00 at 16,384; d_B's and d_w's below one from the first size they read (0.59 to
0.95; d_w 1.13 on the eight cells at 262,144). Certified seeds alone (717,485 cells) give every slope within 0.02. So past 1,024 a third seed tells the probes' reading little the
error bar does not; the metrics keep averaging out.

## The tests

- `tests/unit/test_the_seed_spread_is_carried_beside_each_readout_and_read_on_a_bundle.py`: the spread and its
  relative and error forms; a rung's spread from its summary; the dex's seeds that differ give the rung's spread back;
  a rung row carries it and the dex keeps the seeds that differ; the trend's slope, its words, and a rounding-sized
  spread left out; the reader on a small bundle, all seeds and certified.
- `tests/unit/test_the_score_board_reaches_the_sizes_a_push_ran.py`: a pushed law scored on its home board over every
  size it ran, a home size read at home; once a minute; scored again when the engine pass wrote the home score alone
  or a new seed is read; a law whose home is the push skipped.
- `tests/unit/test_the_measurement_register_names_every_value.py`: the seed spread built, with no vote.

## Verification

5332 passed, 41 skipped in 2337.66s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.60s (0:03:03)
