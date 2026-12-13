# Build 1078: where the edge search's hours go and what each choice saves; the Dex page says class ranges

**Type: a reader and the Dex page's words; nothing 193 runs or records changes** (the operator, 2026-12-13 13:44: a
gate saves about a quarter of the compute or more, or it is not added; 14:31: "'zone' is ... urgh, too generic, the
classes make sense", and a reading that moves as a coefficient is nudged "its own kind of result to watch for";
15:42: "continue buiilding until 1080 please"). Made on 1077.

## Where the hours go, and what the edge search buys

`python3 tools/range_edges_reading.py <bundle>` (`research/range_edges.py`, `gsd-range-edges-reading-1`), on 193's
first bundle (119.2 engine hours, read from the chains table by the part of the focus each campaign serves):

| part | all | at 4,096 | at 16,384 | at 65,536 |
|---|---|---|---|---|
| the edge search of the classes' ranges | 40.4% | 12.4% | 23.8% | |
| the blind draw | 20.6% | 7.1% | 2.1% | 5.4% |
| the push | 19.9% | 0.9% | 3.3% | 15.6% |
| the dex read again | 8.4% | 1.3% | 4.3% | |
| the dex's ranges read again | 8.2% | 1.4% | 6.4% | |
| neighbours and seeds | 2.6% | 0.6% | 1.8% | |

- **The edge search** stepped 590 laws to N=4,096 (120 s of engine a law) and read 181 of them again at N=16,384
  (565 s a law). Of the edges read again at 16,384 in the folder's mapped ranges, 36 held and 69 moved.
- **Three choices, priced against all the hours**: no edge map saves 40.4%, a quarter or more, and loses each class's
  range in its term set (one law then keeps a class); the edges no longer read again at 16,384 saves 23.8%, under a
  quarter, and loses whether an edge holds one size up, which two in three did not; every step read at 16,384 too
  costs 53.9% more.
- **The readings move before the word does**: along 38 lines of steps the search judged alike (every start's word as
  at the centre), a probe of some start moved past three combined errors from the centre's in 27 (d_V 87 times, d_s
  18, d_B 9, d_w 5). S193-C4-a68b46a1's triangular start reads d_V 2.071 at its centre and 2.138, 2.171 and 2.175 as
  its second term's coupling is stepped to 0.275, 0.41 and 0.48 of its value, its word "kept" all along; its cubic
  start's d_s falls from 3.53 to 3.36. The edge search sees none of it until a word changes.

## What follows, for the operator

For 194's design (1079), advised: **no edge map**, each class kept by one law and pushed as now, saving about 40% of
the hours by this bundle; and in place of the edges, **each class's response**: every coupling of its law stepped
once each way and read to N=4,096 on its seeds, each start's probes recorded against the law's, so the dex says which
way each coupling moves each reading (the operator's "steer it then instead of it just dissapearing"). That costs
about two laws a coupling read to 4,096, against the 590 laws stepped and 181 read again here. The operator says
whether the ranges go.

## The pages say class ranges

The Dex page's box "Zones" is "Class ranges"; its folds "the class ranges dealt with" and "the mapped class ranges,
each coupling's span"; the head "class ranges dealt with" and "class ranges of more than one law"; the empty folds
the same. A class's range is a class inside one term set, its edges where a step of a coupling changes a start's word.
The stored keys and the rest of the text keep the word for now.

## Outputs of a law

None move: nothing under `engine/`, `engine_rs/`, `measurements/`, `decisions/` or `scaleflow/` changed.

## The tests

- `tests/unit/test_the_range_edges_reading_says_where_the_hours_go_and_what_each_choice_saves.py`: each campaign named
  by its part; the hours by part and size; each choice priced, a quarter marked; edges held and moved; a probe moved
  past three errors along steps judged alike counted, one with no reading left unread; a bundle said in one line.
- `tests/ui/dashboard_smoke.js` and `tests/unit/test_the_dex_page_is_ten_boxes.py`: the box and its head read
  "class ranges".

## What the operator does

Merge after 1077 and apply 1074 to 1078 in one restart: only the Dex page's words change beside 1077. Say whether
194 drops the edge map.

## Verification

5500 passed, 41 skipped in 2066.66s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.20s (0:03:03)
