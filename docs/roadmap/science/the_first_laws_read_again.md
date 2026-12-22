# The first laws read again by today's instrument

Status: not built; raised by the operator on 2026-12-20 at 12:54 and 13:09, written down at 1112; waits for their word and for E4D1's code.

**What they asked** (2026-12-20 12:54): "all that work then, it was focused on just 1 law where we thought there was stable spectral
dimension ... our new instrument says what about this old law? and yet its visualusation gave me spectacular output that is what got
me interested in the first place, seeing all these shapes and some structures kept showing up time and time again".

## What is in hand

- **Eight frames of E4D1** (N=3,201, seed 0), rendered by `docs/origins/rr_visualize.py.txt`: the mean degree climbs from 0.80 at
  iteration 1,829,312 to 3.1153 at 29,000,000, and at the end every node has degree 3 (2,832 nodes) or 4 (369); each frame's mean
  degree, recomputed from its histogram's counts at 1112, is the one in its title.
- **The Relational Reality archive of 2026-01-21 to 01-25** (`rr0`, sent on 2026-12-20 at 13:09, the operator's; its engine kept as
  `docs/origins/rr0_engine.py.txt`): a matter field on the nodes, a U(1) field on the edges, and the Hamiltonian mass and quartic terms
  plus an exponential crowding term, hopping through the gauge field, a stress coupling on each edge, the flux around each triangle, an
  edge reward (lambda_E = -0.5) and a degree-squared congestion (mu = 0.01); moves: the field 55%, the gauge 35%, the graph 10%, of which
  99% toggle an edge between two neighbours of one node and 1% toggle any pair. Its temperature is multiplied by 0.9999 at every step,
  so a run is a quench: from 0.20 it is 0.074 after 10,000 steps, 9.1e-6 after 100,000 and 4.1e-10 after 200,000, so nearly all of a
  run of millions of steps is at zero temperature.

## What is not

**E4D1 itself.** The archive names its versions E1, E2, ... by the engine file (`drive.py` keeps each in `runs/E<n>/engine.py`), its
`runs/` folder is empty, and "D1" appears nowhere in its code; the renderer of E4D1 reads `data/<version>/N<N>/S<seed>/` with a
`S<seed>_log.csv` that this archive's driver does not write. And the archive's own last engine is not E4D1's: its render at N=6,400
ends at a mean degree of 12.10 (`renders/N6400/viz_iter_064_000_000.png`), where E4D1 ends at 3.12 with no degree above 4. So E4D1
came from a later version of the project. What would settle it: that version's driver and engine, or E4D1's `data/E4D1/` folder (its
node and edge files carry the graph at each saved iteration).

## What today's instrument would do with it

1. **Its saved graphs read by the four probes**, as any graph of the calibration families is read: d_s, d_V, d_B, d_w at each saved
   iteration, the dimension test's verdict, and the six words where they apply. No law of GSD needs to run for this.
2. **Its graph half as a GSD law**: the edge reward and the degree-squared congestion are in the term pool, the triangle flux is not
   (its fields never entered: `docs/origins/README.md`). Run from the eight starts at equilibrium, it says what the graph terms do alone;
   compared with E4D1's own graphs, what the fields and the quench added.
3. **What its frames already show**, read at 1112 against random graphs of the same degrees (the notes, "The old renderer, read"): at
   iteration 8,975,572 its landmark spectrum has a run of 18 equal eigenvalues where a random graph of its degrees has 2 to 4, so far
   more of its nodes sat in pieces apart from the largest; and its first two MDS axes hold 36% to 41% of the spread in the last four
   frames, where a random graph of its degrees holds 10% to 20%, so its graph is much longer than random: the arms in its spectral panel
   are structure, not noise.
