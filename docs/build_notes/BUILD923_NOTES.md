# Build 923: known answers from empty, the planted control

**Type: a research build: one harness, one criterion committed before its runs, the runs judged**, on the
operator's word of 2026-12-01 13:32 (the planted control, "For after our main new study is up and running") and
19:54 ("Continue with the builds for all the other open standing issues/requests"). Made on 922. No frozen source
is touched and no reading, score, kind, gate or decision of any law moves. Study 183 runs on 916 and is not
touched.

## What it found

**The first failure is neither.** All six predictions of the criterion hold on its 53 runs
(`docs/readings/planted_control_1_judged.md`, written by `tools/planted_control.py judge`).

The control: a known graph is the target (a square torus with its labels permuted, or a random 4-regular graph),
the run starts with no edge, the energy charges one unit for each target edge missing and one for each edge that
is not the target's, and the chain runs at zero temperature on the engine's own moves until the target is there
edge for edge or the survey's budget for a seed is spent. Ten seeds named beforehand at 64, 256 and 1,024.

1. **The moves reach a labelled graph from nothing, and take no wrong edge.** 53 of 53 runs recovered their
   target edge for edge; no unwanted edge was held at the end of any step of any run (C2, C3, C4).
2. **It costs what counting gives.** The last target edge went in at 0.63 to 1.31 of the count over the 53 runs,
   median 0.95: the pairs of nodes, times the harmonic number of the target's edges, over the share of moves that
   are global adds. That is 64 thousand moves at 64, 1.3 million at 256, 25 million at 1,024 (C5), and after a
   chain as drawn, of 30 sweeps, 15%, 4% and 1% of the target is there (C1).
3. **One proposal does all of it.** Every one of the 26,880 torus edges put in over the thirty torus runs came by
   a global add: one random pair of all the pairs. The local move put in none, because it toggles the edge
   between two neighbours of a node and so can only close a triangle, and the square torus has no triangle. On
   the random 4-regular graph it put in 104 of 12,544.
4. **The budget pays for it to 1,024 and, by the count, no further.** At 1,024 the harness found the graph whole
   with 72%, 90% or 100% of the seed's budget spent, and five of the thirteen runs were stopped by the budget in
   the step they came whole in. Carried to the survey's larger sizes with the work a move cost at 1,024, a
   recovery would take 16 budgets at 4,096, 59 at 16,384 and 2,306 at 1,048,576. That table is a projection from
   a count that held where it was tested, and nothing above 1,024 was run.
5. **The probes read the recovered torus as the plain one** (C6): d_s 2.025 beside 1.989, the same half-volume
   radius of 16, one component.
6. **The seed's second chain**, from a random graph of mean degree 8 under the same energy, was whole in 42 of the
   53 runs by the time the first was, never more than three edges short, and held no unwanted edge at the end.

**What it says, and what it does not.** `docs/WHERE_WE_ARE.md` held: "Until a known law grows its geometry from
empty, 'nothing grows from empty' cannot be told from 'nothing can get there under these moves'". This is the
second half answered for a labelled target: the moves can get to any graph, by a lottery over pairs, and the
budget pays for that lottery up to 1,024. The target here is one labelled graph and the energy says nothing of a
pair until it is tried, so the count is the price of a labelled target and not of a geometry. P1 asks for less,
any torus on any labelling. So above 1,024 a geometry from empty can come only from a law's own slope, never from
the moves finding its edges one at a time; whether P1's slope does that is what 537 and 854 read as no, and what
924 measures from tori damaged more and more.

## What changed

- `graph_scale_dynamics/research/planted_control.py`: the harness. The Python engine's own `run_simulation` is run
  with its graph state's edge count signed by the target, so the law "one unit an edge" is the planted energy
  less the target's size; the state is put back when the run ends. A chain of 30 sweeps is run longer in steps of
  a quarter until the target is whole or the engine stops at the budget. A run records its moves, the move its
  last target edge went in (the chain's own last move that lowered its energy), which moves put the edges in,
  the work of each chain, the chain the budget ran out in, and its second chain's end.
- `tools/planted_control.py`: `run` (a run already in the file is not run again) and `judge`.
- `graph_scale_dynamics/resources/readings/planted_control_criterion.json`: C1 to C6, the seeds, the runs, the
  bands and what follows each outcome. `planted_control_1_runs.json`: the 53 runs as the tool wrote them.
  `planted_control_1_judged.json` and `docs/readings/planted_control_1_judged.md`: judged.
- `tests/fixtures/committed_readings.json` gains four lines and loses none: the criterion, the runs and the two
  judged files are pinned by their hashes. No line of it that was there changed.
- `tests/unit/test_the_planted_control_asks_whether_the_sampler_can_reach_a_known_graph.py`: seven tests, each
  running the harness: the targets, the planted energy, the count, a small torus recovered with the engine left
  as it was and a run stopped at its budget, the judging, the page in the tree against the runs in the tree, and
  the criterion.

## How the runs were made

The criterion was written to the tree before any run of its seeds (its own stamp, 19:27Z) and its commit
(`3301d59`, 19:28Z) is about a minute after the first runs at 64 had begun: the file the runs were judged by is
the file as it stood before them, and the commit does not prove that by itself. Its runs were then made four
times, because the harness's bookkeeping was mended three times while they ran; the dynamics, the seeds, the
budget and the criterion were never changed.

| pass | what ended it | what it left |
|---|---|---|
| 1 | the first run the engine stopped at its budget: the harness read a finished run's keys from a stopped one and fell over | the 40 runs at 64 and 256, counting the work of the chain from empty alone |
| 2 | a stopped run's moves counted wrongly (the step's start added to the stop's own count), seen on the first two runs at 1,024 | 42 runs, the work of both chains |
| 3 | stopped by hand to record the move a graph came whole, the moves that built it and the second chain | 42 runs |
| 4 | ran to its end | all 53 runs, from the first, on the harness as released |

The chain is the same to the move each time: every run of an earlier pass has the ending, the first step and the
missing edges of the fourth pass's (40 of 40, 42 of 42, 42 of 42), and the same moves but for the two miscounted
runs of the second. The file in the tree is the fourth pass alone, and a test runs one of its runs again.

## What it does not do

- **P1 from empty and from damaged tori, and a law's temperature profile, are not made**: they are 924, with a
  criterion of their own. The plan had them in this build.
- **The Rust engine is not run**: it runs the grammar's terms and has no planted energy. The Python engine is
  the same chain to the bit on what both run.
- **The fleet's certificate is not run on these chains**; a recovery at 1,024 is about 800 chains as drawn.
- **Three seeds at 1,024 for the random 4-regular graph**, as the criterion named, not ten.
- **Nothing here has run on a host.**

## For the operator

- Nothing to decide in this build but its merge. By the criterion neither the move set nor the probes fail, so
  no remedy is put to you; what follows is 924.
- The one thing to carry: from empty, by the moves alone, a known graph is reached inside the budget at 1,024
  and not above. A law that is to grow a geometry from empty at 4,096 or 16,384 has to be led there by its own
  energy.

## Acceptance, line by line

| what | where it is held |
|---|---|
| a result file naming where the first failure is | `docs/readings/planted_control_1_judged.md`: neither |
| its criterion committed before its seeds ran, and not changed since | `tests/fixtures/committed_readings.json` pins it; the notes above say when |
| the page is what the tool writes from the runs in the tree, and a run of the file run again is the same | `test_the_judged_reading_in_the_tree_is_what_the_tool_writes_from_the_runs_in_the_tree` |
| a run stopped at its budget is recorded, with the chain it stopped in | `test_a_small_torus_is_recovered_on_the_engine_s_own_moves_and_the_engine_is_left_as_it_was` |
| nothing a study runs on is changed | no file under `engine/`, `engine_rs/`, `measurements/`, `decisions/`, `scaleflow/`, `scheduling/` or `services/` is in the build; the gate's science freeze |
| the full lane green | the Verification below |

## Verification

4465 passed, 41 skipped in 1224.48s (3 lanes at once)
