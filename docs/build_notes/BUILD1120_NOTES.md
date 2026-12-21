**Type: fix: a seed the operator presses for and a film get a slot whatever the fleet's mode; nothing a law puts out moves.**

# Build 1120: the pressed seeds and the films that never started

The operator, 2026-12-21 11:30, with 195's bundle of 11:26 (on 1119): "we queued 2 videos and 2 specific seeds and none of the work seems to start,
so before moving onto the next thing, first lets make sure the existing functionality works as expected which currently it clearly doesnt".

## What held them

- **What was asked**: two films, and three seeds pressed for with the "+" (law 334ee9a54f99 in campaign 5, the push campaign: seed 18 at 64 from the
  random start, seed 19 at 64 from the random and square starts, seed 18 at 1,024 from the random start), between 10:24:12Z and 10:24:51Z, eight
  minutes after the folder started on 1119.
- **Why nothing took them**: 195's dex had no work left since 00:16Z, and from 06:46:58Z the fleet's mode was the blind ladder on campaign 1 alone
  (`focus.json`, `push_now.mode`: "no law is pushed and no zone has work"), the blind draw, paused at a budget of 0. The maintenance service splits the
  slots between runs and probes by counting the work of the mode's campaigns only (`repo.refresh_scheduler_state`, `mode_campaigns`, 896). It counted
  no seed and no probe, so it gave 0 slots to runs and 0 to probes, and every one of the 16 executors rested (`executor._role` is `None` for every
  slot).
  - **The pressed seeds**: the claim takes them first whatever the mode (`pressed.claim`, `pressed.SAID`), and the mode's yield spares them
    (`lane_yield.mode_yield_reason`), but only a slot given to runs ever asks the claim. That gap was there before 1116; it shows only once the mode's
    own campaigns are empty.
  - **The films**: 1117 had them taken only by a slot given to runs (`executor._film_once`) and counted nowhere, so they waited the same way, and
    would have waited whenever the mode's campaigns held nothing.
- Reproduced first on 1119's code (`test_a_pressed_seed_and_a_film_get_slots_when_the_fleet_s_mode_offers_only_an_empty_campaign`, below): the
  mode the blind ladder on an empty campaign, a film asked, and the split gave 0 slots to runs.

## The change

- **The split counts the work beside the mode** (`repo.work_beside_the_mode`, in `refresh_scheduler_state` after the mode's own work and its
  first step): the seeds pressed for in a campaign the mode does not offer (`pressed.beside`: those waiting and those running; the ones inside the
  mode's campaigns were already counted), and the films a slot may take now (`films.counted`: those waiting, at most `AT_ONCE` less those running,
  and those running). A slot given to runs then claims the pressed seed (`pressed.claim`) or the film (`films.claim`), and reads the seed's probe
  after it by its own job, in any campaign (`executor._probe_what_it_grew`).
- What it does not change: a seed of a campaign the mode does not offer that nobody pressed for still waits for its mode (campaign 5 is the push
  campaign; counting its own work would start its ladder on every worker, which nobody asked for).
- No engine, probe, score, decision, schema or frozen source changes; `tools/outputs_of_a_law.py --against` the record 1119 wrote, with the same calibration table on both sides: 0 outputs changed.

## Study 195 has ended (the bundle of 2026-12-21 11:26, on 1119)

Every one of its 754 members has ended in campaign 4 (654 done, 382 stopped, 24 parked, the stopped including the 306 archived), its last run at
00:16Z. Its reader still calls it a progress reading, "1 still going": law 679b013f2996, parked at N=64 ("made no work": its seeds there all ran,
nothing in flight), whose last decision held it rather than stopping it, and the readers count a law as ended only by its decision's action
(`tools/study_194_reading.ended`, `tools/study_195_reading.ended_of`). Those readers are held by the science freeze (from 1103: a study is read
on the reader its criterion was committed with), so changing what "ended" means is the operator's to say, and **1120 does not change them**.
Read with the parked law counted as ended (a patch to both readers, its test beside it, made and not applied), every bar holds:

| bar | holds | what was read |
|---|---|---|
| T1 no member differs from its record | yes | 0 of 754 laws differ on a chain of the same seed and length; matched to 65,536: 545 |
| T2 no archived law runs | yes | 0 chains of the 306 archived laws |
| T3 the run-length floor holds | yes | from 256, 293 of 8,052 seeds short of a smaller size's most: 131 as the floor allows, 161 never certified, 1 before its floor was recorded, 0 missed |
| T4 no seventh word | yes | none |
| T5 as many read at 65,536 as in 194 | yes | 654 from one start (bar 619), 404 from all eight (bar 402) |
| T6 as many read again by a space probe as in 194 | yes | 634 (bar 616) |
| T7 every chain carries its counts | yes | 99,387 chains: 0 without counts, 0 breaking an identity, 0 laws outside the list, 0 of 96,481 readings of no one run |
| T8 every stored mean is its seeds' mean | yes | 45,396: 0 differ, 69 not judged |

The degree predictor: 63 of 63 within 0.05 (worst 0.018). The shadow: 340 of 718 members would change class. Ended below 65,536: 100 (76 refused,
23 over budget, 1 made no work). On their word, the build after 1120 applies the readers' change (a law ends where its decision stopped or
finished it or its state is terminal), writes the freeze, and commits the reading as 194's was at 1099 (`study_194_reading.json`), with the
landscape against dex 194.

## What the operator does

Put 1120 over 195's folder (stop, unpack, start; no schema change). The three seeds and the films already asked are taken at once: the seeds first
(each read by the slot that ran it), then one film at a time, in the order asked. On the home page the first film shows its bar; on the law page
the seeds' readings come in under their starts.

## Tests

- Added `tests/integration/test_a_film_is_asked_queued_and_made_one_at_a_time_postgres.py`,
  `test_a_pressed_seed_and_a_film_get_slots_when_the_fleet_s_mode_offers_only_an_empty_campaign`: the folder's work all ended, the mode the blind
  ladder on an empty campaign; nothing asked, every slot rests; a film asked gets slots for runs (failed on 1119: 0) and loses them once made; a
  seed pressed for in another campaign gets slots, is claimed, and keeps its slot while it runs.
- The 19 test files that drive the scheduler or pressed seeds, run in the second tree before the gate: 90 passed.

## Verification

5744 passed, 41 skipped in 1982.62s (3 lanes at once); the capacity lane, alone after it: 6 passed in 184.38s (0:03:04)
