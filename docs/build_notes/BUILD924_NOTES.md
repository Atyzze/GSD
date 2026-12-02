# Build 924: the lattice law from damaged tori, and its temperature profile

**Type: a research build: one harness, one criterion committed before its runs, the runs judged**, the second
half of the planted control the operator sent on 2026-12-01 13:32 ("P1 from empty and from progressively damaged
tori at matched budgets") and what 923's criterion said follows. Made on 923. No frozen source is touched and no
reading, score, kind, gate or decision of any law moves. Study 183 runs on 916 and is not touched.

## What it found

**The criterion does not pass: seven of nine predictions hold, D1 and D8 fail**, both on a whole torus caught a
few edges from whole at beta 2 (`docs/readings/damaged_torus_1_judged.md`). No band is moved.

P1's law, whose lowest energy is the square torus, was run from empty, from the torus whole, and from the torus
with 1 in 256, 1 in 64, 1 in 16, 1 in 4 and all of its edges taken out and as many put between random pairs;
every start the same sweeps; at 1,024, 4,096 and 16,384; by the law's own moves and by the engines' local walk;
at beta 1, 2, 4, 8 and at zero temperature. Five seeds named beforehand, 90 runs.

1. **It keeps a torus it is given whole, from beta 2 to zero, and melts it at beta 1** (D2 holds; D1 fails by
   one cell). Edge for edge on 15 of 15 runs at beta 4, 8 and zero. At beta 2 on 13 of 15 runs at 250 sweeps
   and 7 of 10 at 2,500, the others one to four edges away; at beta 1 a median of 8,880 edges differ at 4,096,
   more than the torus has, and the energy is a quarter of the torus's.
2. **It mends nothing** (D3 and D4 hold). Of 320 chains started from a torus with 1 in 256 to 1 in 4 of its
   edges rewired, none ended at the torus's energy, by either way of moving, at any temperature from beta 2 to
   zero, at 250 sweeps or 2,500. The lightest damage grows: 16 edges differing become 25 at 1,024, 64 become
   100 at 4,096, 256 become 408 at 16,384, and ten times the sweeps does not bring them back (40 at 1,024, 92 at
   4,096). About half of the damage's energy is undone: 0.951 of the torus's energy at the start, 0.972 to 0.981
   at the end, at every size and from beta 2 to zero.
3. **The damage spreads, and a quarter rewired is all forgotten** (D5 and D6 hold). From 1 in 16, by the law's
   own moves, the edges that differ grow three to four times in 250 sweeps and six to eight times in 2,500. At 2,500 sweeps the start
   with a quarter rewired, the start with every edge rewired and the chain from empty end at the same energy:
   0.747, 0.743 and 0.746 of the torus's at 1,024, and 0.646, 0.638 and 0.640 at 4,096.
4. **From empty it does not get there, and less so the larger the graph** (D7 holds): 0.52, 0.29 and 0.12 of the
   torus's energy at 1,024, 4,096 and 16,384 after 250 sweeps; 0.75 and 0.64 after 2,500.
5. **The local walk moves the labels, not the geometry, and mends no better** (D9 holds). At beta 2 it leaves a
   whole torus with 48, 180 and 714 edges differing by label at the three sizes, at 0.998 or more of the torus's
   energy and read by the probes as the plain torus. From a damaged torus it ends farther by label and no
   nearer by energy than the law's own moves.
6. **The probes see damage long before the energy does** (D8 fails on its first clause, holds on the rest). With
   1 in 256 rewired the energy is 0.97 of the torus's at every size, while the half-volume radius is 11.9 of 16
   at 1,024, 16.5 of 32 at 4,096 and 21.3 of 64 at 16,384, and d_s reads 2.23, 2.37 and 2.97.

**The two failures, exactly.**
- **D1**: at beta 2, 2,500 sweeps, 1,024 nodes, two of five seeds ended with 4 edges differing where the band
  allowed 2: a swap of two torus edges for two others, 4 above the torus's energy of -4,096, every node still at
  degree 4. The trials had shown at most one edge; a swap moves four at once.
- **D8**: at 16,384 the first seed's whole torus ended with one extra edge of 32,768, and the probes read its
  half-volume radius at 61.8 beside the plain torus's 64.0, where the band was 1. The prediction took a whole
  torus's end for the plain torus; one edge is enough for the probes to tell them apart.

**What it says.** How much of a torus must this law be given before it keeps it: all of it. Before it mends
what is missing: no amount that was run; 255 parts in 256 are not enough. So P1 is a keeper and not a maker, by
either way of moving, and with 923 the picture of "the trap from empty" is whole: the moves can reach a torus
only by a lottery the budget pays for to 1,024, and the law's own slope leads to a glass of squares, at three
quarters of the torus's energy at 1,024 after 2,500 sweeps and less the larger the graph. What was not run: a single rewired edge; any
law but P1; the walk as the way a chain from empty moves.

## What changed

- `graph_scale_dynamics/research/damaged_torus.py`: the harness. The engine a worker resolves on the host runs
  P1's law once a seed, the chain from empty and one chain from each start of the ladder; a start is the plain
  torus with a share of its edges rewired by the seed; each end is read for the edges that differ from the
  torus, its energy beside the torus's, its squares and nodes of degree 4, and on the ladder's first seed by
  the probes. `checks` holds the nine predictions and says where each fails.
- `tools/damaged_torus.py`: `run` (a run already in the file is not run again) and `judge`.
- `graph_scale_dynamics/resources/readings/damaged_torus_criterion.json`, committed at 00:08:26Z on 2026-12-02
  (`d2530b2`), its runs started by the next command; `damaged_torus_1_runs.json`, the 90 runs as the tool wrote them;
  `damaged_torus_1_judged.json` and `docs/readings/damaged_torus_1_judged.md`.
- `tests/fixtures/committed_readings.json` gains four lines and loses none: those four files, pinned by their
  hashes. No line of it that was there changed.
- `tests/unit/test_the_lattice_law_is_run_from_tori_damaged_more_and_more.py`: seven tests that run the harness:
  the damage, the torus's squares, degrees and energy, a run on both engines read alike, each prediction holding
  on what it says and failing on what it denies, what is mended, the criterion, and the page in the tree against
  the runs in the tree.

## Changed after the runs were seen, and why it does not touch the judging

Two things in the tool's page, neither a prediction nor a band. The table "What is mended" first listed the
start with every edge rewired as "ending nearer", because a handful of its 16,384 differing edges are the
torus's by chance at the end; it now lists only starts that hold some of the torus (1 in 256 to 1 in 4), and
gives the whole torus's keeping as a count of runs. And the page gained "Where a prediction fails". The nine
checks were rewritten to carry those places and decide exactly as before: the same two fail.

## What it does not do

- **How far a push can go, and the zoning as a benchmark, are not in it**: they are 925 and 926.
- **A single rewired edge is not run**, so where between whole and 1 in 256 mending would begin is not known.
- **The probes read one seed of the ladder**, not five.
- **Nothing here has run on a host**; the runs are the sandbox's, on the Rust engine.

## For the operator

- **One question** (`docs/ROADMAP.md`, "Questions for the operator"): the dex parks its keepers, laws whose best
  chain is a lattice they were given. This build's measure tells a law that only keeps a lattice from one that
  mends it: start it at its lattice with 1 in 256 of the edges rewired and count the edges that differ at the
  end. Do you want that run on the parked keepers, as a build after 926? Recommended: yes, on each zone's
  central law at 4,096, since a law that mends would be the first found and costs seconds to test.
- Nothing else to decide but the merge.

## Acceptance, line by line

| what | where it is held |
|---|---|
| a judged reading that says, for each way of moving and each temperature, the largest damage that is mended, or that none is | `docs/readings/damaged_torus_1_judged.md`, "What is mended": none, in all twelve rows |
| its criterion committed before its seeds ran | `d2530b2`, then the runs, in that order, seconds apart; pinned in `tests/fixtures/committed_readings.json` |
| the page is what the tool writes from the runs in the tree, and a run of the file run again is the same | `test_the_judged_reading_in_the_tree_is_what_the_tool_writes_from_the_runs_in_the_tree` |
| no frozen source touched; nothing a study runs on changed | no file under `engine/`, `engine_rs/`, `measurements/`, `decisions/`, `scaleflow/`, `scheduling/` or `services/` is in the build; the gate's science freeze |
| the full lane green | the Verification below |

## Verification

4472 passed, 41 skipped in 1208.39s (3 lanes at once)
