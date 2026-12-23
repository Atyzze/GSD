**Type: everything that stood open on 2026-12-23, in one build: films that run until their chain has ended, laws written by hand, a second sampler as a check of the first, and which small knot of links stands by itself. No reading of a law moves.**

# Build 1143: the open work, in one build

The operator, 2026-12-23 19:11: "none of them are working on actually merging all the branches and producing an actual full new build that I can run and apply over my current 1139 build"; at 19:58: "merge what you can".
Four pull requests stood open (165 to 168) and one branch of a build not finished (`wip-1143-knots`). They are one tree here, gated as one. 1140 to 1142 are in it, their notes beside these: over a folder of 1139 this build is all four.
No schema change; it goes over a running folder.

## What changed

- **1140 to 1142** (167): how a law ends told before it runs, some classes as regions of the weights, a sweep that runs less. Each has its own notes.
- **A film runs until its chain has ended, and its last frame says how** (165): no edge is left; no graph has a lower energy under its law; no move was taken for as long as it had run before; it only shakes about one level; or it was cut at
  the film's own limit of work, still changing. A film made by the old rule is offered again. Of 17 chains of law `a283415b` at N=64 whose true end is known, the old rule stopped all 17 before it.
- **A law can be written by hand** (168): `customize` on a law's page opens the Custom page. Each run of such a law may work as long as a film may, and is filmed to its end. Also `python3 main.py craft`.
- **A film is its file in `video/`** (168): the pages play that file and keep no other copy. Deleted there, it is gone everywhere. A backup no longer carries the films: copy `video/` beside it.
- **A second sampler that is not Metropolis** (166, `research/heat_bath.py`), and the exact chance of every move of the engine (`research/exact_moves.py`): 285,993 moves in balance, 28 of 28 laws the same by both where both settle.
  A check only; no run of the fleet is made on it.
- **Which knot of links stands by itself** (`research/knots.py`, from `wip-1143-knots`): a law whose energy a node is least at no link should empty, and does unless a small graph can stand alone. It is on a law's and a class's page, in the
  regions and in the told ends. Its test on fresh laws held two of its three bars (`knots_judged.json`), so nothing is told from a knot of more than four links.

## Mended in the merge

- **Every law saved on the Custom page opened a campaign of its own** in a folder where no law had been pushed yet, which is every new folder of 198: the campaign was made and not remembered, and the page then offered no starts. It is remembered now.
- **An installed copy lacked the second sampler's C file** (`research/heat_bath.c`): the packaging list named no such file. It is named now (`pyproject.toml`). The release's own check of the wheel found it.

## What it does not do

- **The fleet's own seeds still end at their budget.** Only films and laws written by hand run to their end here. That is 1144's, with study 199 (`docs/agent/NEXT_BUILD.md`).
- 169 (their model of fixed links beside the lattice law) is not in it: it is to be merged once the operator has run its race and the result is filed there.

## Before it goes over study 198's folder

From 1142: a sweep under way there starts over once, because its runs now use other random numbers. Nothing else in the folder is redone.

## Code

- `operations/hand_crafted.py`: `press` saves the study's state where it opened the push's campaign. The rest is as the pull requests made it; every one merged without a conflict.
- Tests: those of the pull requests, and `test_two_laws_written_in_a_folder_that_pushed_nothing_yet_share_one_campaign`.
- `tests/fixtures/committed_readings.json` moved: the knots' criterion and its judged run are added.

## What the operator decides

Only whether to merge. This one pull request takes the place of 165, 166, 167 and 168.

## Verification

5435 passed, 41 skipped in 2487.63s (3 lanes at once); the capacity lane, alone after it: 6 passed in 184.23s (0:03:04)
