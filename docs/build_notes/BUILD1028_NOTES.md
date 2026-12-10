# Build 1028: one merge rule, and a class's push waits for a dex's check

**Type: the merge, at the plan of 1026 (its third row) and the operator's word of 2026-12-09 16:34** (to "The class
push waits while any dex read in still has laws waiting for their check": "Yes, this."; at 16:31: "for some reason it
started pushing this law? Ive stopped that ... I see no reason to push it to 1M at this time"). Made on 1027.

## Why the law was pushed

933's rule (`operations/class_pushes.py`, the plan of 2026-12-02 10:08): once a study's zoning is done, one central law
a class goes on the push list to the N limit. 191's zoning ended at 13:45:14Z, so S191-Z117-G0, the central law of
class Kf994c5 (zone Z3), was put there to the ceiling, N=1,048,576, while S191-Z118-G0 ended at 65,536 as a zone's own
push does. The push stands first in the fleet's order, so once 1027 let dex 187's laws run, the class push could take
workers before them: a seed at 1,048,576 is 4 to 6 hours and 6.5 GiB.

## What changed

- **A class's push waits while a dex read in is owed its check** (`class_pushes.waiting`, `push.listed`,
  `push_ladder.beside`): a law put on the push list by a class (933) is passed over while any dex read in has laws
  without a verdict (`dex_check.unjudged`, 1027), and starts by itself once the last is judged; a zone's own push to
  65,536 and the operator's pushes do not wait. The Dex page's push list says "waits: a dex read in is checked first".
- **The press keeps a prior record apart as a folder does** (`tools/dex.py make` reads each part with `D.read_in`,
  `prior.kept_apart`, as `imported_parts` does for the folder's writer): a record made before every run carried its
  verdict gives its laws no reading and no class in the pressed dex, its runs kept apart and counted under
  `held_back.prior` with a line in its changes; with `--heal` the record healed by a folder is merged as before
  (`heal.applied`, the rule `heal.at_write` keeps at each write of the folder's dex since 1027). **The pressed dex of
  dex 190 and dex 187** (here, 28 s): 482 laws, 13,809 runs (190's, every one with its verdict), 19 classes, all of
  dex 190's laws in the class dex 190 gave them, **none of 187's 376 laws classed**; 1026's press classed 375 of them on
  their unverified readings (152 classes) and carried 74,032 runs without a verdict. Either part may be named first.
- **Class numbers in the order found** (decision 4) hold as they did (`names`): the numbers a dex with verdicts gave
  its classes are kept in the press whichever part is named first; dex 190's 19 are kept with 187 named first.
- **Duplicates folded**: the press's own reading of its parts, now `D.read_in`, the folder writer's.

## The tests

- `tests/unit/test_a_dex_read_in_after_the_zones_keeps_its_workers.py`: a class's central law waits on the push list
  while a dex is owed its check, a zone's push does not, the page says it waits, and it is first again once the dex
  is judged.
- `tests/unit/test_a_healed_record_is_merged_with_another_dex.py`: the press keeps a prior record apart, its laws no
  reading and no class, its score a prior score, the dex with verdicts keeping its class numbers.

## Verification

5169 passed, 41 skipped in 1665.48s (3 lanes at once)
