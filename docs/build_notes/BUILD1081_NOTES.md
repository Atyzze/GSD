# Build 1081: 193's failing step mended and guarded, one table on the law's page, a dex write that keeps what it read

**Type: what the folder runs (the push's ladder, the slot a central law's reading keeps), the dex's write, the Dex
page and the law's page; it changes what 193 runs and is applied with a restart.** No frozen source is touched
(`tools/science_freeze.py`: 79 sources, none drifted). The operator, 2026-12-13 20:12 and 2026-12-15 12:01 with 193's
bundle of 09:26Z and a screenshot of the Dex page: "writing the dex shouldnt take this long"; "we can drop '7 dex
written' as it isnt actually part of the progress as the other 6 are"; of the law's page, "now theres duplicate
information, also this 'the rest of the machine' is confusing, just drop that row, and time a seed shouldnt just be
time, it should also track memory", the three tables and the plot to "become 1 unified whole letting you queue
specific seeds for a specific start at a specific N" with "the progress bar of those seeds in the table itself"; of the
dex tab, "we dont want it, instead, these data points should be included in the default 'the chains over N' tab where
they show up as dotted lines instead of solid lines which are verified locally"; and, first, "a deep analysis of all
the available data and code" with "a proposed explicit roadmap for the coming 10 builds with 1090 being another
handover build". Made on 1080.

## Why first: the fleet stood idle

The screenshot's working line reads "the focus's step has failed 931 times since 2026-12-14T16:48:41Z (KeyError:
'kept' at operations/push_ladder.py, _step_law, line 524)", and under it "nothing is running now". The bundle agrees:
933 failures by 09:21Z, one about every 64 s; the blind draw's last law ended at 04:48:52Z and no run began after it;
45 laws stand on the push list and 48 seeds queued at 16,384 have waited since the 14th.

The cause, read from the code and reproduced in a test that fails on 1080 with that error at that line: 193's design
asks six seeds of a pushed law from N=4,096 and of a class's central law from N=1,024. A law pushed first and made
its class's central law afterwards has three seeds at 1,024 and is owed three more. The ladder found the size short,
asked for seeds, and then read `found[short]["kept"]`, a key that exists only where another campaign kept a run of
that size. None did (every campaign ran the same three seeds, 15 to 17), so the line raised. Two more things made it
stand for seventeen hours: the seeds it asked for were the design's first three, which the size already had, so
nothing was queued and the next step found the same size short; and the push's ladder was the one part of the step
that was not tried apart (927 guards each zone's search), so its error was the whole step's, the state was never
saved, the lead (S193-Z25-G0, read to 1,048,576 at 01:25Z) never ended, and nothing new was chosen. S193-Z27-G0 and
S193-Z361-G0 stand so on the push list; the bundle cannot name which raised, a failing step saving no state.

## What changed

- **A size short of the design's six** (`operations/push_ladder.py`, `owed`, `own_seeds`): what a size is owed is the
  design's seeds it has not run there, the campaign's own and those kept in another campaign counted; the seeds are
  named when queued (`_queue(..., named=...)`), never the three it ran again. A size whose six are all taken, one of
  them failed, is owed nothing: no seventh seed is bought and the size does not hold the law. The line that raised
  reads the kept count where there is one.
- **Each law of the push is a guarded part of the step** (`push_ladder._stepped`, `PART`, `step_parts.guarded`): a law
  whose push raises is noted under `the push of <label>` with its error and place, the state put back, and the law
  beside it stepped all the same. After three failures it is ended as failed with the error (`_let_go`, `LET_GO`): the
  next law leads, the folder's own push leaves it standing (`ended_by_the_push`), the operator's push asks for it
  again. The focus's step passes while a law of the push fails, and the page names the part.
- **A central law's reading keeps its slot against the mode** (`scheduling/pressed.py`, `one_unit`, `gsd-pressed-3`):
  a healing reading is a replay that starts over when it is cut. The mode's yield leaves it running, and a press takes
  its slot last. On the bundle of the 13th these readings had lost 35.4 of 56.7 wall hours to 655 such cuts, one
  replay starting 53 times; since then 0.27 of 46.7, the push's mode not cutting them. The rule stands for the zone's.
- **A dex write keeps what it read** (`operations/dex_kept.py`, new, `gsd-dex-kept-1`; `operations/dex.py`,
  `kept_by_the_last_write`; `operations/dex_claims.py`, `gsd-dex-claims-3`; `reporting/study_tables.py`,
  `evidence_rows`, `kept_seconds`): each law's probes' first sizes, each run's evidence rows by its artifact and
  weights, and each job's seconds by its latest measurement, in `var/dex_kept/kept.json.gz` under the build and the
  science; a write reads only what is not there, drops what no job holds any more, and the manifest's `took.kept` says
  what it spared. The host's write of 09:20Z took 99.2 s, 53.8 s on what the probes read of 711 laws and 21.6 s on the
  evidence of their runs. The first write after applying reads all of it once more.
- **The Dex page's strip is six steps** (`observability/measurement_register.py`, `operations/dex_strip.py`,
  `gsd-dex-strip-2`, `map.js`): import, re-run, classify, bounds, push, heal. When the dex was last written stays
  beside its button.
- **The law's page, one table** (`resources/ui/candidate.html`, `operations/start_costs.py`, `gsd-start-costs-3`): a
  row a size; the whole seed's time, growth, memory, growth, seeds, progress and push; then a cell a start with its
  chain's time a seed, the memory a seed of it alone would hold, and the seeds asked of it alone as bars, with "+3" to
  queue three more of that start at that size (offered to one size past the deepest whole size, a size it has not read
  there included, and not where it does not fit the push's room); the trend its last row. Under it the time over N and
  the memory over N, side by side, a whole seed and every start, the sizes priced dashed, the push's room on the
  memory. "The rest of the machine" and the load reading are gone. A seed run more than once counts once with its
  seconds summed (the page had said 9 seeds of 6), a time under ten seconds is said to a tenth (it had said 0 s), and a
  chain with no time recorded says so.
- **The dex's readings among the chains** (`candidate.html`, `tcDexLines`, `dexFold`): the dex tab is gone. The
  readings this folder did not run are dotted lines with hollow marks among the chains over N, where its own are
  solid; each says its source and seeds and "not verified here"; their tables fold under the plots. `?tab=dex` opens
  the chains with the fold open. A law never run here keeps the dex's own view.
- **The plan to 1090** (`docs/agent/PLAN_1081.md`), proposed: one direction, ten rows, eight decisions with advice.

## What it does not do, and why

- It does not say which law raised: see above. The test reproduces the state that raises.
- It does not undo a let-go: a law ended as failed stays so until the operator pushes it. Ending is what lets the
  list move; a law left to fail at its head would hold the mode with nothing to run, as on the 15th.
- The healing and low-N counts in the plan have no reader in the tree: they were read in the session from the dex's
  central section and the bundle's tables. Their readers are the plan's rows 1084 and 1085. No figure was drawn.
- `tests/unit/test_the_dashboard_measures_itself.py` failed once, in the full lane on the untouched 1080 tree (the
  record's file held a row that was not the api's); alone it passes three times of three. Not mended: 1087's row.
- `early_gate.py` was read without `--leave-out`: dex 192 was not in hand. Its G1 to G4 are on all 397 laws.

## Started once in the sandbox

- The short size: on 1080 `test_a_size_whose_six_are_all_taken...` raises `KeyError: 'kept'` at
  `push_ladder.py:524`; on 1081 the size is filled with three seeds it had not run and the next step buys nothing.
- The dex write on 1,500 synthetic runs with a 59 kB measurement each, 12,000 chain rows: 3.69 s whole; the next
  write 0.21 s to open what was kept and 0.16 s for its rows, the rows the same.
- The law's page in a browser (Playwright, 1,720 and 1,500 px wide): no page error, the table 1,413 px with no side
  scroll, six tabs, 25 dotted lines on the fixture's law, the fold holding its 9 rows.

## Outputs of a law

None move: no engine, probe or estimator source changed. What the push buys changes: a short size is owed seeds it
has not run. The dex's content is unchanged by the kept file (the rows compared equal).

## The tests

- `tests/integration/test_a_size_short_of_the_design_s_six_is_filled_and_a_failing_push_holds_no_other_law_postgres.py`
  (new): the size filled with new seeds; nothing owed where the six are taken; a failing lead named, the law beside it
  stepped, the lead let go after three tries, the focus's step passing.
- `tests/integration/test_a_central_law_s_reading_keeps_its_slot_against_the_mode_postgres.py` (new).
- `tests/unit/test_a_dex_write_keeps_what_it_read_for_the_next_write.py` and
  `tests/integration/test_a_dex_write_keeps_each_run_s_evidence_for_the_next_write_postgres.py` (new).
- `tests/unit/test_each_start_s_time_is_read_one_seed_a_size_and_projected_from_its_trend_over_n.py` (renamed from
  the load's): contract 3, one seed a size, untimed chains.
- `tests/ui/candidate_smoke.js`, `tests/ui/door_check.js`, `tests/ui/live_law_check.js`, `tests/ui/dashboard_smoke.js`
  and the strip's two unit tests: the one table, a start's cell, the charts, the dotted lines and the fold, six steps.
- The 34 test files that name the push's ladder or the step's parts: 159 passed before the release's own lane.

## What the operator does

Apply 1081 to 193's folder with a restart. The step passes at its next try: the lead ends at its ceiling, the push
list and the central laws' owed readings take the fleet. The first dex write after it takes as long as before, the
ones after it less (`took.kept` in the manifest). Then the plan's eight decisions (`docs/agent/PLAN_1081.md`), first
whether 193 runs its push list and heal step out and closes at 1083.

## Verification

5519 passed, 41 skipped in 2050.72s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.92s (0:03:03)
