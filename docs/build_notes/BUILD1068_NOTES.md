# Build 1068: the operator's push first, and a second push that runs

**Type: two fixes to what the fleet runs, a refusal said plainly, a reader that counts a wait it missed, and the
operator's bundle read; no engine, no schema, no frozen source** (`docs/agent/PLAN_1068.md`, its row 1068; the
operator, 2026-12-12 10:24 and 11:09). Made on 1067. No score, no decision of the decision engine, no certificate and
no output of a law changes. What changes on the fleet: a law the operator pushed takes slots within seconds as a press
does, and a law the push ended runs again when it is pushed again.

## What the operator's bundle showed

The bundle `study_192_2026-12-12T08-54-18Z` and the dex `dex_192_2026-12-12T08-41-26Z`, both made on 1067, read with
the tree's readers and by hand (every number below was computed from them; the full reading went to the operator as
`Study_192_read_at_1067.md` with its tables). 1067 started on the host at 08:22:15Z; the bundle holds 43 minutes of
1061 to 1067 at work.

**A law pushed a second time never started.** S192-C4-G7027 was pushed to 262,144, ran there from 18:40Z to 20:29Z on
the 11th and ended at its ceiling at 20:51:38Z; pushed to 1,048,576 at 23:53:42Z, its three seeds were made at
23:53:45Z and stood queued to the bundle's last run, 9 h 12 min. S192-C1-G14176, pushed again on 1067 at 08:27:13Z,
stood the same way for 38 minutes; the screenshot's law, S192-Z361-G0, pushed again at 10:19 local, said "queued,
none running yet". The cause, read from the code and shown by the tests below: a push that ends writes its law done
or stopped in the push's campaign (`push_ladder._end`), a worker takes no seed of a law in an end state in its campaign
(`claim_job`, `runnable_candidate_sql`), and pushing the law again put it into that campaign only when it was not
there yet (`push_ladder._held`), so it stayed done. While S192-C4-G7027 led the list, from 00:59Z to 08:20Z, the push's
campaign started not one run, twelve scouts waiting behind it, while the fleet kept 12.2 of 16 slots busy (the blind
draw 8.3, the central laws' readings 3.7). Of the push's 162 seeds at 65,536 and up in the bundle, 155 started at a
median of 1 s after they were made (nine in ten within 5 s, the slowest 529 s); of the other 7, one was a seed the
push let go (cancelled) and 6 stood queued at the bundle's end, the three of each law pushed again, both shown done in
the push's campaign by the laws table ("the push: ceiling"). The same stall follows a law the push
sends one size deeper on a surprise (`deeper_where_surprised`), which puts it back on the list after `_end`.

**1062's mend holds.** 107 runs of the zone and class campaigns 5, 7, 22, 25, 41, 43 and 46 (99 at 16,384) had stood
queued a median of 19.1 hours, the longest 23.5; all 107 began between 08:23:11Z and 08:43:25Z, within 21 minutes of
1067's start, and all are done. At the bundle no zone or class run is queued: 361 of the blind draw (the oldest 3.1 h)
and the 6 push seeds above.

**1065's mend is not tested yet.** All 42,326 slots given up fell between 05:00Z and 21:00Z on the 11th (42,311 in the
blind draw, 777 runs, a median 2.8 s each, one run 429 times), and none since, so the bundle neither confirms nor
refutes it. E6 reads 12.7% over the whole study (49.41 of 388.2 core-hours); its one idle minute, at 08:53:18Z, is the
bundle's own quiet window (no run under way from 08:52:30Z to 08:54:14Z while the reports were made).

**Study 192 against its criterion**, by the committed readers: C1 and C2 hold (55% of 44 zones told, 41 points over
the most common behaviour alone); D1 holds, 732 of 750 (98%), and D2, 55 of 583 (9%); E3 holds; E6 fails, above; E7
now reads 68 held and 2 missed of 3,825 (9aa5508cb4c6a150 and 602ad614a298f115, told dark on all eight starts at 256
and 1,024, read full on two at 4,096; no class missed and no word hidden); E1 and E2 as at 1055, E4 and E5 left out.
193's reader run dry: R1, 9,852 of 31,852 sizes from 1,024 ran shorter than a smaller size; R6 missed the stall
(below).

**The healing of the central laws.** 37 of 69 hold it at all three sizes; 23 of the 24 missing never ran in 192's
folder (read in from dex 191 as recorded) and cannot hold it there. 255 of 315 "restores" at 16,384 (81%) are on
graphs under 1% connected; on graphs at least 90% connected (340 cases of 16 laws) 24.1%, 14.7% and 6.8% restore at
1,024, 4,096 and 16,384. The fall with N reads as the bar tightening (the discrepancy in pooled seed spreads grows by
2.1 then 1.7 per fourfold N where a fixed residual grows by 2.0), and the harness drops what would tell; 1071 keeps it.

**Study192.md**, from another model: its 20 claims checked against the dex; its counts and tables reproduce row for
row; its advice to run the healing longer is weaker than keeping what the harness drops.

**R3 as committed would be judged on 24 cells** of the dex (the cells 193 runs again at twice their recorded moves a
node or more, to 16,384): two frozen, both empty graphs, and 15 that moved the same way. Replaying the laws whose
course the dex holds at 65,536 brings 72 more. 1073 takes it.

## What changed

- **The operator's push makes room as a press does** (`scheduling/pressed.py`, `pushed_waiting` and `makes_room`,
  `gsd-pressed-2`; `operations/modes.py`, `pressed_push`, `gsd-fleet-mode-4`). While the law first on the push list is
  one the operator pushed, the mode carries `pressed` (the law, and how many of its seeds fit at once: `at_once`,
  kept on the push's `depth_now` when its ladder queues a rung, three at most), and the mode's words say so. Its
  queued seeds in the push's campaign, three seconds old and as many as fit beside its running ones, are asked for
  beside the presses: with no worker free, the newest run of any other work gives its slot up, its seed saved, the
  zone's and the dex's work included; the freed worker's claim takes the push's seed first (as it did). A push the
  folder made (a scout, a zone's or a class's central law) waits for a free worker as before. One law the operator
  pushed leads at a time, as before. The fleet's order says it (`observability/fleet_order.py`, `gsd-fleet-order-2`).
- **A law the push ended is reopened when it is pushed again** (`operations/push_ladder.py`, `_held`,
  `ended_by_the_push`): the next step of its ladder sets it running again in the push's campaign, but only from a
  state the push itself wrote (its reason begins `decision engine: the push:`). On the host the stuck seeds of
  S192-C4-G7027 and S192-C1-G14176 start at the first push step after the restart, nothing pressed again.
- **More seeds at a size the push ran go to the push's campaign** (`operations/push.py`, `ran_in`, `press_refusal`,
  `press_campaign`): the screenshot's line ("more seeds are greyed at N=65,536, 262,144: this law has ended in campaign
  50 ...") named the law's home campaign while the push had run those sizes. Where a press is still refused (a size
  the push has not run, its home ended and run at another length) the line now says so in those words, and the law
  page's line under the table reads "+3 seeds is off at N=...: why".
- **R6 counts a run never begun** (`tools/study_193_reading.py`, `gsd-study-193-reading-2`): a run still queued at
  the bundle's last run is a wait to that time, and the words say how many of the waits are such. On the bundle of
  08:54Z it reads 6 pushed runs over ten minutes, all 6 not begun, where it read none (and 147 runs over two hours,
3 of them not begun, where it read 144). The criterion's words are
  unchanged ("no run of the push waited over ten minutes before its first attempt while a run of a later tier
  began"); 193 is committed again at 1073, where R6 takes the operator's push above the zone's work.

## What it does not change

A twin seed the push counts from another campaign (`kept_runs`) is claimed first, as since 1061, but makes no room;
a pushed seed's memory is admitted as before (one that does not fit waits for the memory hold, as a press does).

## The tests

- `tests/integration/test_a_law_the_operator_pushes_again_runs_and_leads_like_a_press_postgres.py` (new): a law whose
  push ended at its ceiling, pushed again, has its next size's seeds taken; seeds queued while it stood done are taken
  once the push steps; only a state the push wrote is reopened; a law the operator pushed makes room within seconds
  (two seeds waiting, the two newest runs of other work give their slots, the zone's among them, the oldest and the
  push's own run go on) and a push the folder made does not; more seeds at a size the push ran go to its campaign.
- `tests/unit/test_study_193_is_192_s_draw_again_at_a_run_length_that_does_not_fall.py`: R6 counts a pushed seed
  still queued while the blind draw began, and no wait where nothing else began.
- `tests/unit/test_a_press_a_rule_refuses_is_known_before_it_is_pressed.py` and `test_the_door_in_a_browser.py`: the
  refusal's new words.

## Started in the sandbox

Study 192's design on this build in a folder of its own (`.study_twice_1068`, schema `st1068`), two workers, started
as `docs/agent/ENVIRONMENT.md` section 9 says, a driver beside it acting as the operator (8 minutes in all). The first
law with its three seeds done at 64, S192-C1-G1 (01bf5d13f535), was pushed at 10:47:48Z; the mode said "S192-C1-G1 is
first on the push list, pushed by the operator: its seeds take a slot within seconds as a press does". Its seeds at
4,096 began 1, 8 and 19 seconds after they were made (two side by side on two workers, the third when one ended). Once
its 4,096 was read it was pushed to 16,384; those seeds began 1, 7 and 13 seconds after they were made, and **its push
ended at its ceiling at 10:49:24Z, the law written done in the push's campaign** ("decision engine: the push:
ceiling"). **Pushed again to 65,536 at 10:49:25Z**: the next step of its ladder reopened it ("the push: pushed again,
its ladder reopened"), queued three seeds at 10:49:30Z, and the first began at 10:49:33Z, 8 seconds after the push;
all three were done by 10:50Z. On 1067 those seeds would have stood queued. No run had to give its slot up here: the
blind draw's runs at 64 and 256 end within seconds, so a worker was always free in time; the slot given up for a
waiting pushed seed is shown by the PostgreSQL test above. The run was stopped, the folder removed and its schema
dropped. After it the reopening was moved into the decision store's one path (`DecisionStore.set_law_state`, which
takes a stopped law back with `stopped_ok`, as `test_one_decision_mechanism.py` asks), so its reason now reads
"decision engine: the push: pushed again, its ladder reopened"; the PostgreSQL tests were run again on it.

## What the operator does

Apply 1068 to 192's folder (one restart, the running seeds saved). Watch, within a minute of the start: S192-C4-G7027
and S192-C1-G14176, still on the list, start their seeds at 1,048,576 (about 8.5 GiB a seed on their page's price,
three side by side within the push's room); a law you push from then on has its first seeds running within seconds,
the newest runs of the blind draw or the zone giving their slots. In the next bundle: no push seed queued more than a
few seconds while other work began (R6 read dry), and `preempted_fleet_mode` attempts rising only by what your pushes
asked.

## On GitHub

1061 to 1068 go up as `build-1068` on `build-1060` (#106), as #107: 1067's archive as distributed, then 1068, with what
`main` and #106 hold beside the archives kept. Merge #106 first.

## Verification

5425 passed, 41 skipped in 1535.44s (3 lanes at once); the capacity lane, alone after it: 6 passed in 182.78s (0:03:02)
