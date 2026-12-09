# Build 1018: each start its own verdict and ladder in the blind draw

**Type: the readings and the ladder, at the operator's words of 2026-12-08 10:42, 10:16, 16:59 and 17:11** ("all
starts should be considered its own unique pattern"; "in the blind draws phase this is acceptable, it is only during
the classifying that we have a zero tolerance"). Made on 1017. Three frozen sources change (`scaleflow/certified.py`,
`decisions/every_chain.py`, `observability/two_chains.py`), re-anchored; no engine, no schema. No output of a law moves (`tools/outputs_of_a_law.py --against` 1017's: 0 outputs changed, both engines).

## What changed

- **A seed read as one start alone** (`certified.read_alone`): the seed's terminal and its checks seen by that start,
  its own failures kept and the others' dropped, its reason `completed` (or `frozen`) where the start is certified on
  its own (`chain_alone`, 1010: its last two checks name it in none), classed by its own activity; refused by its own
  failures otherwise, by its budget where it ended at its room (1017). A certified seed reads as itself, so nothing a
  certified seed gives moves.
- **In the blind draw a rung is read per start** (`Policy.blind_draw`, 1009: the design's kind `blind` or group A).
  The analyzer reads the rung's chain from empty alone (`services/analyzer/main.read_as_the_draw_reads`, before
  `certified_summary` and the rung's certification), and each start's block beside it by its own verdict
  (`rung_starts.of_measurements(..., alone=True)`, `two_chains.chains_per_rung`, `side_of`); the decision store reads
  the chain from empty's sampling state alone (`DecisionStore.law_evidence`), and each other start's cell is built from
  its own seeds read alone with its own state (`every_chain.chain_cells`, `own_state`). So a seed held back by one
  start no longer withholds the others' readings, and a start's cell is bucketed by its own verdict, not by the start
  that held its seed back.
- **A start refused at N stops there**: in the blind draw its cells end at its first size where a seed of it is not
  certified on its own; none at or above it is read, though its law's later jobs still carry it until 1019 puts the
  start list on the job. A start whose readings stop below the top size takes no part in the law's decision
  (`every_chain._decide_every_chain`), so **the law climbs on its chain from empty** and its other
  starts with it.
- **The twin split still gates**: it names both twins, so a seed it held back reads neither twin certified alone
  (1017 measured it the only failure of 3 refused seeds in 86 at N=64).
- **In classing nothing changes**: class work, the push and the dex check read a rung only where every seed is
  certified, and a start's cell only where every seed of it is (`chain_cells` outside the blind draw, as before).

## The rehearsal: a law whose one start is refused at N takes its other starts to 2N

Study 190's design on this tree, 20 minutes on two workers in a schema of its own: 192 law-rungs read, every one at
N=64 (574 seeds read, 441 certified). At 6 of them the chain from empty was certified on its own in every seed while
another start was refused at 64, and **all 6 laws have their next size, 256, bought**: under 1017 each would have
been held at 64 on a refused rung.

| campaign | law | refused alone at 64 |
|---|---|---|
| 1 | `2a807e20ab1f` | bcc, tesseract, triangular |
| 2 | `fd7846d3da19` | bcc, cubic, square, tesseract, triangular |
| 2 | `2710882b92b1` | triangular |
| 2 | `36c7d523deaf` | every start but the chain from empty |
| 3 | `ec8996fb2242` | bcc, cubic, tesseract |
| 4 | `6871b2740994` | fcc |

Their jobs at 256 still carry every start (1019 puts the start list on the job). The twin split again: the only
failure of 8 of the 82 seeds refused short of the cap, 2 of them at both of their last two checks. No error in the
fleet's logs.

## The tests

- `tests/unit/test_each_start_climbs_on_its_own_verdict_in_the_blind_draw.py`: a seed held back by one start reads
  every other start certified on its own, and itself where certified; a start cut at its room reads refused by its
  budget; in the blind draw a rung is read where its chain from empty is certified alone, and in classing refused as
  before; the twin split still refuses both twins; a start refused at N stops there while the others climb, each cell
  bucketed by its own verdict; in classing a start reads only where every seed is certified; the per-start blocks of a
  blind rung read each start by its own verdict.
- `tests/unit/test_every_chain_earns_a_rung.py`'s `test_a_chain_whose_readings_stop_below_the_top_rung_takes_no_part`
  holds the climb on the chain from empty.

## Verification

5115 passed, 41 skipped in 1464.49s (3 lanes at once)
