# Build 1011: Home reads the blind draw, Now researching the whole fleet; the Top 100's one checkbox

**Type: the pages, at the operator's word of 2026-12-08 12:57** ("the 'researching now' box is the only exception to
that rule ... the top100 instead can have a single toggleable filter to exclude already classified laws y/n ... the
general fleet table and both these lists should not gather/show data from other campaigns"). Made on 1010. No engine,
no schema, no frozen source, no rule of the fleet changes; no output of a law moves.

## What changed

- **The fleet ladder reads the blind draw.** In the study's view it added up every campaign's sizes, class work's and
  the push's among them. Each campaign's overview now says whether it is the blind draw (`blind_draw`, the one test of
  1009, `engine.blind_draw`), and the study's ladder merges the blind batches' alone (`study_scope.blind_or_every`;
  every batch where none is the blind draw's), naming them (`study_scope.ladder_batches`). Now researching still reads
  every batch: it is the one box of Home that shows the whole fleet, with the fleet's last hour under it.
- **Every other box says so**: the landscape, the Top 100 and the fleet ladder carry "the blind draw" in their titles
  (`paintBlindScope`, `ladderScope`).
- **The Top 100 has one checkbox**, as the landscape has for its lattice starts: "leave out classed laws", ticked by
  default (as since 1006); unticked, the blind draw's classed laws stand in it too (`chooseTopClassed`).

## The tests

- `tests/unit/test_home_s_ladder_reads_the_blind_draw.py`: the study's ladder adds up the blind batches alone and
  Now researching every batch; a folder with no blind draw reads every batch; the checkbox is on the page, ticked.
- `tests/ui/dashboard_smoke.js`, the 1006 case: the Top 100 leaves classed laws out until unticked, keeps them when
  unticked, and its title and the ladder's say so.

## Verification

899 passed in 960.25s (fast lane, 157 test files)
