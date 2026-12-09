# Build 1000: a law's name fits its column, and the layout check sees text run under the next one

**Type: a fix to the pages, and to the check that should have caught it** (the operator, 2026-12-07 14:09, a
screenshot of Now researching on 998: "a clipping issue here, can you see & describe it? ... im surprised this wasnt
caught during the test/dev of the gui/element, though at the same time, we only indeed did make it noteworthy longer,
but now also guaranteed fixed in length for a looooooooooooong time"). Made on 999. No frozen source, no engine, no
schema, nothing the fleet runs.

## What was wrong

998 named every law `C<n> ffff~ffffffff~ffff`, 20 characters where the study codes had 13 (S188-C4-G1090), and drew
a name on one line (`.candidate-link`, `white-space: nowrap`, so the layout check would not see the middle 8 split).
Now researching kept its candidate column at 96 px, sized for the codes: the name, 139 px, ran under the law column,
whose term chips painted over its end ("C? e06a~99aa7500" and its last 4 under "induced square"; a row whose chips
left room at the left showed it whole). The candidate column is now 156 px (`.live-head`, `.live-law`), room for a
class number of three digits; a name is fixed in length, so it stays.

## Why the check missed it

The layout check (`tests/ui/layout_check.js`) flagged a cell whose text does not fit only where the cell hides what
does not fit (`overflow` other than visible): a cut-off cell. Now researching's cells let their text run on, under the
next column, and that was never read. The check now also flags a cell whose text runs under the next
(`a cell's text running under the next`, the same measure, `overflow: visible`), and a test puts 998's 96 px back and
sees it caught (`tests/unit/test_layout_check.py`). Read on every table the pages draw, it found one more: the
Campaigns page's outcome column, the one column of its fixed table without a width, came to 0 px below about 1,700 px
of page, its chips running under the next column; the table now keeps the outcome its 210 px (`min-width`) and
scrolls in its frame as it was made to.

## The plan after this

1000 takes a number the plan had given the controls: the controls folded into the dex become 1001, with the
operator's words of 14:13 (`docs/agent/NEXT_BUILD.md`, `docs/agent/PLAN_997.md`), and the handover 1006.

## The tests

`tests/unit/test_layout_check.py`: every table the pages draw fits at 1,024 to 1,920 px with the new reading;
998's width is caught; Now researching's older check moved to the new column.

## Verification

338 passed in 263.07s (fast lane, 61 test files)
