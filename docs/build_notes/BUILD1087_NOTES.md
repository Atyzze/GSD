# Build 1087: the clean, measured first

**Type: a test made to hold whatever a row's length, and the cleaning road measured on 193's bundle; nothing 193
runs or records changes** (`docs/agent/PLAN_1081.md`, row 1087; the operator, 2026-12-15 13:41: "agree with all
recommendations, start building all the way up to 1090"; and 2026-12-10 17:58, the cleaning road: each item "to be
measured before it is changed"). Made on 1086.

## What changed

- **The record test that failed once in a full lane** (`tests/unit/test_the_dashboard_measures_itself.py`, the file
  kept past its size): it rolled 40 times and took for granted that 40 rows pass 4,096 bytes. On 1080's full lane the
  rows were short enough (a CPU of 0.0, few threads) that the file never passed its size, so it was never cut and the
  web row stayed. It now rolls until the file is cut back, up to 2,000 times, and asserts that it was: the same
  property, whatever a row's length.
- **The cleaning road measured** (`docs/roadmap/cleaning/the_cleaning_road.md`, "Measured at 1087"): at N=64 and 256,
  193's jobs spent about 28.6 of their 48.0 wall-hours around their chains (2.4 s a job against about 1 s of chain),
  5.2% of all its core-hours; 26 of its 58 campaigns never held a job and each still has a report cycle and a bundle
  part; the three `_alive` helpers left do three different things, so one helper waits on their callers agreeing.
- **1081's leftovers checked**: no reference to the load reading, the start costs' old block, the strip's written
  step or the dex tab remains in the code or the tests.

## What it does not do, and why

- **No stored key is renamed from "zone" to "class range"**: every bundle and dex already written carries the old
  keys, and a reader of both is a build of its own; the pages say "class" where they speak of a class already.
- **The merge action and the press's claim are not removed**: neither is measured yet, and the cleaning road's rule
  is to measure first. Both stay on the road with the per-campaign work and the small sizes' overhead, now measured.

## Outputs of a law

None move.

## The tests

- `tests/unit/test_the_dashboard_measures_itself.py`: rolled until the file is cut, then the newest half kept whole.

## What the operator does

Nothing: no restart is needed for 1087.

## Verification

294 passed in 146.04s (fast lane, 51 test files); the capacity lane, alone after it: 6 passed in 183.78s (0:03:03)
