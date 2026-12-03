# Build 938: the pages of a running study made whole

**Type: a page build, the operator's points of 2026-12-02 18:12 on study 185's pages (seven screenshots, on 937).**
Made on 937. Nothing a study runs by itself changes; what moves is what the pages show, a push to 16,384 offered on
a press, and where a failing part of the step says it failed.

## What was asked, and what was made

* **The header clock flickered to "0.0s"** on every page but the law page. Cause: the clock carried the class
  `live-clock` for its looks, and `app.js`, which the law page does not load, rewrites every `.live-clock` four times
  a second as an elapsed time; with no start of its own it read 0. The clock drops the class, and the ticker takes
  only a clock that carries its own start (`updateLiveClocks`).
* **The push table every rung, from 64** (`push.cost` over `push.RUNGS`): the base block 64 to 4,096 marked
  *automatic* (every law runs it unless a gate stops it; no button), then 16,384 to 4,194,304 each with a push button
  (16,384 is a push target since this build). Each row: the time a seed (as run, or priced), core-hours (spent, or
  the size alone and what a push to it spends in all), memory a seed, each with how it grew from the size below
  (N^x), a bar a seed, and which reserves it keeps. A push never skips a rung: it runs the law's ladder again from 64
  in its own campaign, each rung whole before the next (`push_ladder`, unchanged); a button says which unrun rungs it
  climbs first, and while the law climbs, its rows show the push campaign's own seeds (`push.runs(prefer=)`).
* **"class already at 50%?"** The phase averaged its two sizes, the first classed in full from the readings in,
  before the phase began. A phase not begun now has no share (`dex_groups._timed`); its note says what is already
  classed and that the second size's laws are chosen once the verify ends.
* **Laws shown as a hex string, and a hex page.** A zone's central law from a search in another study kept a code
  of the form `S178-C11-5e555264`. A law is now shown by a whole code where it has one, else by the name this folder
  gave it in its zone, else by any whole code among its codes in the dex (`register.shown_name`; applied to the
  register as it is read, `named_now`). A law never run here opens on a page of its own: its name, zone, role and
  class, its terms and dynamics from the dex, its class, zone and push box, and the dex's readings drawn over N, a
  line a source, this folder's own seeds beside them in green to the size it ran them (also the *in the dex* tab of
  every law page).
* **The Top page register one table**, a leaderboard: a row a zone, its class's code and words in a column of their
  own, sorted by the largest size in the dex, then here; every heading sorts on a press (again for the other way),
  and a field under each keeps the rows whose column holds what is typed, all fields together.
* **The law page grouped by what it shows**, seven tabs with a line under the bar saying what each holds: *the chains
  over N* (the sixteen plots and their table, the starts read against each other); *trends, flow and score*; *the
  probes' curves* (the largest size first, any size on a press, or every size stacked; only the sizes shown are
  asked for); *over the run* (one size: sixteen plots in four rows, the course of each chain, each chain's own count
  at every check, the chains against each other, rest and pace; then each seed's end and every check); *sizes and
  graphs*; *the run's record*; *in the dex*. The probes read only a chain's final graph, so the run's sixteen are
  what the run records; a plot with nothing recorded says why.
* **Found on the way**: `step_parts.place_of` took any path holding `graph_scale_dynamics` for the package's, so in a
  tree unpacked as `graph_scale_dynamics_build_<N>` a test's own frame was named as the tree's line, and the full
  lane failed on the untouched 937. It tests the path by its segment now.

**Not made here**: the sizes and the record as plots with their table (`docs/ROADMAP.md`, "Seeing the zones"); the
run's plots of a chain's degrees and moves, which the run records but the analysis does not keep (adding them moves
the analysis's output, a build of its own).

## What moves

* The pages: `system.js`, `app.js`, `map.js`, `system.css`, `candidate.html`. `/api/focus/law`'s `cost` carries every
  rung, `runs` the push campaign's seeds while it climbs; `/api/focus/top` and `/api/focus/dex-law` carry names.
* `push.LADDER` gains 16,384 (a push target); `push.BASE` and `push.RUNGS` are new. Nothing under `decisions/`,
  `scaleflow/`, `measurements/`, `engine/` or `engine_rs/` moved; no frozen source, no schema.
* `tools/outputs_of_a_law.py --against` the record the untouched 937 wrote: 0 outputs changed (2 engines, 8 seeds).

## Acceptance, line by line

| what | where it is held |
|---|---|
| the header clock keeps the server time while the elapsed clocks tick | `tests/ui/dashboard_smoke.js`, "938: the header clock" |
| every rung from 64, automatic marked, growth, a push's whole climb | `tests/unit/test_the_push_table_prices_every_rung_from_64.py`; `tests/ui/candidate_smoke.js` |
| a phase not begun has no share | `tests/unit/test_the_check_s_time_left_is_priced_from_the_record_and_the_phases_share_one_timeline.py`; `dashboard_smoke.js` |
| a law named before hashed; a dex-held law drawn from the dex | `tests/unit/test_a_law_is_named_before_it_is_hashed.py`; `tests/ui/live_law_check.js` |
| the register one table, sorted and filtered | `tests/ui/dashboard_smoke.js`, "938: the Top page lists every zone in one table" |
| seven tabs; the curves one size; the run sixteen plots | `tests/ui/candidate_smoke.js` |
| a path is the package's by its segment | `tests/unit/test_a_law_this_folder_cannot_run_and_a_part_of_the_step_that_fails.py` |
| no page error, no table wider than its box, at 1,500 and 1,700 px | each tab and the Top page drawn in Chromium in the sandbox |
| the full lane green | the Verification below |

## Verification

4562 passed, 41 skipped in 1361.43s (3 lanes at once)
