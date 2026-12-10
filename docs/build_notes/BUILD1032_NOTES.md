# Build 1032: how few rules tell the classes

**Type: a reading, at the plan of 2026-12-09 21:16** (`docs/agent/PLAN_1031.md`, its second row; the operator at
20:03, "a deep early analysis on the compression rates of our classes, ideally, the less data needed to
describe/predict the most laws their behavior at once is a prime candidate to keep probing", and 20:08, "whats the
smallest possible descriptor for all the observed behavior ... ideally, less than the amount of terms at play"). Made
on 1031. No engine, no schema, no frozen source, no decision changes; no output of a law moves; nothing the fleet runs
changes (a reading kept at each write of the folder's dex).

## What changed

- **The compression reading** (`research/compression.py`, `tools/class_rules.py`): for a dex's classed laws,
  a tree over each law's own numbers (the 945 reading's: dynamics, each term's presence, the sign and size of its
  coupling, an anchor's degree), grown the best leaf first; each leaf a rule. It says how many rules tell 90% and all
  of the laws' classes, how much they tell of laws held out (five folds), the branches that tell the most laws a
  condition, each class's laws per rule, and the same for each start's word alone; `--one-a-zone` counts a searched
  zone's near copies once.
- **The Dex page** says it under the classes of the last dex written ("How few rules tell the classes"), from
  `dex_written`'s `compression`, kept at every write.

## The reading on the dexes of 2026-12-09

Dex 191 (`dex_191v4_2026-12-09T18-49-34Z`, 488 laws: dex 190's, dex 187 healed, 191's own) and dex 190 (106 laws).
Dex 187 healed is inside 191's (`tools/dex.py make --heal` of it by 191's dex gives the same 489 laws); on its own
readings, unverified, it is not classed. 13 terms are at play in both.

| | laws | classes (of one law) | most common class alone | held out, best | 90% told by | each start, 90% told by |
|---|---|---|---|---|---|---|
| dex 191, every classed law | 265 | 50 (26) | 24% | 68% with 10 rules | not within 48 (89% at 48) | 4 to 16 rules a start, 86 in all; 80 to 87% held out |
| dex 191, one law a zone | 86 | 35 (25) | 16% | 40% with 4 rules | not within 27 (74%) | 3 of 8 starts, 10 to 12 rules; 64 to 69% held out |
| dex 190, every law (each its own zone) | 106 | 19 (7) | 25% | 65% with 10 rules | not within 23 (88%) | 3 to 7 rules a start, 36 in all; 81 to 89% held out |

What it says:

- **A start's fate compresses below the number of terms.** In dex 190 each start's word is told for 90% of the laws
  by 3 to 7 rules over 13 terms, and for 81 to 89% of laws held out (the most common word alone 43 to 77%): the empty
  start by 3 (87% held out). In 191, 4 to 16 a start. The eight-word class, a product of eight such answers, does not:
  its singletons (26 of 191's 50 classes, 7 of 190's 19) each need a rule of their own.
- **The best-compressing branch**: in 191, class C4 (the triangular lattice kept, every other start dark), 64 laws
  from 13 zones: two conditions, an `induced_square_count` coupling above 0.61 and a `degree_anchor` term, hold 62
  laws, 61 of them C4 (95% of the class). C9 (fcc kept), 26 laws, by four, but all 26 are one searched zone's points;
  one law a zone, the same two conditions hold 10 zones, all C4 (10 of its 13).
- **Most of the count is near copies**: 265 classed laws of 191 come from 86 zones; read one a zone, held out falls
  from 68% to 40% (the most common class 16%). How many behaviours there are is not yet settled by the data: 35 classes
  over 86 zones, 25 of them seen once.

## The tests

- `tests/unit/test_the_classes_are_compressed_to_the_fewest_rules.py`: a tree splits where classes part and counts
  its rules; a leaf of fewer than two laws is never made; a dex's classes read by the fewest rules, held out on five
  folds, each start alone; a searched zone counted once; a reading that cannot be made is said.
- `tests/ui/dashboard_smoke.js`: the compression drawn on the Dex page; the PostgreSQL test of a folder's write: the
  flag carries it.

The first gate failed on `tests/unit/test_the_pages_say_what_the_code_does.py`: the reading had been written over
936's `tools/class_compression.py` (a dex's zones by role), so `docs/TOOLS.md` named one tool twice. 936's tool is
back as it was, and the reading is `tools/class_rules.py`.

## Verification

5183 passed, 41 skipped in 1484.44s (3 lanes at once)
