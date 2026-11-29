# Build 911: the dex seen as it is read, and what its laws are

**Type: a study build, on the operator's word of 2026-11-28 23:03 and 23:16**, made on 910 from study 180's bundle of
2026-11-28 22:01Z (on 909). Study 181 runs on 910 since about 23:15 and is not touched: nothing here changes how a
search judges or what a fingerprint calls alike. Study 182 is designed for this build. No score, kind, gate, decision
or probe reading of any law moves (`tools/outputs_of_a_law.py --against` 910's record: 0 outputs changed); no frozen
source, no file under `scaleflow/`, `decisions/`, `measurements/`, the engines or the schema.

## What the operator asked

Of 180 (23:03): "is it not starting at the best scorer first and then working its way down? thats the order I expect
it in, mainly so that I can quickly confirm new dex imports to have recovered specific candidates I used to remember,
they were in the 20+ score range, now I feel blind"; "why are we suddenly doing 6 seeds per law? Why not stick to the
usual 3? im also often seeing only half the worker count used"; "this 'the 48 laws alone' I can uncollapse it and then
it collapses back within a second"; "these rando zone images can be removed"; a law's light as four blocks of eight
switches, a quarter either side of a whole number counting as it, "perhaps two test-tables next to e ach other so we
can visually compare"; "'its laws' should eventually fold into a zone as soon as the zone is confirmed". Then (23:16):
"couldnt we instead speed up the zone search [...] are we every trying to make an actual fit in terms of a math
formula?"; and two builds overnight, "for further cleanup/general-work [...] and also a deep study on all the dex
data, are there any other patterns were missing or questions we should be asking?", the second a handover.

## What 180 showed (bundle of 22:01Z)

It passes its criterion's P1, P2, P4 and P5; P3 holds for 230 of 231 laws, the one stopped below 4,096 listed.

| what | study 180 |
| --- | --- |
| the sync | 49.7 minutes; 230 confirmed, 1 with no chain to compare, 0 denied; 108 candidate zones, 72 classes |
| the order of the check | the largest term set first: the first 52 laws judged all score 1; the 53 of 27 were laws 53 to 117; the two of 38 laws 168 and 169, at minute 33 |
| a score here | none: the first point of a score needs two sizes from 4,096, so 16,384; the dex is read to 4,096 |
| the lattice control before its search | seeds 0 to 5 at five sizes in the seeds campaign, 30 runs, six at a time |
| its search | 59 steps in 40.0 minutes (179: 45); 16 workers evolving 43% of that time; then confirming |
| its confirmation | 102 of 135 runs done 4.8 minutes in, each law run again from 64 |
| the blind draw | 591 runs queued, not one run in 95 minutes: the fleet was in the zone search throughout |

**Two things said at 910 were wrong.** Its notes said 180's confirmation would stand as 179's did. It does not: what
starved 179's was 908's pass reading the scores again, which 909 removed, and in the zone search the blind draw does
not run at all. And study 181's P3, a step read a median of three minutes after it is bought, cannot be read from a
bundle: a step kept no time, and the search's campaign has no decisions to time it by.

## The dex studied (`tools/dex_patterns.py` on the same bundle; 230 laws, 8 starts, to 4,096)

1. **What the scores are.** The 2 laws of 38 and the 4 of 19 want degree 2 on paper and read d 1.0 on every start:
   rings and chains, from empty too. All 53 laws of 27, two term sets, each one law's older neighbourhood, want degree
   7: the bcc lattice of degree 8 is thinned to 7.07 (0.13 accepted moves a node) and still reads 3.0 to 3.07; the
   tesseract, degree 8 too, reads about 4 on 29. From empty they stay empty (29) or grow to degree 7 with no reading.
   The 162 laws of 1 are a lattice left as it was (146 lit lattices unmoved).
2. **Nothing grows two dimensions.** 10 of 230 laws read anything from empty or random; the highest is 1.44.
3. **A lattice reads as itself where the law barely moves it.** Of 1,310 lattice starts 308 read their own dimension;
   one threshold, at most 0.165 accepted moves a node, says which for 1,290 (98%): 147 of the 308 never moved, 71
   moved under 0.05. Where the law's terms want the lattice's degree or one less, 166 of 274 stand; elsewhere 142 of
   1,036.
4. **Much of a fingerprint is the instrument's answer to the lattice.** On lattices no law moved: the 2D ones read
   d_s and d_V from 256 and all four probes from 1,024; bcc and fcc read d_s and d_V alone, from 1,024. Which probes
   read from which size names the lattice, not the law.
5. **128 lattice starts read a dimension not their own**: 64 near 1 (19 laws); of the other 64, 55 read above their
   lattice's (shortcuts added), median 0.34 moves a node. Whether those are spaces is a question for larger N.
6. **The plainest pattern** (which lattices stand, a ring-maker or not, what empty does) has 30 values, 20 sets of
   standing lattices; inside term sets 89 candidate zones (910's rule: 113).
7. **Where the time goes**: 72% of the check's evolving time is at 4,096, half of all of it there on starts that
   read nothing. The dark starts mostly end at the degree the law's terms want (704 of 1,387).

**The operator's barcode on the same data** (four sizes by eight starts, one number a start, quarter steps): 114
candidate zones where 910's rule gives 113, cut otherwise: 910's zone of 28 parts 18 and 10 at 4.25, its tesseract
start running from 3.92 to 4.49 across the family. 402 of 453 lit starts lie within a quarter of a whole number. The
one number cannot hold d_w, the walk's own exponent, and d_s, d_V and d_B are more than a quarter apart on 128 of 450.

## The criterion, set before the change

* Nothing study 181 measures changes: the search's judge, its steps and the fingerprint's likeness are 910's.
* The dex's laws are run again best recorded score first, and a recorded score is shown from the dex's reading in.
* The law in focus runs on the design's three seeds, and not again beside a search that reads it itself.
* A step, a term switched off and an edge keep when they were bought and read; a zone keeps its pace.
* Both drawings of a law's light are on the Dex page; the one by size judges nothing.
* Study 182's criterion holds only predictions a bundle can be read for.

## What changed

1. **Best first** (`study_seed.reading_order`): the dex's laws are put in by recorded score; to 910 by term set.
2. **Recorded scores on Home** (`dex_check.scores_of`, `note_scores`, the flag `dex_scores`; `landscape_worker`,
   `law_order.law_rank`): a law this folder cannot score yet shows the dex's score, ticked once its chains are
   confirmed here, and is ranked by it after every score read here.
3. **Three seeds** (`focus_plan_1.json`, `seeds.times` 1; `focus.start_next`): no second three, and a law a search
   reads in its own campaign is not also run in the seeds campaign. The lattice control runs 15 runs where 180 ran 30.
4. **The pace** (`zone_search.pace`, `put_utc`, `read_utc`): in a search's summary and benchmark and on its zone,
   with the zone's `judges`.
5. **The Dex page**: the laws alone stay open when the page is drawn again; the zones' shapes are gone; a second
   column draws each light by size, a block a size and a switch a start in its own colour, then each lit start's one
   number with its quarter step (`fingerprint.readout`, `quarter`, each start's `lit`; `dex_groups.bar`); a searched
   zone shows its central law and folds its laws under it with their count; the panel says what a search does now;
   a blind draw held by the zone search is said held, not "now on" (`zone_live.order`).
6. **`tools/dex_patterns.py`**: the study above from any bundle. **Study 182** (`docs/OPERATIONS.md`).

## What it does not do

* **The search made faster** (913): P1's 59 points are about 6 core-hours with their probing, 23 minutes with every
  worker busy, so
  idle slots alone give 1.7 times at most. The levers are one seed to scout, a line sampled wide in one round with
  its edge fitted, and several zones at once; built after 181's and 182's bundles say what 910's loop does.
* **A formula.** Over N each curve is fitted (constant, power, log); over the parameters nothing is. At zero
  temperature (208 of 231 laws) a move is taken when the energy does not rise, so a lattice is frozen exactly where
  every single move raises it: a set of inequalities linear in the couplings, computable on paper. Not built; the
  dex's families span a factor of two in their couplings, too little to test a plane on.
* **The fingerprint's rule**: unchanged. The barcode is drawn, and counted in the notes, not judged by.

## For the operator

Questions, each with its numbers, in `docs/ROADMAP.md`, "Questions for the operator" (open, from 911): which zones
are worth the fleet, when all the dex's light above d 1 is a lattice left standing; whether a lattice thinned by an
eighth is "changed" for the score; whether an unmoved lattice needs probing; the frozen zone on paper; the blind draw
waiting behind 113 zones.

## Acceptance, line by line

| the acceptance | the test |
| --- | --- |
| the dex read best recorded score first; a recorded score known from the reading in, its verdict following | `tests/integration/test_a_dex_is_read_again_law_by_law_to_its_level_postgres.py`, `test_the_dex_is_grouped_by_its_laws_fingerprints_as_it_is_checked_postgres.py` |
| the top list ranked by a score here, then the recorded one; the card says which | `tests/unit/test_the_top_list_ranks_every_scored_law.py`, `tests/ui/dashboard_smoke.js` |
| three seeds for the law in focus; study 182 on its criterion | `tests/unit/test_study_182_shows_the_dex_as_it_is_read.py`, `tests/integration/test_study_182_starts_with_four_blind_batches_postgres.py`, `test_a_focus_runs_beside_the_blind_draw_postgres.py` |
| a step's and an edge's times, a search's pace | `tests/unit/test_the_zone_search_judges_its_centre_where_its_steps_are.py`, `tests/integration/test_the_first_zone_is_searched_by_stepping_and_halving_postgres.py` |
| the light by size, its quarter steps, d_w left out; likeness unchanged | `tests/unit/test_a_law_s_fingerprint_groups_the_dex_before_anything_runs.py` |
| the Dex page: the fold, no shapes, the second column, a searched zone folded, a held blind draw | `tests/ui/dashboard_smoke.js`, `tests/unit/test_a_held_blind_draw_is_not_said_to_run.py` |
| the dex's patterns from a bundle | `tests/unit/test_the_dex_patterns_reading.py` |
| the full lane green | the Verification below |

## Verification

4341 passed, 41 skipped in 1651.53s (3 lanes at once)
