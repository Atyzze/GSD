# Build 1039: the dex of a folder written again, one set of campaigns a class, and the dashboard's round 4

**Type: what the fleet runs, the dex's writing and the dashboard** (the operator, 2026-12-10: at 17:58 "Cant seem to
get a new dex out of it anymore", and "I meant 1 campaign per class, not per law"; at 18:03 "we still want a build
here in this context still that lets us export a new dex from study 191"; at 18:18, of the Dex page, "it just hangs,
and btw that input/output section should really be somewhere closer towards the top"; the dashboard's round 4 at
16:59, "continue"). Made on 1038. No engine, no schema, no frozen source, no decision rule and no output of a law
moves. Started in the sandbox with the dashboard on (below).

## The dex of a folder hung, and could not be written again for four hours

On the host, on 1038, the Dex page read "writing the dex… step 1 of 3 … 1h13m so far" while the dex before it had
taken 6m53s. A write pressed on the page ran as a thread inside the dashboard's API process, and its claim in the
database ("writing") named no process: whatever became of the thread, the claim held every write, the page's and
the controller's hourly one, until it was four hours old. The controller wrote its own dex inline, holding its loop
for the whole write. Now:

- **The dex is written in a process of its own** (`operations/dex_writer.py`), started by the page's press and by the
  controller's hourly turn alike (`dex.started`), owned by whoever started it and dying with it; the controller no
  longer holds its loop for a write.
- **The claim names its process** (pid, host and start), so a write whose process is gone frees the claim at once,
  and the page says where it stopped ("the write stopped at step 1 of 3, the chains run here checked against the
  record, its process gone before it finished"). A claim of another host still lapses after four hours.
- **The page says the part of the step**, live (the rungs, the laws, the runs, the dexes read in, the chains checked,
  the register, the heal, what is written out), each part's time as it finishes.
- **Stop and write again** (admin, on the Dex page while a write runs): the writer's process is stopped and a new
  write started. A claim held by a process that is not a dex writer is never stopped from the page.
- **The Dex page's dex in and out comes first** (it was the tenth panel down).

What held the 1038 write is not known: the bundle of 16:48 predates it. A slow write now names its part.

## One set of campaigns a class, never one a law

Study 191's bundle of 16:48: the focus held 120 "classes" with campaigns of their own, 112 of them a single law with
no class number yet ("the class of S191-C8-G5383"), each with its own N, S and E campaigns: 366 campaigns, 221 of
them empty. Since 1014 a law the focus took before it was classed was held under its own label "until it has one".
Now a law with no class number runs in the shared campaigns (the focus's N and S, and the shared edges campaign), and
only a numbered class makes campaigns of its own (`focus.UNCLASSED`, `focus.class_campaigns`). A law stays where it
was found; a class's campaigns hold every law of the class the focus takes. 191's per-law campaigns rest as 1038 lets
them; a new study makes none.

## The dashboard's round 4

The target of `PLAN_DASHBOARD.md` held in the release, and the soak on the research host made the operator's ordinary
use rather than a command of ours (how each part works: `docs/TOOLS.md` and `docs/ARCHITECTURE.md`):

- **The dashboard's own record** (`services/dashboard_record.py`): the door times every request it answers, route by
  route; a row a minute for the API and the web (cores, memory, door, each route's count, 4xx, 5xx, median, p99,
  slowest), the web's handed to the API on the loopback call that carried its import set; kept in
  `var/log/dashboard_record.jsonl` and carried once in every study bundle (never once a campaign: 366 copies at 191);
  the System page's capacity panel says the last hour.
- **The reports' status rebuilt on a steady beat** while asked (`Shelf(steady=True)`), so its database work is the
  same at one viewer as at fifty (it was 8% to 25% lower at one, set by when the viewer asked).
- **`tools/load_dashboard.py`** (`gsd-load-dashboard-2`): the servers' CPU and memory, the opening burst said apart,
  the press on the operator's lane, the servers given their fingerprint once as the supervisor gives it (without it
  150 first pages each hashed the tree, 28 s a page, which the host never sees), and `judge` against `TARGET`.
- **The capacity lane** (`tests/capacity`, `tools/test_suite.py --lane capacity`): 50 viewers of three tabs and one
  browser of twenty, run alone after the full lane in the release, its line beside the full lane's below.
- **`tools/dashboard_soak_reading.py <bundle>`**: the target judged from a bundle's record over its latest stretch
  without a restart, the fleet's runs an hour beside it.

## Measured

`tools/load_dashboard.py`, the press every 8 s, the sandbox's two cores shared by the servers and the clients:

| run | queries a minute | servers' cores | servers' memory | overview p99 | reports' status p99 | landscape p99 | the press, slowest | opening page p99 |
|---|---|---|---|---|---|---|---|---|
| 1 viewer, 3 tabs, 60 s | 158.7 | 0.01 | 56 MB | 8 ms | 3 ms | 4 ms | 0.01 s | 6 ms |
| 1 viewer, 20 tabs (10 hidden), 60 s | 165.3 | 0.03 | 57 MB | 6 ms | 4 ms | 6 ms | 0.07 s | 61 ms |
| 50 viewers, 3 tabs, 120 s | 159.3 | 0.24 | 68 MB | 9 ms | 8 ms | 15 ms | 0.07 s | 0.28 s |

None refused, lost or failed a request; no viewer's request read the database.

## The sandbox

Study 192 from empty on this tree, the dashboard on, two workers, 360 s: the controller's first dex and a press of
"write the dex" on the page were each written by a writer process of its own (its pid in the claim; 0.7 s and 0.5 s
for its steps), the claim gone once each ended; the record wrote a row a minute for the API and the web; the run
ended 0, no traceback. The PostgreSQL tests of the focus, the zones and the dex (49 files, 155 tests) pass.

## The tests

`tests/unit/test_the_dashboard_measures_itself.py` (routes without ids, a row a minute, the door's timing without a
kept-alive wait, the web's rows reaching the API, the file trimmed to whole rows);
`test_one_bundle_for_the_whole_study.py` (the record once a study, never once a campaign);
`test_a_snapshot_is_built_once_however_many_ask.py` (a steady snapshot rebuilt when due, and only while asked);
`test_a_soak_is_read_from_the_dashboard_s_own_record.py` (a quiet soak holds, a restart's earlier stretch set aside,
each miss said); `test_a_viewer_s_request_never_touches_the_database.py` (the tool's second contract);
`tests/capacity/test_the_dashboard_holds_a_room.py` (the target, in the release); `test_the_dex_is_written_every_hour_a_seed_was_read_and_says_its_steps.py` (the write in a process of its own, one at a time, stopped and written again, a gone process frees the claim, the part of its step said); `tests/integration/test_a_study_is_seeded_from_a_dex_and_writes_its_own_postgres.py` (a real writer process writes the folder's dex); `test_a_class_runs_in_its_own_campaigns.py` and `test_a_focus_runs_beside_the_blind_draw_postgres.py` (a law with no class number makes no campaigns).

## Verification

5261 passed, 41 skipped in 1511.47s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.27s (0:03:03)
