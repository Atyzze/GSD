# Build 926: the parked keepers, tested for mending

**Type: a research build: one harness, one criterion committed before its runs, the runs judged**, on the
operator's yes of 2026-12-02 03:13 to 924's question. Made on 925. No frozen source is touched, nothing is written
to a folder, and no reading, class, score, parking, gate or decision of any law moves. Study 183 runs on 916 and
is not touched.

**The order changed, and why.** You said yes to this "as a build after 926", which was to be what is left of a
push's reach. It is made first, as 926, and the push's remainder is 927: its three parts reach into the
simulation's child and the frozen score, and 925, which they stand on, has not run on a host. This build stands
on nothing unproven.

## What it found

**Every prediction holds, and no parked keeper mends its lattice**
(`docs/readings/mender_screen_1_judged.md`).

Each of the 150 laws the dex of study 183 classes as keeping a lattice was started at every lattice it keeps, 175
pairs, whole and with 1 edge in 256 taken out and as many put between random pairs, at 4,096 nodes, 250 sweeps,
three seeds, as a survey's job runs a seed.

| what the law does with its lattice damaged | pairs | square | triangular | cubic | bcc | fcc | tesseract |
|---|---|---|---|---|---|---|---|
| mends: the damage undone | 0 | | | | | | |
| clears: the edges put in are gone, none made, the edges taken out not back | 3 | | | | 3 | | |
| eases: ends nearer the lattice than it was put | 11 | 1 | 1 | | 9 | | |
| spreads: ends farther than it was put | 84 | 14 | 20 | 4 | 30 | 7 | 9 |
| collapses: the damage took more than half of the lattice with it | 77 | | 57 | | 16 | 4 | |

1. **A keeper keeps what is perfect.** On 134 of the 175 pairs the whole lattice ends edge for edge on every
   seed: nothing moves it. On 161 of the 175, with 1 edge in 256 rewired, it spreads or collapses.
2. **Nearly half collapse.** 77 pairs lose more than half of their lattice to that damage, 57 of the 78 on the
   triangular lattice; 15 end with under a hundredth of its edges and nothing in their place.
3. **Three clear the damage and none mends it**: S178-C15-G2194, S178-C11-934e7e6a and S181-C5-94ec1d35, all on
   bcc. The edges put in are gone and no others are made; the edges taken out do not come back. The probes read
   their damaged start's end as the whole lattice's (d_s 2.98 to 3.00 beside 3.01, the same radius), so by the
   instrument they are the nearest thing to a mender in the dex.
4. **An edge taken out comes back only by lottery**: a median of 0.0% of them on the lattices without triangles
   and 2.1% on those with, where the local move can put an edge back between two neighbours of a node.
5. **The probes read the damaged end as the whole one on 15 of 175 pairs**: the 3 that clear, 6 that ease, and 6
   that spread by label while their geometry reads the same.
6. **The control is as 924 read it**: P1 from the square lattice spreads.

**What it says.** "Keeps a lattice" in the dex means a perfect lattice is a point the law does not leave, not a
place it returns to. Parking the keepers was right: none of them is a maker in waiting. With 923 and 924 the three
controls agree: the moves can reach a lattice only by a lottery, P1's own slope does not lead there, and no law
the survey has found pulls a damaged lattice back.

## What changed

- `graph_scale_dynamics/research/mender_screen.py` (gsd-mender-screen-1): the harness. The laws a dex parks as
  keepers, each with the lattices it keeps; a lattice with a share of its edges rewired by the seed; the engine a
  worker resolves, called under the survey's cap of mean degree and its work budget for a seed; each end read by
  label against the lattice and against the whole start's end; seven words given on the medians; four
  predictions judged.
- `tools/mender_screen.py`: `keepers` (from a dex), `run` (a run already in the file is not run again), `judge`.
- `graph_scale_dynamics/resources/readings/`: `mender_screen_1_keepers.json`, the 150 laws and 175 pairs, written
  from your dex before the criterion; `mender_screen_criterion.json`, committed at 03:04:57Z (`3eda142`), its runs
  started by the next command; `mender_screen_1_runs.json`, the 528 runs; `mender_screen_1_judged.json`; and the
  page, `docs/readings/mender_screen_1_judged.md`.
- `tests/fixtures/committed_readings.json` gains five lines and loses none: those five files, pinned by their
  hashes. No line of it that was there changed.
- `tests/unit/test_the_parked_keepers_are_tested_for_mending.py`: eight tests that run the harness.

## Mended while its runs were under way, and why the criterion stands

The first pass called the engine with no cap of mean degree and no budget of work, which a job has and which the
criterion's own harness sentence promises ("called as a job calls it"). One law's damaged triangular lattice then
filled without end (half a million edges and still running), and the pass was stopped at 189 of 528 runs. The
harness now passes the survey's cap of 16 and its budget, reads a run the budget stops where it stopped, and
gives no word to a pair whose damaged start never began. Every run was made again from the first. **The
criterion, its keepers, its seeds, its words and its bands were not changed.** The 189 runs of the first pass
are each the same in the final file. In the final file the cap ended the damaged start in 6 runs (two laws on
the triangular lattice, on all three seeds) and the budget stopped none.

The lesson is 923's, not learned well enough: every pair was tried for two sweeps before the criterion's seeds,
and not one for the 250 it would run.

## What it does not do

- **It says nothing of a law the dex does not park**: 107 laws of another class also keep some lattice.
- **One size, one length, one damage**: 4,096 nodes, 250 sweeps, 1 edge in 256. The three that clear are not
  run longer or larger.
- **The words are in the judged reading, not in the register**: no page shows a keeper's word.
- **What is left of a push's reach is not in it**: a size between rungs, a seed read as it finishes, a zone
  verified from the ground up are 927.
- **Nothing here has run on a host**; the runs are the sandbox's, on the Rust engine.

## For the operator

- **One question** (`docs/ROADMAP.md`, "Questions for the operator"): the three bcc laws that clear a damage
  are the nearest thing to a mender found. Do you want them run at ten times the sweeps and at 16,384, to see
  whether the edges taken out come back with time? Recommended: yes, inside 927's pull request as a second
  reading by the same tool; minutes of the sandbox.
- Nothing else to decide but the merge.

## Acceptance, line by line

| what | where it is held |
|---|---|
| a judged reading with every parked keeper of the dex last sent, as what it does with its lattice damaged | `docs/readings/mender_screen_1_judged.md`, "Every pair": 175 rows and the control |
| its criterion first: what a mender must show, on which seeds | `mender_screen_criterion.json`, `3eda142`, then the runs; pinned in `tests/fixtures/committed_readings.json` |
| no law's class moved by it | the harness writes to no folder; the gate's science freeze |
| the page is what the tool writes from the runs in the tree, and a run of the file run again is the same | `test_the_judged_reading_in_the_tree_is_what_the_tool_writes_from_the_runs_in_the_tree` |
| the full lane green | the Verification below |

## Verification

4488 passed, 41 skipped in 1363.46s (3 lanes at once)
