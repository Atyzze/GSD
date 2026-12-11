# Build 1043: the classes compressed into behaviours, judged on zones held out

**Type: the compression of the classes** (the operator, 2026-12-10 21:16: "lets start compressing the classes/laws
as much as possible"; 23:06: "study 192 with its new compressed/fully healed/corrected dex will be our new coming
baseline"; `docs/agent/PLAN_1042.md`, its 1043). Made on 1042. No engine, no schema, no frozen source, no decision
rule and no output of a law moves: what changes is what the compression reads and says.

## What was measured, and why the reading changes

1032's reading held laws out by random folds. A dex's classed laws sit in zones, and a searched zone holds near
copies of one law (dex 191 of 22:17Z: 290 classed laws in 108 zones, the largest 53 laws). A rule grown on some of a
zone's copies tells the others, so a random fold says how well the rules recognise a zone they have seen, not how
well they tell a law of a zone they have not. Held out by zone, the classes read so (`tools/class_rules.py` on
`dex_191_2026-12-10T22-17-49Z`, the operator's last dex of 191):

| target | count | told by 12 rules | held out, random folds | held out by zone |
|---|---|---|---|---|
| the classes, eight words each | 57 (29 of one) | 69.7% | 63.1% (the best 64%, 10 rules) | 34.5% (the best 43%, 29 rules) |
| the behaviours | 33 (11 of one) | 78.6% | 74.1% (the best 78%, 27 rules) | 63.1% (the best 69%, 18 rules) |

A class's word `unsettled` or `refused` is no reading: the start did not settle, or its seeds were not certified at
rest. Two classes that agree on every start both read are one behaviour; 1043 merges them, none of dex 191's 33
behaviours reading a start two ways. The first split of every tree is the anchor's degree (`degree_anchor k` above
25.5 holds the fcc keepers, B2); then the anchor's coupling, the triangle and square overlaps, induced squares and
the locality.

## What changed

- **`research/compression.py`**: `behaviours` (the classes merged, each behaviour with its classes and its words,
  `unknown` where none of its classes read a start, and a count of starts read two ways), `zone_folds` (whole zones a
  fold, the largest first into the fold with fewest laws), the classes' curve held out by zone beside the random folds
  (`held_out_by_zone` on each point, `by_zone`), and the behaviours' own curve both ways. `of_dex` carries them at
  every write of a folder's dex; a reading of one law a zone has nothing to hold out by zone and says neither.
- **The Dex page** draws the classes' row held out by zone and the behaviours' table under "How few rules tell the
  classes".
- **`tools/class_rules.py`** says both, `--behaviours <n>` listing the largest.
- The plan: the operator's last dex of 191 is `dex_191_2026-12-10T22-17-49Z` (529 laws: every one of 20:07Z's 524,
  S191-C2-G4279 and S191-C3-G4300 among the five more), the one 192 reads in; 1044 takes the slow dex write beside
  the slow pages (the operator, 23:19: "the progress bar initially didnt show anything for the first 5 minutes ...
  why does it even take so long").

## The tests

`tests/unit/test_the_classes_are_compressed_to_the_fewest_rules.py` (classes that agree where both read are one
behaviour, a start read two ways keeps them apart, a start none read is unknown; folds by zone never split a zone;
the reading and its short form say both); `tests/ui/dashboard_smoke.js` (the page draws the zone's row and the
behaviours' table).

## Verification

5272 passed, 41 skipped in 1810.57s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.57s (0:03:03)
