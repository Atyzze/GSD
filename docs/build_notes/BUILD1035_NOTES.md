# Build 1035: the dashboard's first round, three tabs and the study bundle again

**Type: the dashboard's capacity, round 1 of 4 (`docs/agent/PLAN_DASHBOARD.md`), on the operator's word of
2026-12-10.** Made on 1034. No engine, no schema, no frozen source, no decision changes; no output of a law moves;
what the fleet runs does not change. The operator, with a screenshot of the Reports page reading `GET
/api/reports/status/1 → HTTP 503: dashboard database capacity busy`: "as soon as there are 3 tabs or more open to the
webserver, it becomes extremely sluggish and later requests stop working ... currently doesnt even let us generate a
new report bundle anymore".

## Why it broke

Measured on 1034's own web and API servers over a timed stand-in database, and in a real Chrome:

- Each tab held an event stream, one of the six connections a browser keeps to a host, and its pollers ran while it
  was hidden: six tabs of one Chrome froze within 30 s, ten failed every fetch.
- Four database slots served everything: every page's reads, the overview rebuilds, the landscape and the operator's
  own buttons (the study bundle's make and pause waited 2 s for one, then answered the screenshot's 503).
- Each Home tab whose study scan was cold ran the scan itself, under a slot: with three Home tabs and a 45 s scan,
  five scans ran at once and the slots were full 24% of the time.
- A slot was held while the answer was written to a slow reader, and by every reader waiting for a shared answer.
- The proxy gave a read 1.5 s; the API waited 1 s for a slot and then up to 300 s in the database, never told that
  the page had stopped waiting.

## What changed

- **The operator's actions have their own lane** (`capacity.View.control`, `GSD_DASHBOARD_CONTROL_CONCURRENCY`, 2):
  the study bundle's make and pause wait up to 10 s there, never behind a viewer's read.
- **A slot is held only for the work** (`dashboard_limit.Slots`, `held`, `within`): the answer is kept, the slot
  freed, then the answer written. A reader waiting for a shared answer (`answer_cache`, a wait with a deadline) holds
  none; the structure, curves, names, fleet order, gate and selection go through `dashboard_limit.cached`.
- **One scan of the study however many pages ask** (`campaign_manager._gathered_once`): a cold ask starts the scan
  apart from every page, under the fleet's own statement timeout; every ask while it runs, the first too, is told at
  once that the study's counts are being gathered once (503, retryable). Before, each cold page scanned under a slot.
- **Every read carries its deadline** (`X-GSD-Deadline-At`, stamped by the web proxy): work whose asker has left is
  refused before the database is opened (`dashboard_limit.LATE`); a slot is waited for at most half of what is left;
  the statement timeout is what is left (`db.connection.STATEMENT_TIMEOUT_MS`), and 30 s for a read with none.
- **One event stream per browser** (`system.js`, `followEvents`): its tabs elect one by a Web Lock (a localStorage
  lease off a secure origin) and it passes the stream's events to the others over a `BroadcastChannel`. A hidden tab
  polls nothing; a 503 with `Retry-After` is honoured with jitter; a fetch ends at 35 s, a POST at 330 s.
- **The pages say what is happening**: the Reports page reads "reports busy" for a retryable refusal before its first
  answer and keeps "offline" for a page that has lost its answer; the study header names a failing batch
  (`study_scope.failures`) instead of "API warming".
- **The capacity is shown** (`GET /api/capacity`, `gsd-capacity-1`; the System page's "Dashboard capacity"): each
  slot pool (in use, waiting, refused, the oldest holder and its route), the API's request threads, the event
  streams, the shared answers, what is being rebuilt, and the web process's connections.
- Both servers queue 128 connections at the door (5 before).
- The size ratchet: the API's generic reads move from `_get` into `Handler._read`, so `_get` leaves the list (527
  lines to under 400); `build_handler` 1,157 to 1,159 lines, its bound lowered from 1,160 to 1,159.

## Measured

The same harness, 1034 against 1035 (`docs/agent/PLAN_DASHBOARD.md`, "The harness"):

| | 1034 | 1035 |
|---|---|---|
| Chrome, 3 / 6 / 10 tabs of one profile: event streams held | 3 / 6 / 5 (the rest refused) | 1 / 1 / 1 |
| Chrome, 6 tabs: fetches failed | 15 of 15, each at 20 s | 0 of 15 |
| Chrome, 10 tabs: a fetch from the last tab, median | 1.6 s | 16 ms |
| 4 tabs, 3 on Home, a 45 s cold scan: scans at once | 5 | 1 |
| the same: make the study bundle refused, its slowest | 2 of 16, 22.1 s | 0 of 19, 0.18 s |
| the same: the header's overview, 95th percentile | 9.7 s | 0.19 s |
| the same: the study header "API warming" | 37 of 312 | 1 of 347, before any batch was built |
| the same: all four slots taken | 24% of the time | 20% |

The Chrome runs of 1035 ran beside this build's full lane on two cores. The Reports page's status read still met a
full pool once in 34 (1034: 2 in 26): every viewer still reads the database for itself, which round 2 ends.

## The tests

- `tests/unit/test_the_operator_s_actions_never_wait_behind_viewers.py`: every viewer slot held, the bundle's make
  and pause still answer at once; a held control lane says so and is retryable.
- `tests/unit/test_the_dashboard_s_slots_are_held_only_for_work.py`: ten Home pages, one scan, apart from them and
  holding no viewer's slot, not cut at a page's deadline; three readers waiting for a shared answer hold none; a
  reader that does not read a 20 MB answer holds none. `tests/unit/test_campaigns_overview_never_waits.py`: a cold
  ask no longer scans in the request (it did, once).
- `tests/unit/test_the_browser_keeps_the_admin_token.py` reads the fetch deadline beside the door, which it now uses.
- `tests/unit/test_a_request_keeps_its_deadline.py`: the time given shrinks from the proxy to the slot and the
  database; work no one waits for opens no connection.
- `tests/unit/test_the_study_header_names_a_failing_batch.py` and
  `tests/unit/test_the_capacity_endpoint_tells_the_truth.py` (each pool, thread and stream counted as held).
- `tests/ui/quiet_tabs_check.js` (`tests/unit/test_tabs_share_one_stream_and_hidden_tabs_stay_silent.py`): ten tabs,
  with Web Locks and with the lease, open one stream and all hear its work; a tab opened later knows it is live and
  opens none; a hidden tab asks nothing; a 503 is not asked again before its `Retry-After`; a fetch ends at 35 s. On
  1034's `system.js` each of these fails.
- `tests/ui/dashboard_smoke.js`: "reports busy" before the first answer; the System page draws the capacity.
  `tests/unit/test_the_api_s_anonymous_reads_wait_and_show_no_traceback.py`: the structure and the gate are no longer
  read under the route's own slot (they take one inside their shared answer).

## Verification

5208 passed, 41 skipped in 1597.47s (3 lanes at once)
