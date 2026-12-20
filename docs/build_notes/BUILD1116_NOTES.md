**Type: fix: the dex's open size leads its claims and never leaves a worker idle; the stall record says the size open; nothing a law puts out moves.**

# Build 1116: the free slots of study 195, mended

On the operator's word of 2026-12-20 21:45 ("agree with all recommendations, start building please"), to the plan of 21:11: the fix first, then the
films as 1117 to 1119, one film made at a time, each build delivered as its archive and a pull request.

## Study 195, read at 1116 (the bundle of 2026-12-20 20:49, on 1115)

A progress reading, not judged: 346 of 754 members read at N=65,536 (bar 619), 221 from all eight starts (bar 402), 99 ended below it (76 refused, 23
over budget), 309 going. Every bar that can hold so far holds: no member differs from its record (0 of 445 laws, 309 of 309 running match so far), no
archived law ran, the floor holds (275 of 7,128 seeds from 256 short of a smaller size's run: 110 as the floor allows, 161 never certified, 4 before
their floor was recorded, 0 missed), no seventh word, 93,179 chains with their counts and moves (12 set apart as caught in flight), 0 of 42,689 stored
means differ from their seeds'. 634 members are read again by a space probe at 4,096 or above (bar 616). The degree predictor: 63 of 63 readings
from empty of 18 laws within 0.05, the worst 0.018 off. 157 members finished between the bundles of 11:43 and 20:49.

## What held the free slots

`tools/fleet_reading.py` on the same bundle: 6 stretches of 5 s or more with 4 or more of the 16 slots free while seeds were queued, 668 s in 5.3
hours. Three are the operator's restarts for 1113, 1114 and 1115 (45, 45 and 61 s). The other three (431 s from 18:01:23Z, 53 s from 16:01:04Z, 33
s from 15:58:17Z) are one cause:

- Every waiting seed was at N=65,536 (1,014 at the start of the long one) and `claimable` by the claim's clauses, as 1112's record reads them; no
  memory hold, no deferral, no backend busy for long; every idle slot's last try was "nothing: no offer gave a seed (2 offers, 4 campaigns)",
  repeated about every 32 s.
- The two offers were the dex's campaign bounded at the size it was open to (`work_groups.claim_bounds`, `max_n` from `dex_verifying_to`) and the
  rest, which leaves the dex's campaign out while a size is open (`worker.offers`). The size is the smallest at which any law still has a run
  queued, under way or being probed (`operations/bottom_up.turn`, 1094, on the operator's word of 2026-12-16 20:08). One law back at a smaller size
  for late seeds pulled it down and held every seed above it.
- The runs table shows it: in the long stretch the only runs below 65,536 in flight were law ea12fa5d4993's seeds 0 and 1 at 16,384 (to 18:02:50Z
  and 18:07:34Z); 13 seeds at 65,536 started together at 18:08:10Z, its probe reading in between. In the two short ones, laws cd43f1d24291,
  92fa5e0df836, 4a9536b3f764 and a8345cabe68e ran their seeds 18 to 20 at 4,096 and 16,384; 8 seeds at 65,536 started at 16:01:45Z as two of
  them ended (one of the four ran on to 16:03:31Z, so this stretch is the less clean of the two).
- Cost: 1.23 slot-hours in the long stretch, 0.06 and 0.04 in the short ones, 1.33 in all, about 1.6% of the fleet's 5.3 hours there. The two
  stretches 1111 left unexplained (07:19, 89 s, and 07:48, 479 s, 1.05 slot-hours, all 1,690 waiting seeds at 65,536) fit the same pattern; their
  runs were not read here (that bundle is not in the session).

## The change

- **The open size leads, never bars** (`services/worker/main.offers`, `scheduling/work_groups.above_the_open_size`, `SMALLEST_FIRST`): while a size
  is open, the offers end with the dex's campaigns above it, `min_n` one past the open size, in the claim's new order `smallest_first`
  (`db/repo_jobs.claim_job`: size, then the queue rank, the law's admission and age). So a slot takes, in order: the zone, the dex at or below the open
  size, the blind draw, earlier laws' leftovers and the rest, and only then the dex's smallest size above the open one. The dex's own order stands:
  each law still runs its sizes from the smallest up (`SMALLER_SIZES_ENDED`, the floor from 256 in 195), and every size is still compared with its
  record. What changes: a seed of another law can start at the next size before every law at the open one is confirmed, where until now the slot
  stood idle. The operator's two rules met here: the dex from the bottom up (2026-12-16 20:08) and no queued run waiting on an idle fleet (998).
- **The stall record says the size open** (`observability/fleet_stalls.py`, `gsd-fleet-stalls-3`): a moment's `offered` carries `dex_open_to`, and
  `claimable_only_above_the_dex_size` marks a moment whose every claimable seed lies above it; `summary` counts such moments by the size open, `None`
  where no moment recorded the size (a folder of before 1116). `tools/fleet_reading.py` prints it under "Slots standing free while seeds waited".
- **The dex page's sentence** (`operations/bottom_up.SAID`) says the open size leads and never leaves a worker idle.
- No engine source, probe, score, decision, schema or frozen source changes. `tools/outputs_of_a_law.py --against` the record 1115 wrote, with the
  same calibration table on both sides: 0 outputs changed.

## What the operator does

Put 1116 over 195's folder when they choose: stop it, unpack over it, start it again with the same command (no schema change, no reset; the last
restart's dip was 17 s). What to watch: in btop, no stretch of 10 s and more with the CPU near 15% and the fan slowing while seeds wait, but at a
restart; in the next bundle, `tools/fleet_reading.py`'s stretches should be the restarts alone, and its line "every claimable seed above the size the
dex was open to" should count no moment with slots free. The dex page shows the open size as before.

## Tests

- Changed: `tests/unit/test_the_dex_runs_one_size_at_a_time_from_the_smallest_up.py`,
  `test_workers_take_the_dex_up_to_the_open_size_then_the_listed_laws_then_the_dex_above_it` (was `..._and_the_listed_laws_after_it`, which held
  that nothing of the dex above the open size is offered whatever else is free): the open size first, the listed laws next, the dex above the open
  size last and smallest first, and no such offer with no size open.
- Added: `tests/integration/test_the_fleet_takes_its_work_in_one_order_postgres.py`,
  `test_the_dex_s_open_size_leads_its_claims_and_never_bars_an_idle_slot`: on a folder of study 177's design, one dex law running at the open size
  (256) and another's seeds queued at 1,024 and 4,096, the stall record marks the moment as every claimable seed above the open size, and the slot
  that took nothing on 1115 takes the seed at 1,024; then a seed at the open size, the blind draw's seed and the dex's 4,096 are taken in that order.
- Changed: `tests/integration/test_a_stall_is_recorded_from_the_folder_s_own_database_postgres.py`: the contract `gsd-fleet-stalls-3`, the size open
  read (none there) and the summary's new count.

## Verification

5734 passed, 41 skipped in 2162.69s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.39s (0:03:03)
