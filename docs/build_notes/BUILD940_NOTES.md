# Build 940: every zone's central law ranked by what it heals

**Type: a research build: one harness, one criterion committed before its runs, the runs judged**, on the
operator's words of 2026-12-02 19:32 ("how would/should we rank the classes/zones up anyway? whatever is most
'healing' like perhaps? [...] perhaps we can find 1 law that lets all of them heal?") and 2026-12-03 02:35
("continue building"). Made on 939. No frozen source is touched, nothing is written to a folder, and no reading,
class, score, parking, gate or decision of any law moves. Studies 185 and 186 are not touched.

**The order changed, and why.** 940 was to read 185's and 186's first bundles; they have not come, so they are 941.

## What it found

**H3 and H6 fail; no central law mends anything** (`docs/readings/healing_screen_1_judged.md`).

Each of the 45 zones' central laws of 185's dex of 17:40Z was started at all six lattices, 270 pairs, whole and
with 1 edge in 256 and 1 in 16 taken out and as many put between random pairs, at 4,096 nodes, 250 sweeps, three
seeds, as a survey's job runs a seed; P1 on the square lattice the control. Ranked by points (mends 4, clears 3,
eases 2, frozen 1).

| at 1 in 256 / 1 in 16 | mends | clears | eases | spreads | collapses | fills | loses |
|---|---|---|---|---|---|---|---|
| pairs of 270 | 0 / 0 | 12 / 10 | 27 / 11 | 83 / 90 | 7 / 18 | 41 / 41 | 100 / 100 |

1. **None mends** (H1, H2 hold): no edge taken out comes back but by lottery, a median of 0.0% and 1.2% on the
   lattices without triangles (H4 holds). The control spreads (H5 holds).
2. **One law clears two lattices: S184-Z21-G0** (zone 22, "keeps square and bcc; the rest a line"). Damaged 1 in 256,
   its square and its bcc lattice end with the edges put in gone, no others made, 0.18 and 0.56 of the damage apart
   from the whole start's end, and the probes read both as whole. It is the nearest to the operator's one law that
   heals them all: two of six, by clearing, not mending. Five other laws clear one lattice so (S178-C11-G520 and
   S182-C5-G229 on bcc, S182-C5-G571 and S182-C5-G526 on square, S182-C5-G616 on the triangular lattice at 1 in 16).
3. **H3 fails by the committed word more widely than it should.** 926's *clears* asks of the lattice's own edges
   only that more than half are left. Of 22 pairs it calls clear, 15 lost more of the lattice than the damage took
   (51.6% to 99.0% of what the whole start kept; at 1 in 16 all but one). By the words S182-C5-G616 heals three
   lattices, S184-Z21-G0 three, S182-C5-G571 and S178-C11-G820 two. The page reads every healing pair closer,
   after the runs and marked so; no word, band or prediction moved.
4. **H6 fails: two laws keep all six lattices whole and heal none**: S181-C5-G211 (zone 54) spreads every damage;
   S182-C5-G214 (zone 96, finite temperature) eases three at 1 in 256 and spreads or collapses all six at 1 in 16.
5. **The board's first is S183-Z8-G0** (zone 8, 18 points): it eases five lattices at 1 in 256 and heals none.
   Easing is worth 2 by the committed rule, so the order rewards a law that only blunts a damage.
6. **What arises from empty and random**, from the dex beside the board: of the 45, from empty 20 end dark, 19
   empty, 5 a line; from random 30 dark, 5 a line, 5 empty, 4 full; S184-Z21-G0 has no conditions in the dex. None
   that heals makes anything from either.

**What it says.** Healing, as the operator asked it, is not a property any zone's central law has: none puts back
an edge taken out. What some do is clear a light damage, and one does it on two lattices. A ranking by healing
today ranks clearing and easing.

## What changed

- `graph_scale_dynamics/research/healing_screen.py` (gsd-healing-screen-1): the harness on 926's. One engine call a
  run holds the whole lattice and both damaged starts; a damaged start's chain is the chain it would be alone. An
  eighth word, *fills*. After the runs it gained `healing_pairs`, the closer reading of the pairs that heal.
- `tools/healing_screen.py`: `laws` (from a dex), `run`, `judge`.
- `graph_scale_dynamics/resources/readings/`: `healing_screen_1_laws.json`, written before the criterion;
  `healing_screen_criterion.json`, committed at 01:42:20Z (`ec17635`), its runs started by the next command;
  `healing_screen_1_runs.json`, the 813 runs (none stopped by the budget; the cap ended a whole start in 84);
  `healing_screen_1_judged.json`; and the page, `docs/readings/healing_screen_1_judged.md`.
- `tests/fixtures/committed_readings.json` gains five lines and loses none: those five files, pinned by their hashes.
- `tests/unit/test_the_central_laws_are_screened_for_healing.py`: six tests that run the harness.
- `tools/outputs_of_a_law.py --against` the record the untouched 937 wrote: 0 outputs changed.
- Docs: `docs/ROADMAP.md` gains the directed edges (after the paper's studies) and the healing board on the pages
  (once the operator has read this), both under "Unscheduled".

## What it does not do

- **One size, one length**: 4,096 nodes, 250 sweeps, where 37 of the 45 laws run 30 of their own. Kept whole at
  250 sweeps is a harder test than the dex's reading at a law's own length.
- **The healers are not run longer or larger**, and the board is not on any page.
- **185's and 186's bundles are not read**: 941, when they come.
- **Nothing here has run on a host**; the runs are the sandbox's, on the Rust engine.

## For the operator

- **One question** (`docs/ROADMAP.md`, "Questions for the operator"): run S184-Z21-G0 and the five that clear one
  lattice at ten times the sweeps and at 16,384, to see whether an edge taken out ever comes back? Recommended: yes,
  a criterion of its own, about an hour of the sandbox.
- Nothing else to decide but the merges, 928 to 940 in order.

## Acceptance, line by line

| what | where it is held |
|---|---|
| every zone's central law of the dex last sent, at all six lattices and two damages, ranked | `docs/readings/healing_screen_1_judged.md`, "The board" |
| its criterion first, on which seeds and by which rule | `healing_screen_criterion.json`, `ec17635`, then the runs; pinned in `tests/fixtures/committed_readings.json` |
| the page is what the tool writes from the runs in the tree, and a run run again is the same | `test_the_judged_reading_in_the_tree_is_what_the_tool_writes_from_the_runs_in_the_tree` |
| no law's class moved | the harness writes to no folder; the gate's science freeze |
| the full lane green | the Verification below |

## Verification

4570 passed, 41 skipped in 1345.37s (3 lanes at once)
