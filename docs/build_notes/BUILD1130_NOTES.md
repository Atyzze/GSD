**Type: the length of a run set by what was told of it, where a design asks and the count holds no wrong call; counted in shadow until then. No design asks yet.**

# Build 1130: a run may end as told

The operator, 2026-12-21 15:45: "thus we can amplify our search by having a specific thermalization budget set informed by our current best math and last data set that can then self update/grow as
it learns more about its given term set". Approved as item 9 of the roadmap at 16:27, as "forecasts that made no wrong call set the budget and go on learning; a share still runs long as a
check"; their bar is no wrong call (2026-12-19 00:57). No schema change and no science source moved: 1130 opens a folder of 1123 to 1129, and changes nothing a law runs or is judged by unless
a design asks.

## The rule

A run goes on today until it is as long as the longest its start needed at a smaller size, though its graph often stopped changing long before. At zero temperature it may end sooner once

1. it is **twice as long as its start took to stop changing** at the smaller sizes (told by 1129's forecast), and
2. **its own looks at its graph over the last fourfold of its length agree** (edges, kept edges and cycles within half a percent of the nodes, the largest piece within two), and
3. **its certificate passes**, as every run's must.

## How it was chosen, on study 195

Each run at zero temperature that had a settling told, by whether its graph at that end was its graph at the full one:

| rule | at 16,384 | at 65,536 | core hours spared of 296 |
|---|---|---|---|
| its own looks over a fourfold alone | 127 wrong of 570 | 528 wrong of 6,368 | 98 |
| twice the told settling alone | 4 of 1,981 | 1 of 1,961 | 33 |
| twice the told, own looks over a twofold | 4 of 1,971 | 0 of 1,948 | 33 |
| **twice the told, own looks over a fourfold** | **0 of 89** | **0 of 1,684** | **26** |

**Chosen on 195's runs, it cannot be proved by them**: it is one of some thirty tried there. So it counts in shadow, and is trusted only by a folder's own runs. At a finite temperature every
rule was wrong more often, and none is offered.

**What it would really spare is small.** 1,147 of those 1,773 runs took no move after that point, and since 1123 such a run ends by itself; with that taken off, about 9 of 422 core hours are
left. Long runs at 65,536 are long because their graphs go on moving, not because they wait.

**The probes read the same there, nearly always.** 27 of those runs, 23 of them fcc starts, were run again here to the point where they could have ended and read by the probes; each has the edges
and the taken moves of its record at that look. Against the reading at their real end:

| | read at both | typically apart | widest | within 0.05 |
|---|---|---|---|---|
| d_s | 26 | 0.004 | 0.13 | 23 |
| d_V | 26 | 0.001 | 0.07 | 25 |
| d_w | 26 | 0.006 | 0.09 | 25 |

The widest of each is one law, a square start that came apart (89bcd435: d_s 1.37 there, 1.24 at its end). The 27th is a graph in pieces of a few nodes: nothing is read of it there, and d_V
alone at its end. So the end of the edges is nearly, not exactly, the end of the probes, and a design that asks for the rule accepts that. Nearly all of these were fcc starts: the others are
hardly tested.

## Its use, where a design asks (`limits.runs_end_as_told`, `scheduling/told_ends.py`)

- A run is told its end only while the folder's own count, over at least a thousand runs that went on and a hundred at its size, holds **no** run that would have ended wrongly. One wrong
  call at any size ends its use there.
- **One run in ten goes on all the same**, the same ones each time they are asked, and is counted.
- Everything else goes on as before: a run whose looks disagree goes to the length of its smaller sizes.
- **Study 196 cannot ask for it**: its bar Q2 says no size of a start runs shorter than a smaller one. 196 counts it in shadow; the next design may ask.

## Where it shows

The page of the dex's work says how many runs could have ended sooner, what that would have spared, and how many of their graphs changed after; `tools/told_ahead.py` says it by size.

## Code

- `research/run_forecast.py`: `end_told`, `may_end`, `end_of`; `operations/told_ahead.py`, `gsd-told-ahead-2`: `of_the_end`, `trusted`; `scheduling/told_ends.py` (new), read by the worker
  beside the floor and by its child, which looks at the graph before the certificate's answer is taken. The loop that lengthens a run is as it was.
- Tests: `test_a_run_may_end_as_told_where_the_count_holds_no_wrong_call.py`, down to a run in the worker's child that ends as told, and two that go on.

## What the operator decides

Whether the next study's design asks for it, once 196's count can say.

## Verification

5816 passed, 41 skipped in 3978.21s (3 lanes at once); the capacity lane, alone after it: 6 passed in 185.10s (0:03:05)
