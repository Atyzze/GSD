# Build 1006: Home is the blind map, each start size by size its controls

**Type: the pages: Home reads the blind draw alone, a table per start and size drives its plots, and the fleet's last
hour stands beside them** (the plan from 1002, `docs/agent/PLAN_1002.md`; the operator's notes of 2026-12-07 16:57:
"home is for blind map", "trying to make the home page show data across all campaigns was wrong", the top 100 to
"directly filter out all the ones already identified/associated with a known class", and "making the presentation the
controls to gather new data and also filter the data in the actual plots below"). Made on 1005. No engine, no schema,
no rule of the fleet changes; 1005's idle minute is read as a whole minute (the sandbox found it read an instant).

## What changed

**The blind map.** In the study's view Home reads the campaigns of `study_design.group` A alone: the landscape's
points and the counts above it (`study_scope.merge_landscapes` adds `blind_counts` and `blind_batches`, each batch's
landscape carrying its `group`), the Top 100, the chosen-laws line ("the blind draw") and the fleet ladder's candidates
and stopped laws. **every group** under Which laws, a group or a campaign chosen there, or a campaign chosen in the
header shows the rest; the panels say which. A law the dex has classed (its number from `/api/names`) leaves the Top
100 unless **laws already classed** is ticked; the landscape still draws it.

**Each start, size by size** (`observability/start_table.py`, `gsd-start-table-1`, `GET /api/starts`): the blind
campaigns' chains grouped in the folder by start and size (`CELLS` over `chain_runs`; `MEMORY` from each done seed's
last whole attempt, as the bundle's chains table takes it): chains, the share ended with no edge, a chain's seconds at
the median and 90th percentile (`percentile_disc`) and in all, median moves, the median chain's mean degree at its end,
each size's seed memory; counted run by run, in the dex pages' order and words (the given start said random). Home
draws one measure at a time; **the table is the plots' control**: a start's name keeps the landscape and the Top 100 to
the laws scored at that start (`law_score.chain`), a cell to that start read at that size or deeper, a second click
lets them back. Kept five minutes (`readings_route.STARTS`), given 20 s (`SLOW_ROUTES`). `tools/start_table.py` reads
the same table from a bundle (`of_bundle`), and a test reads both on one folder and finds the same cells.

**The fleet's last hour** (`GET /api/fleet-order`): 1005's `fleet_order.reading` over the hour to now, from the runs
that touch it (`rows.runs(since=...)`): each part's core-seconds, the runs that gave their slot up and what they lost at
most, the whole idle minutes and the idle seconds. Each of the two reads keeps only its newest answer.

## 189's blind draw, start by start

`tools/start_table.py` on 189's last bundle (15:53:20Z, blind batches 1 to 4; 1 s). A chain's median seconds:

| start | N=64 | 256 | 1,024 | 4,096 | 16,384 | 65,536 |
|---|---|---|---|---|---|---|
| empty | 0.01 | 0.01 | 0.07 | 0.48 | 0.54 | 0.97 |
| random | 0.01 | 0.01 | 0.07 | 0.52 | 1.14 | 3.62 |
| square | 0.01 | 0.01 | 0.07 | 0.56 | 2.01 | 2.72 |
| bcc | 0.01 | 0.01 | 0.07 | 0.60 | 2.65 | 4.20 |
| fcc | 0.01 | 0.01 | 0.07 | 0.57 | 2.31 | 4.29 |

Triangular, cubic and tesseract within 0.7 s of square; 4,092 chains a start at 64 for empty and random, 3,891 for
each lattice, 728 and 659 at 4,096, 21 at 65,536. The starts part at the 90th percentile: at 16,384 bcc's is 23 s
against 5 to 10 s, at 65,536 random's 134 s against 14 to 28 s. The median mean degree at the end falls from about 1
at 64 to under 0.25 at 1,024 for every start but random (0.83), is 4 to 5 at 4,096 where only the laws let through
run, and at 16,384 fcc's laws keep 12, bcc's 5. A seed's median memory: 60 MiB at 64, 147 MiB at 16,384, 454 MiB at
65,536. Read first with campaign 5 among the blind (`study.json` names it the focus's, group N), bcc's median at
16,384 was 19.8 s, a focus's neighbourhood: the scope is the reading.

## Not done here

Asking for seeds from a cell ("to gather new data"): a press asks for one law's seeds (`push.more_seeds`); a cell's
would ask for many laws', and its cost before it runs is 1009's question. A draw without a maximum ("perhaps we can
just leave out the maximum all together"): the blind batches keep their law budget; an endless draw needs its draws
predicted, so that what a class predicts is not run, which is 1009's let-through.

## The sandbox

Study 190 in a folder of its own, two workers, Home on loopback, from 00:55:54Z on the 8th. The two routes answered in
27 and 36 ms; the map named batches 1 to 4 of 6 blind; in a browser, the panels' words, the table and the hour drew
with no page error; a start, a cell, a second click, the measure chooser and **every group** did as above. The
folder's query and the bundle's reading gave the same cells on 648 chains read between two still reads. A merge into
the tree under the folder drained it at 00:58:33Z (the provenance fence); it resumed at 00:59:21Z. Two faults found:

* **An idle minute was an instant.** 1005 asked once a minute whether a run was queued and none running at that
  instant; runs at 64 take 1 to 8 s and a worker takes about a second to lease the next, so the instant called minutes
  idle that were not (Home named 01:02:46 and 01:12:46, runs ending at :45 and :46, the next at :47; over the hour to
  01:18Z, five more). Since 1006 a minute is idle when, the whole minute, a run was queued and none ran
  (`fleet_order.idle_spans`): none in that hour, while 188's stall of hours still reads idle. `idle_seconds` adds every
  stretch: 226 s in 104, the drain's 50 s the longest. 190's P7 ("no minute of the hour before the bundle has a run
  queued and none running") is read so, its words unchanged; 190 has not started.
* **A law not yet on the map lost its group**: the fleet ladder's fact took the whole `LAW_GROUPS` entry, so the line
  read "3 of 320 laws: the blind draw". `factPoint` gives the letter; an unknown campaign goes by `blind_batches`.

Resumed with both mended (01:20:02Z): "320 of 320 laws: the blind draw", and no whole idle minute, 298 s in all.

## The tests

`tests/unit/test_home_is_the_blind_map_read_start_by_start.py` (the table's rows, columns, words and queries; the
routes' time and cache; the hour's runs; the blind counts; a bundle's table and its reader);
`tests/integration/test_the_start_table_and_the_fleet_s_hour_read_postgres.py` (the cells in the folder, the memory of
a last whole attempt, the bundle's reading the same; the runs of an hour); `tests/ui/dashboard_smoke.js` (the blind
map and its lifting, classed laws aside, the counts, a law's group letter, the table as control, the hour);
`tests/unit/test_the_fleet_s_order_is_said_once_and_read_from_its_runs.py` (a lease's second no idle minute, a stall's
whole minute one). `tests/unit/test_home_reads_every_batch.py` keeps a batch's `group` apart in the study view.

## Verification

5067 passed, 41 skipped in 2025.62s (3 lanes at once)
