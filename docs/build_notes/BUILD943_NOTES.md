# Build 943: a seed's budget is a ceiling, from its first chunk

**Type: a change of the science, on the operator's word**, of 2026-12-03 12:04 ("setting a budget that then doesnt
get respect or went over feels like a bug") and 12:42 ("Why not look over 3 rungs as well? [...] consistancy is key,
whatever reduces complexity and/or improves predictability"). Made on 942. Frozen sources change (`scaleflow`,
`decisions`), the freeze re-anchored (`tools/science_freeze.py --write`); no engine source and no probe changes, and
the dex's science stays the same. Applied to a running study, it takes effect at its next start.

## Why

In study 185's bundle of 10:22Z, 93 of 37,726 seeds spent more than their budget, up to 4.8 times, every one in its
first chunk. Every chunk after the first was cut at the budget (840); the first ran whole, priced before the size was
bought from the law's seeds a size below (option C, 2026-12-02 10:08). A price is a forecast and can miss; a
ceiling cannot.

## What changed

- **The first chunk is cut at its budget** (`scaleflow/one_shot.py`): the budget is passed to the engines for every
  chunk, so both weigh the work every 64 moves from the first move and stop at the same one. A seed stopped there
  with no whole chunk to read raises `PastBudgetBeforeAWholeChunk` with its work record.
- **It ends with nothing read and is not tried again**: the child writes the class `past_budget_first_chunk` in its
  terminal receipt (`observability/child_diagnostics.py`), the worker's failure path gives it no retry, and
  `failure_repair` counts it the law's own, never the fleet's.
- **Its law is parked over budget at that size**: `DecisionStore.law_evidence` counts such seeds apart from failed ones
  (`past_budget_seeds`), and the decision engine stops the law `over_budget` at the first size where one ran past,
  everything below kept; `decision_inputs` and `replay` carry it. A push ends at the size below
  (`push_ladder`, `first_chunks.past_words`) and the zone search skips the size (`first_chunks.refused_sizes`).
  The gate's words and the map of gates say both ways a law is over budget.
- **The price looks at three sizes** (`decisions/engine.first_chunk_prediction`): a law's cost a move is grown as it
  grew over up to three sizes below, the slope of their logs fitted and never below none (`growth` and `from_sizes`
  in the decision's facts). With one size below it prices as before. It now only decides whether a seed starts.
- **`tools/first_chunk_prices.py`** judges ways of pricing on a bundle's decisions. On 185's: 4,600 sizes a law
  climbed to, 13 over their budget in fact.

| way | started and ran past | parked though it would have fit |
|---|---|---|
| one size below (942) | 13 | 0 |
| two sizes, the latest growth | 3 | 14 |
| **three sizes, fitted, never below none (943)** | **3** | **9** |
| the steepest of the last two | 3 | 15 |

The three a price still starts are cut at their budget now, so nothing runs past it; the nine are parked a size
early. (The count sent on 2026-12-03 at 12:42, 4,621 and 15, also counted longer chains at the same size.)

## What moves

`tools/outputs_of_a_law.py --against` the record 942 wrote: 0 outputs changed (the design's law never reaches its
budget). In a study: a seed whose first chunk would pass its budget is cut there and its law parked over budget one
size lower than it was read before; a law whose cost a move grew between its sizes is priced higher and some are
parked a size early. The fleet ladder's ↑ past should read 0 from now on; it is kept as the alarm.

## Tests

`tests/unit/test_a_seed_ends_at_its_budget_in_work.py` (a first chunk cut at its budget on each engine and both at
the same move and work; a budget the first chunk stays under changes nothing; a state with no whole chunk cut too),
`tests/unit/test_the_budget_is_a_ceiling_from_the_first_chunk.py` (the price from one, two and three sizes, falling
growth floored; the decision, its inputs and replay; the class never given back; the pricing tool),
`tests/unit/test_every_first_chunk_is_priced_before_it_starts.py` (a push ends below such a size),
`tests/integration/test_a_seed_past_its_budget_parks_its_law_postgres.py` (counted apart from failed seeds, the size
refused to the zone search). Tests that had a budget of one to make a budget exit now give a budget the first chunk
fits.

## For the operator

- Nothing to decide. 186's bundle and 185's reading are 944.

## Acceptance, line by line

| what | where it is held |
|---|---|
| no seed spends more than its budget, in any chunk | `one_shot.py`; the budget tests, both engines |
| a seed cut so reads nothing, is not tried again, parks its law at that size | the worker, `failure_repair`, the decision engine; the integration test |
| the price over three sizes, chosen on the data | `first_chunk_prediction`; `tools/first_chunk_prices.py` |
| the outputs before and after | above: 0 changed |
| the full lane green | the Verification below |

## Verification

4590 passed, 41 skipped in 1976.61s (3 lanes at once)
