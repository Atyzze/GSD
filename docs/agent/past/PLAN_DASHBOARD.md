# The dashboard for a room: four rounds, 1035 to 1039

The operator, 2026-12-10, with a screenshot of the Reports page reading `HTTP 503: dashboard database capacity busy`:
"as soon as there are 3 tabs or more open to the webserver, it becomes extremely sluggish and later requests stop
working ... currently doesnt even let us generate a new report bundle anymore ... do a deep root cause analysis and
then propose a deep fix road map to address this issue permanently and for good with the needed tests as well". The
analysis and the roadmap were put to them as a document; their answers, the same day, are below, then "make the
acutal buiilds please". 1035 to 1039 come before the science plan of `docs/agent/past/PLAN_1035.md`, whose rows from 1036 now
begin at 1041; 192's first reading is read whenever its bundle comes, in any session.

## Their answers

| question | answer | what it changes |
|---|---|---|
| who the dashboard is for | "mostly because I have my public url on my github page so anyone can visit, we should accomodate a few dozen users at least ... but hundreds/thousands perhaps not" | a room of 50 viewers; the roadmap stops there |
| round 1 before the science | "yes, ... Id like to be able to get the study report" | 1035 is round 1 |
| a package for serving | "seems interesting ... worthwhile to work through our code base? especially if it can simplify some of our design patterns" | aiohttp at round 3 |
| the connection pool | "good ol psycopg, ...ill need guidance" | `psycopg_pool` at round 2 (below) |
| the dashboard's CPU | "a 2% target seems too strict" | one core at 50 viewers, web and API together; the fleet's throughput reported, not gated |
| law pages for anonymous viewers | "if it can be done cleanly ... we dont need the distinction at all" | one shared snapshot a law for everyone; the operator's priority is the control lane, not a second view |

## The target, held by the capacity lane from round 4

50 viewers with 3 tabs each for an hour; 50 opening the page within 10 s, every one answered; 20 tabs of one
browser, hidden or not, all updating; the header, the reports status and the landscape's meta under 300 ms for the
slowest 1%, no 5xx; a law page under 2 s cold and 300 ms warm; the study bundle and pause done within 2 s under full
load, every time; the dashboard's database work within 5% from 1 to 50 viewers, its connections the pool and one
listener; at most one core; back under target within 30 s of a burst; memory flat within 5% over a 4-hour soak.

## The rounds

**1035, round 1, made** (`docs/build_notes/BUILD1035_NOTES.md`): one event stream a browser, hidden tabs silent,
`Retry-After` honoured, a deadline on every fetch; the control lane; a slot held only for the work; one scan of the
study; every read's deadline passed from the proxy to the database; the failing batch named; `/api/capacity` and the
System page's panel. As built, against the analysis: a viewer waits for a slot at most half the time its proxy has
left (0.6 s for a 1.5 s route), and a read's statement stops at what is left, or 30 s with no deadline; the 10 s comes
with round 2's pool. Its gate as measured: ten Chrome tabs answer within 1 s on one stream; the bundle is made under
the reproduction's load every time and the scan runs once; the reports status still met a full pool once in 34.

**1036, round 2, made** (`docs/build_notes/BUILD1036_NOTES.md`): a viewer's request never touches the database.
The harness in the tree (`tools/load_dashboard.py`); one general shelf of snapshots (`services/api/snapshots.py`)
made from the overview's cache, the Reports page's status on it; a law's shared answers served old while one rebuild
runs, a reading marking them old; the producers, the viewers' reads and the control lane on one `psycopg_pool` pool;
the web process without Nagle's wait; and what the host showed on 1035 (the overview rebuilds held all four slots,
so every other read was refused): the rebuilds take turns, at most the slots less one. As built, against the analysis: a shelf is rebuilt when an asker finds it old,
not on `gsd_work` (that comes with round 3's one listener); the campaigns overview, names, fleet order, the gate and
the landscape's meta were already one shared answer or a file, and stay so; the System page's own reads (the memory
ledger, performance, schema, calibration) still read under a viewer's slot on each ask, and go onto shelves at round
3. Its gate as measured is in the notes.

**1037, round 3, made** (`docs/build_notes/BUILD1037_NOTES.md`): one stream for every browser, and the host's
study of 366 campaigns (its System page on 1036: every campaign's overview rebuilt each tick, three at a time, the
header two minutes old): a campaign with nothing to do is rebuilt every 10 minutes, its landscape too, and the study
merged once a change. The web process
follows the API's event stream once and gives it to every browser (`services/web/fanout.py`), so the API holds one
stream and one connection however many follow; the web and the API share one bounded server that answers 503 with
`Retry-After` at once when full (`services/door.py`); JSON, text and scripts go compressed; the System page's memory
ledger is a snapshot and its capacity panel is read on its own. As built, against the analysis: **aiohttp is not
adopted**. With the stream followed once, the threaded servers hold the target in `tools/load_dashboard.py` (the
notes' table), and rewriting both processes' handlers as coroutines would move every route and the tests that
drive them for no measured gain at a room's size; it stays the step to take if the dashboard is ever asked to hold
hundreds. The shelves are still rebuilt when asked, not woken by `gsd_work`. The performance, schema and calibration
reads of the System page still take a viewer slot when asked.

**Seen beside it, not the dashboard's**: on the same page the controller's heartbeat was 102 s old at 95% of a core,
its verdict `SCHEDULER_SNAPSHOT_LAG`, with 366 active campaigns: the fleet's own loop at that many campaigns is a
question for the plan after round 4. **Taken first, as 1038** (`docs/build_notes/BUILD1038_NOTES.md`; the operator
at 14:18, "right 1 campaign for each class ...too many classes, that should reaaaly be consolidated", and at 15:24,
"yes continue" to option A): a class's own campaigns rest once every law of them is decided, nothing of them is
queued and the focus has moved on, and wake when work is put into them, so the controller passes only campaigns
with something to do. Option B, one campaign a part for the whole study with the class a column of the law, is
the step after if the count of active campaigns still grows; it touches the schema and every reader of a campaign.

**1039, round 4, made** (`docs/build_notes/BUILD1039_NOTES.md`): the capacity lane runs alone in the release after the
full lane, two runs of `tools/load_dashboard.py` judged against the target (50 viewers of three tabs at 0.24 of a
core, the header's p99 9 to 15 ms, the press 0.07 s, the database work within 5% of one viewer's once the reports'
status rebuilt on a steady beat); the CPU measured in every run; and, for the soak, the dashboard measures itself a
minute at a time and the study bundle carries the record, read by `tools/dashboard_soak_reading.py`, so the soak on
the research host is the operator's ordinary use and the bundle they send. As planned:
**1039, round 4: the capacity gate and the soak.** `tools/test_suite.py --lane capacity` in the release gate with the
target above; the CPU budget measured in every run; a 4-hour soak on the research host, its numbers filed with the
readings and the fleet's throughput beside them. Gate: the whole target on the research host with the fleet running.

## The two packages

**`psycopg_pool`** (`psycopg-pool` 3.3.4, one dependency, `typing-extensions`): the psycopg project's own pool.
`configure` applies the session settings once a connection (`PostgresConnection._open` applies three on every
request today); `max_size` bounds the dashboard's connections and `max_waiting` refuses past a full queue; `check`
replaces a connection a restart broke; `get_stats()` feeds `/api/capacity`. Tried here on PostgreSQL 16: a pooled
request 0.11 ms against 5.1 ms for a fresh connection, the 10 s statement timeout on every pooled connection, askers
past the queue refused at once. `PostgresConnection` learns to wrap a connection it is handed, so `Repo` works
unchanged; `LISTEN` and advisory locks keep connections of their own; the fleet's services keep theirs.

**aiohttp** (3.14.5, seven small dependencies), for both processes: one event loop holds dozens of idle connections
and streams without a thread each (the caps of 64 and 16 threads and the blocking accept go); a stream is a
`StreamResponse` fed by one broadcaster; compression, static files, middleware and a kept-alive client for the web to
API hop are built in, so most of `services/web/streaming.py` and the hand-written framing, body limits and keep-alive
timers go. Every handler becomes a coroutine and heavy work stays off the loop. Not chosen: Starlette with uvicorn
(two packages for the same), asyncio alone (an HTTP parser of our own).

## The harness

1034's own servers over a timed stand-in database (an overview snapshot 1.2 s, a small query 25 ms, a connection 5
ms, a landscape 20 s, a work event every 2 s, five batches; the 45 s scan assumed, not measured), driven by modelled
browsers (six connections each, the pages' own pollers) and by a headless Chrome on the shipped pages. Sent to the
operator beside the analysis (`dashboard_capacity_harness.zip`); it becomes `tools/load_dashboard.py` at 1036. The
sandbox has two cores, shared by servers and clients: on the research host, slower queries and the fleet beside them
put the counts where trouble starts lower, not higher.
