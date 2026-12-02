# Build 933: every first chunk priced before it starts, and one central law a class pushed to its limit

**Type: a budget and push build, on the operator's choice of 2026-12-02 10:08 (option C: "we set a budget in advance
for everything. And then we note it down whenever it's exceeded so we can investigate it afterwards") and the plan of
10:08.** Made on 932. It changes when the push's ladder and the zone search start a size, and what the push takes once
the zoning is done; it reads the decision engine's pricing and edits no frozen source. **It is for the next study**:
on a running folder it would end a push or skip a zone's size its first chunk is priced over.

## What was asked, and what was not done

* **Option C on both paths.** The decision engine prices a rung's first chunk before buying it
  (`decisions/engine.first_chunk_prediction`, `budget_gate`). The push's ladder and the zone search bought their
  sizes with no price: a first chunk runs whole, so a seed could pass its budget inside it. 929 counted such seeds on
  the fleet ladder (↑); none of study 184's 2,442 seeds passed its own budget.
* **Each class pushed to its N limit.** Since 914 every mapped zone's central law was pushed to 65,536 and stopped
  there; with 932's classes the unit of the result, the deepest of each class's central laws goes on to its limit.
* **Not made here, left to a build of its own**: a size between rungs, run and probed and kept out of the frozen
  score; a rung read once its first seed ends; a zone verified to a size worth its cost apart from the budget. Each
  touches what the score reads or when the probes run; none is needed for 185.

## What changed

* **Every first chunk priced** (`operations/first_chunks.py`): before the push's ladder or the zone search queues a
  size for a law, it prices the first chunk from the law's own seeds one size below in the same campaign, by the
  engine's own function (read, not edited), against the campaign's budget for that size. A size priced over its
  budget is not started and is listed (the flag `first_chunks_refused`, carried in the bundle's `focus.json` under
  `first_chunks`, with the price, the budget, the size it was priced from and who asked). A first rung, with nothing
  below it, starts unpriced, as the engine starts one.
* **The push ends below it** (`push_ladder._step_law`): a law whose next rung is refused ends its push at the size
  below, rule "first chunk over its budget", with the price in its words.
* **The zone search waits for nothing that was not started** (`zone_search.bought`, `run_whole`, `why_not_whole`): a
  refused size is skipped when the point is bought and again when it is bought again, and the point is read without
  it, so no search waits its two hours on a run that never began.
* **One central law a class to its limit** (`operations/class_pushes.py`, a part of the focus's step): once the
  zoning is done, each class's central law (the one already read deepest, then the first zone) goes on the push list
  to the N limit, in the classes' order; one on the list at 65,536 has its limit lifted, one whose push ended is taken
  up again; a class is pushed once. The others stay at their size.

## What moves

* A push or a zone's size is not started where its first chunk is priced over its budget; the bundle lists each.
* Once the zoning is done the push list gains each class's central law to the limit; the push runs one law beyond
  65,536 at a time, as before.
* No frozen source, schema, engine, reading, class, score or gate; the decision engine's pricing is read, not changed.

## Acceptance, line by line

| what | where it is held |
|---|---|
| a first chunk priced over its budget is not started on the push's ladder: the push ends below it, listed | `tests/unit/test_every_first_chunk_is_priced_before_it_starts.py` |
| on the zone search: the size is not queued, the point is read without it, bought again it stays unstarted, the bundle lists it | `tests/integration/test_a_zone_s_size_priced_over_its_budget_is_not_started_and_waits_for_nothing_postgres.py` |
| a first chunk is priced from the law's seeds below as the engine prices one; a first rung starts unpriced | `tests/unit/test_every_first_chunk_is_priced_before_it_starts.py` |
| every class's central law on the push list in the classes' order, to the N limit, once | `tests/unit/test_one_central_law_a_class_is_pushed_to_its_limit_once_the_zoning_is_done.py` |
| the full lane green | the Verification below |

## Verification

4536 passed, 41 skipped in 1702.47s (3 lanes at once)
