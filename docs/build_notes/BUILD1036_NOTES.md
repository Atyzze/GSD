# Build 1036: a viewer's request never touches the database

**Type: the dashboard's capacity, round 2 of 4 (`docs/agent/PLAN_DASHBOARD.md`), on the operator's word of
2026-12-10.** Made on 1035. No engine, no schema, no frozen source, no decision changes; no output of a law moves;
what the fleet runs does not change. One package is added, `psycopg-pool` 3.3.4 (the psycopg project's own pool, its
one dependency already installed with psycopg), on the operator's word ("good ol psycopg, ...ill need guidance"):
declared in `pyproject.toml` and `uv.lock`, so the folder's first `uv run` on 1036 installs it.

## Found on the host first

On 1035 the operator's Reports page read "reports busy" and the header "overview refresh failed" (2026-12-10 12:39):
the four database slots were held by the batches' overview rebuilds, every batch rebuilt each tick, so a rebuild
waited its 16 s for a slot and failed, and every other read was refused; 1034 showed the same as "API warming", and
1035 made a page wait 1 s for a slot where 1034 waited 2. Rebuilt here with 12 batches of 2 s each, 3 viewers:
1035 refused 90 of 135 reads of the reports' status, all four slots held by "overview rebuild".

## What changed

- **The rebuilds take turns** (`Shelf(turns=...)`): the overviews are rebuilt at most three at once (the slots less
  one), so one slot is always left for the pages and the shelves; a rebuild waits up to 60 s for its turn, and one
  that waits longer is let go, not counted as failed. The study's view reads its age by those three
  (`overview_slots`). A page waits up to 2 s for a slot again (half the time its proxy has left, as 1035 made it).
  The same 12 batches on 1036: 165 reads of the status, none refused, at most three slots rebuilding.

- **A viewer reads snapshots** (`services/api/snapshots.py`): one general `Shelf`, made from the overview's cache
  (its dicts, lock, refresh thread and error kept as one object, 74 lines out of `build_handler`): one producer a
  key, a rebuild started when an asker finds the snapshot older than its age, the last snapshot kept with its error
  when a rebuild fails, the first asker of an empty shelf waiting up to 5 s. The overviews and the Reports page's
  status are on it; the status was five database reads a viewer every 4 s, now one build every 2 s at most for all.
  An operator's action marks every shelf old.
- **A law's shared answers are served old while one rebuild runs** (`AnswerCache.answer(behind=...)`): up to 10
  minutes old, the rebuild taking a viewer slot with no asker waiting on it; a reading marks them old rather than
  dropping them, so a law page no longer waits after each probe ends.
- **The dashboard's connections are lent from one pool** (`db/pool.py`): inside a viewer's request, a shelf's rebuild
  or the control lane, `connect_database` lends a connection of a `psycopg_pool.ConnectionPool` (12, 32 waiting up to
  2 s, the rest refused, retryable), its session set once (`gsd-dashboard`, lock timeout 1 s, statement timeout 10 s)
  and the asker's statement timeout set on each loan (0.11 ms a loan against 5.1 ms a new connection); `LISTEN`s and
  advisory locks are cleared when it comes back, a connection the server ended is replaced. The event streams, the
  fleet and every other thread keep their own connections. `/api/capacity` and the System page show it.
- **The web process holds a room's connections**: 256 at once (64 before), and answers with Nagle's algorithm off: an
  answer on a kept-alive connection waited 40 to 50 ms for the browser's acknowledgement.
- **`tools/load_dashboard.py`**: the harness of the analysis made a tool (the servers in a process of their own over
  the timed stand-in database, browsers modelled as 1035's pages behave), `docs/TOOLS.md`.
- `build_handler` 1,159 to 1,085 lines, its bound lowered with it.

## Measured

`tools/load_dashboard.py`, 3 tabs a viewer, 40 s, the operator pressing make the study bundle every 8 s:

| viewers | build | database queries a minute (in requests) | reports' status p50 / p99 | overview p99 | the press, slowest | failed |
|---|---|---|---|---|---|---|
| 10 | 1035 | 1,238 (1,106) | 129 ms / 1.1 s | 0.65 s | 0.24 s | 34 of 1,322 |
| 10 | 1036 | 226 (4, the presses) | 2 ms / 6 ms | 10 ms | 0.06 s | 2 of 1,333 |
| 30 | 1035 | 1,988 (1,896) | 132 ms / 1.1 s | 50 s | 52 s, 1 of 2 answered | 157 of 6,856 |
| 30 | 1036 | 228 (0) | 2 ms / 14 ms | 0.38 s | 0.31 s | 6 of 3,045 |
| 50 | 1035 | 1,800 (1,668) | 252 ms / 1.2 s | 60 s | 59 s, 1 of 2 answered | 395 of 5,956 |
| 50 | 1036 | 214 (8) | 1 ms / 0.25 s | 0.95 s | 0.26 s | 20 of 3,164 |

The database's work no longer grows with the viewers. The failures left are a kept-alive connection closed as it was
reused (a browser asks again). With the web's 64 connections, 30 viewers still stalled the press 22 s and 50 for 67
s: its door, not the database. Above 8 browsers the event stream is refused (132 refusals at 30, 252 at 50; those
pages poll): one listener for every viewer is round 3. The browsers and the servers share two cores here; at 50 the
modelled browsers ask less than their pages would.

## The tests

- `tests/unit/test_a_snapshot_is_built_once_however_many_ask.py`: twenty askers, one build; a stale snapshot served
  at once while one rebuild runs; a failed rebuild keeps the last and says why; a rebuild with no slot free says so;
  rebuilds take turns and leave a slot for a page; a rebuild that waited too long is no failure.
- `tests/unit/test_a_stale_answer_is_served_while_one_rebuild_runs.py`: a law page answered from its last answer while
  one rebuild runs off the request; a failed rebuild keeps it; a reading marks it old; one too old is computed.
- `tests/unit/test_a_viewer_s_request_never_touches_the_database.py`: four viewers with three tabs make no database
  read on a request's own thread (1035: 530 a minute); the operator's press is answered beside them; twelve batches
  of 2 s leave the Reports page answered and no more than three slots rebuilding; an answer on a kept-alive
  connection does not wait for an acknowledgement (45 to 52 ms each without).
- `tests/unit/test_the_web_holds_a_room_of_idle_connections.py`: 150 open connections that ask nothing; a page is
  still answered at once (with 64 it waits).
- `tests/integration/test_the_dashboard_s_pool_postgres.py`: a connection lent and lent again, the asker's statement
  timeout on each loan, `LISTEN` and advisory locks cleared, a full pool refusing at once, a connection the server
  ended replaced.
- `tests/ui/dashboard_smoke.js`: the capacity panel draws the connections and the snapshots.
- Changed: the reports' status is no longer a slot-bound read
  (`test_the_api_s_anonymous_reads_wait_and_show_no_traceback.py`); `psycopg_pool` is declared
  (`tests/contract/test_imports_are_declared.py`); the web's connection count is 256
  (`test_the_page_and_the_fleet_s_seams.py`).

## Verification

5228 passed, 41 skipped in 1635.55s (3 lanes at once)
