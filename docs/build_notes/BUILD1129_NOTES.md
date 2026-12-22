**Type: what is told of a run before it runs: how long it needs and how much time it takes, from its start's smaller sizes, with the reason where it cannot be told; every run is set beside it.**

# Build 1129: how long a run needs, told ahead

The operator, 2026-12-21 15:45: "having a specific thermalization budget set informed by our current best math and last data set that can then self update/grow as it learns more about its given
term set"; 2026-12-22 00:44: "near perfect etas ready for all classes and observed behavior including perfect thermalization prediction across the rungs and starts". Approved as item 8 of the
roadmap at 16:27. No schema change and no science source moved: 1129 opens a folder of 1123 to 1128, and changes nothing a law runs or is judged by.

## The rule (`research/run_forecast.py`)

- **Length**: the most moves a node any certified seed of the same start needed at a smaller size, and no less than a run of the size can end at.
- **Time**: the typical length at the size below, times this size's nodes, times the price of a move. A move grows dearer with size, by how much depends on how dense the graph is, and the
  folder's other laws say it: the median over the last 101 runs of that density, or study 195's until twenty have ended here (`resources/readings/price_of_a_move.json`).
- **When its graph stops changing** (edges, kept edges, cycles, largest piece): when it did at the smaller sizes, told only where a look at twice that length still agreed.
- **Where it cannot be told, why**: its first size; no smaller size certified; no smaller size timed.

## How good it is, on study 195

Every run of 195 in the order they ended, each told only from what had ended when it began:

| size | runs told | needed longer | core hours told | took | typically off by | nine in ten within |
|---|---|---|---|---|---|---|
| 1,024 | 15,728 | 1,346 (8.6%) | 6.0 | 3.2 | 1.25 times | 2.26 |
| 4,096 | 13,875 | 433 (3.1%) | 14.1 | 10.9 | 1.05 | 1.97 |
| 16,384 | 13,441 | 114 (0.8%) | 62.7 | 52.2 | 1.05 | 1.44 |
| 65,536 | 12,598 | 96 (0.8%) | 298.9 | 279.2 | 1.13 | 1.49 |

**The page's old rule at 65,536, on the same runs, was typically off by 1.56**, nine in ten within 2.26, and its hours came to 0.71 of what the runs took; this one's to 1.07. At 16,384 the
two are typically off by 1.09 and 1.04; the old rule's hours came to 1.01 of the truth there and this one's to 1.20, since it never tells less than a run of the size can end at.

It is not perfect. In 195 a law's eight starts were one run and shared one length, so what one start needs by itself is first seen in 196.

**When a graph stops changing is told less well**: later than told for 172 of 6,425 runs at 16,384 (2.7%) and 77 of 6,139 at 65,536 (1.3%). That is the number a shorter run would rest on,
and it is why 1130 has a bar to pass before anything is shortened.

## Where it shows

- **The law's page**: a size not run says the time told, and on hover from which size and whose prices, or why nothing can be told. A seed queued or running has its own start's time left
  where it had the law's.
- **The page of the dex's work**: by size, the runs told, those that needed longer and how far off the time typically was, counted as each run ends.
- `tools/told_ahead.py <bundle>` replays a bundle so (30 s on 195's), and makes the table of prices.

## Folded

- One shadow for the proof (1128) and the forecast: one reading of each finished run, one flag, one line of code in the controller. `tools/proof_check.py` is part of `tools/told_ahead.py`.
- The page's trend: a line through the logarithms of a start's times, its power held between 1 and 3, its row under the table, and a second price beside it by another rule.

## Code

- `research/run_forecast.py` (new), `gsd-run-forecast-1`; `operations/told_ahead.py` (was `paper_shadow.py`), `gsd-told-ahead-1`; `operations/start_costs.py`, `gsd-start-costs-7`;
  `observability/course.settled`; a run's row (`retention.chain_summaries`) says how it ended, whether certified, its graph's counts at each look and its whole time. A run recorded before 1129 does not, and
  is set beside the paper only.
- Tests: `test_a_run_s_length_and_time_are_told_before_it_begins.py`; the shadow on a database, a run told only from what had ended when it began; the page checks named 1129.

## What the operator decides

Nothing new. Whether proved starts run short in 196 is still open (1128).

## Verification

5809 passed, 41 skipped in 3735.12s (3 lanes at once); the capacity lane, alone after it: 6 passed in 184.67s (0:03:04)
