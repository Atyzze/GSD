# Build 1037: one stream for every browser, and a study of 366 campaigns

**Type: the dashboard's capacity, round 3 of 4 (`docs/agent/PLAN_DASHBOARD.md`), on the operator's word of
2026-12-10.** Made on 1036. No engine, no schema, no frozen source, no decision changes; no output of a law moves;
what the fleet runs does not change; no package added.

## Found on the host

The operator's System page on 1036 (14:05): 366 campaigns rebuilding their overviews, all of them, 3 at a time; the
header's snapshot 125 to 151 s old; the API at 93% of a core. Study 192's population is its blind batches and every
focus campaign of the study (`live_population`), its classes' campaigns among them: 366 by then. The study's view
rebuilt each one's overview every tick (0.6 to 2.6 s each) and each one's landscape every 16 s, and merged the 366
again for every page that asked. The sandbox's harness had used 5 to 12.

## What changed

- **A campaign with nothing to do is rebuilt every 10 minutes** (`study_scope.busy`, `IDLE_TTL_SECONDS`): an overview
  that shows no lease, no running or queued run and no active law, or a paused campaign, is due again after 10
  minutes, its landscape too; a busy one each tick as before. Idle ones due again are queued only while a turn is
  free, so a busy campaign never waits behind them. The study's age is its busy campaigns' age.
- **The study is merged once a change** (`Scope._merged`), not once a page; it answers with the campaigns it has and
  names the ones still being built (`waiting_for`, `stale`) instead of waiting for all; an operator's press no longer
  marks every overview old (a pause still does).
- **One event stream for every browser** (`services/web/fanout.py`): the web process follows the API's stream once
  and gives each browser the hello and every frame; 200 followers, a follower 64 frames behind let go, a quiet one
  pinged every 20 s, the stream opened again 2 s after it ends. The API holds one stream however many follow (it held
  one a browser, 8 at most). A work event no longer makes every tab ask for the header, which a tick already does.
- **A full door refuses at once** (`services/door.py`, the web's and the API's one bounded server): no thread free in
  0.5 s at the web (2 s at the API) is answered 503 with `Retry-After: 2`; the web holds 512 connections (256).
- **Answers go compressed** (`streaming.compressed`): JSON, text and scripts of 1 KiB or more, gzip to a browser that
  takes it, the revision made weak so the API still answers 304.
- **The System page**: the memory ledger is a snapshot of 15 s, read once for every viewer; the capacity panel is read
  on its own, so it shows while the rest of the page waits; a long list of campaigns rebuilding is counted.
- **aiohttp is not adopted** (the operator's question of the morning): with the stream followed once, the threaded
  servers hold the measured target below, and rewriting both processes' handlers as coroutines moves every route and
  the tests that drive them for no gain at a room's size. It stays the step for hundreds of viewers.

## Measured

`tools/load_dashboard.py`, 3 tabs a viewer, 40 s, the press every 8 s:

| viewers | build | reports' status p99 | overview p99 | the press, slowest | failed | streams refused | API threads busy |
|---|---|---|---|---|---|---|---|
| 10 | 1036 | 7 ms | 8 ms | 0.07 s | 0 | 12 | 9 |
| 10 | 1037 | 86 ms | 6 ms | 0.06 s | 0 | 0 | 2 |
| 30 | 1036 | 12 ms | 0.12 s | 0.01 s | 0 | 132 | 9 |
| 30 | 1037 | 7 ms | 8 ms | 0.12 s | 0 | 0 | 2 |
| 50 | 1036 | 0.22 s | 0.71 s | 0.27 s | 0 | 252 | 9 |
| 50 | 1037 | 0.14 s | 0.13 s | 0.50 s | 0 | 0 | 2 |

With every browser hearing the work and each tab then asking for the header, 50 viewers took the web's 256 threads
and the press waited 25 s; both are mended above. A study of 120 campaigns of 1 s each, 5 viewers, 90 s: 1036 rebuilt
252 overviews and had 114 still queued at the end, three slots busy; 1037 built each once (120) and had none queued
and no slot busy. The stand-in's database work fell from about 210 queries a minute to 90 to 120, its five
campaigns being idle. At 50 the modelled browsers, on the same two cores as the servers, ask less than their pages would.

## The tests

- `tests/unit/test_a_study_of_many_campaigns_rebuilds_the_busy_ones.py`: of 365 campaigns only the busy one past its
  tick is rebuilt and the study's age is its own; idle ones due again fill the free turns only; the study merged once
  until a snapshot changes; an answer with the campaigns it has; an idle campaign's landscape waits.
- `tests/unit/test_one_stream_feeds_every_page.py`: twelve pages, one stream upstream, one hello each, a page that
  closed let go.
- `tests/unit/test_the_web_holds_a_room_of_idle_connections.py`: a full door answers 503 with `Retry-After` at once
  and counts it; a large answer goes gzip with a weak revision and comes back 304; a plain client gets it plain.
- `tests/unit/test_a_snapshot_is_built_once_however_many_ask.py`: ten viewers, one memory ledger.
- `tests/ui/dashboard_smoke.js`: 366 rebuilding read "366 overviews (1, 2, 3, 4, 5, 6, …)".
- Changed: the relay test (`test_the_pages_hear_the_fleet_s_work_from_postgres_postgres.py`) is now the fan-out's; the
  tests that built a server on `api_main.ThreadingHTTPServer` take the standard library's; the memory ledger leaves
  the slot-bound list; a missing batch is named in an answer, not a wait; the four-second tick has the capacity's
  box beside the header's and the Dex and Top pages' (`tests/ui/live_law_check.js`).

## Verification

5236 passed, 41 skipped in 1595.55s (3 lanes at once)
