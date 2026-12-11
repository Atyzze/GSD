# Build 1045: the behaviours' rules committed before study 192 is read

**Type: a criterion and its reader** (`docs/agent/PLAN_1042.md`, its 1045; the operator, 2026-12-10 23:06: "study 192
with its new compressed/fully healed/corrected dex will be our new coming baseline"). Made on 1044. No engine, no
schema, no frozen source, no decision rule and no output of a law moves. Committed before any bundle or dex of 192
was read here; 192 started empty on 1041 on the evening of the 10th.

## What it asks

1043 measured how well a law's own numbers tell its behaviour on dex 191; 1045 asks the same of laws no rule has seen.
The 18 rules grown on all 290 classed laws of `dex_191_2026-12-10T22-17-49Z` are frozen, named by the numbers they read
(`compression.frozen`), and judged on 192's own classed laws once its folder's dex comes
(`tools/compression_prediction.py`, `read`): a law dex 191 holds is left out, a law is matched to every behaviour of 191 its words agree with (an unread or
unknown start agreeing with any word), and each zone counts once, so a searched zone's near copies do not decide it.

**Why each zone once.** On dex 191 held out by zone, the 18 rules tell 69% of the laws but 38.5% to 49.7% of the zones
counted once, over the five folds: one fold holds the 53-law zone of the triangle keepers (B1), told for 93% of its laws.
Dex 191's most common behaviour alone tells 0% to 15.6% of the zones so counted.

**The predictions** (committed, `graph_scale_dynamics/resources/readings/study_192_behaviour_rules_criterion.json`):
C1, the rules tell the behaviour of at least 35% of 192's zones that agree with a behaviour of dex 191; C2, at least
15 points more than the most common behaviour alone. Judged from ten such zones; before that each is "not yet".
Not predicted: how many of 192's zones read a behaviour 191 never showed, how many laws carry a term the rules never
saw, the share counted law by law.

Run dry: on dex 191 itself, its own laws included, the rules tell 83% of the laws and 60% of the zones (the most common
behaviour 16%); with them left out, nothing is judged ("not yet").

## What changed

- `research/compression.py`: `frozen`, `told_by`, `agreeing`, `judged` (one law a zone and law by law, beside the most
  common behaviour).
- `tools/compression_prediction.py` (`freeze`, done once; `read`), its criterion committed and pinned by its sha256.

## The tests

`tests/unit/test_the_behaviours_rules_are_committed_before_192_is_read.py` (the committed rules are dex 191's, 18 of
them, 33 behaviours, 290 laws hashed, the file never rewritten; frozen rules tell a law and count each zone once, the
rules' own laws left out; the verdicts wait for ten zones, then judge the floor and the bar).

## Verification

5279 passed, 41 skipped in 1697.55s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.67s (0:03:03)
