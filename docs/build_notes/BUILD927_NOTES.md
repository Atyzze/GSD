# Build 927: what stopped study 183, mended, and study 184

**Type: a mending build and a study's design**, on the operator's words of 2026-12-02 05:08 and 05:10, with study
183's bundle of 04:05Z and its dex of 03:08Z. Made on 926. No frozen source is touched and no reading, class, score
or gate of any law moves. Study 183 runs on 916 and is not touched. **It changes how the focus's step and the push
run on a host** ("What moves").

## What stopped study 183

Both faults are reproduced from the bundle, on 916's code and on the tree before this build.

1. **The zoning at 24 of 28: one line, reached once the last zone had ended.** The step that moves the zone search
   failed on every pass from 00:02:12Z: the two stamps every finished step writes stop there while the push's own
   tick went on. Replayed with the bundle's chains: the step reads the last of zone 25's four edges and ends the zone
   as mapped (its central law is in campaign 5 as S183-C5-G382 and ran to 16,384 by 00:15: that insert commits on
   its own, the step never saved). No zone being left, the focus went back to the method from before zones, the best
   free scoring law. The only free law was S176-C15-G7, which holds the Ollivier curvature this study's design
   leaves out; the engine had stopped it as `invalid_spec`, with no size. `focus.verdict` then wrote "stopped at N"
   with `int(None)`. So zone 25 was never recorded, the zoning never said done, the two-hour give-up (inside the
   failing step) could not fire, the blind draw's 591 runs waited behind a zone that "had work", and 12 of 16
   workers stood idle for four hours. The bundle showed none of it: it copies the saved state and the failure was
   kept in a flag beside it. And by `zoning.reading` that law, "not read", would have held "done" back for ever.
2. **S183-Z8-G0: claimed by one rule, stopped by another.** The claim lets a law pushed beside the first run to the
   plan's `push_side_to` (65,536). The stop a running seed checks every two seconds still said "below 16,384". At
   16,384 a seed was claimed, told to stop while it rebuilt its saved state, left with nothing new and was claimed
   again at once: 12,194 core-seconds interrupted and nothing finished at 16,384 since 02:55Z. Every law pushed
   beside the first met it: the push spent 33.0 of its 70.7 core-hours in interrupted attempts.
3. **By its criterion 183 fails, 4 of 8 holding** (`tools/study_183_reading.py`): P1 138 of 138 laws read at
   16,384, P3 8% of starts change their word, P4 60 of 97 edges hold at 16,384, P8 six lucky hits hold; P5 fails
   (not done at 14.3 h, the stall), P7 fails (23 central laws, 23 classes), P2 fails on a number the folder wrote
   as 0 (28 zones is inside 12 to 35; the count at 4,096 alone was never taken), P6 not yet. The fleet computed
   200.1 core-hours in 15.3 hours on 16 workers: the 45 it did not are twelve workers for the stall's four hours.

## What changed

* **The line**: a law stopped with no size reads "stopped: invalid_spec" (`focus.stopped_words`).
* **A law this folder cannot run** is found by the engine's own check on the dex campaign's whitelist
  (`dex_check.cannot_run`), is never a zone's centre or the focus's next law, and is placed by the zoning as
  "cannot run here": it no longer holds "done" back.
* **The end of the zoning is a state.** With a dex read in, the focus takes zones only: when none is left and none
  stands aside it takes nothing (`dex_check.zones_only`; a plan's `after_zones: "score"` asks for the old way).
* **A part of the step that fails stops nothing else** (`operations/step_parts.py`): each search aside, the search
  in focus, the choice of the next law and its start are tried apart, put back as they were if they fail, and
  noted with the error and the last line of this tree it went through. A zone that ends is saved before the next
  is chosen. A search failing for `wait_hours` is given up as unconfirmed; a zone or law that cannot be started in
  three tries is passed over, each with its reason.
* **A failure is seen**: an error alert on Home above every other, the Top page's line, and the bundle
  (`failing`, `failed_before`, `parts_failing`, `parts_failed` in `focus.json`).
* **One rule for a pushed law** (`modes.pushed_may_run`), used by the claim and by the stop; a seed that gave its
  slot to the mode rests 60 s before it is claimed again.
* The alarm "853 laws await a decision" is not raised for a campaign no engine decides; the Dex page counts a zone
  passed over as dealt with ("25 of 25, 3 passed over").

## What moves

* A step that used to fail as a whole now passes with one part noted: `focus.step` raises only for what is outside
  the guarded parts (its body is `operations/focus_step.py`). The test of a failing step breaks `set_aside` where
  it broke `advance`; three tests that pin a list (the designs, the bundle's focus, 183 the last study) name 184.
* After its last zone a study with a dex read in starts no ring of neighbours. Studies 176 and 177, with no dex,
  are as they were.
* A pushed law beside the first runs to `push_side_to` without being stopped; a run stopped for the mode waits 60 s.
* Moved pins: `tests/fixtures/committed_readings.json` (study 184's design and criterion added).

## Study 184

`study_184_design.json`: 183's design on four new seeds, the dex 183 wrote read in at its start. That dex, written
by 916, records no reading of its laws' starts, so every law is run again and checked chain by chain: the same laws
on the same seeds, so a chain that differs is a fault of a build between 916 and 927. Its criterion
(`study_184_criterion.json`, P1 to P9, read by `tools/study_184_reading.py` from a bundle alone) was written,
tested and run on 183's bundle first, where P5 and P8 fail as they should: no law denied; the second size read; 24
to 40 zones; half the edges held; the zoning done within 14 hours; no step or part of it failing; the fleet
computing 85% of its workers' time; 5% or less of its core-hours interrupted; the blind draw, the scouts and two
laws side by side after the zones.

## What it does not do

* **183's dex is not read in "as recorded"**, as the first report of this session said it would be: a dex
  written by 916 holds no readings to carry. The dex 184 writes will.
* **No worker is given to the blind draw while a zone search has work.** The same report said idle workers would
  take small blind runs; the bundle shows the fleet fully busy until the stall, so the order of work is left.
* No tool reads a stall from a bundle by itself; 184's reader says whether a step failed and where.
* The zone searched on new seeds, the push's remainder, the zoning as a benchmark: after 184.

## For the operator

On 916 nothing unsticks 183's zoning; taking S183-Z8-G0 off the push list, or first, frees its three workers.
Study 184 starts on 927 in a folder of its own, 183's last dex in its import folder. The first bundle to send is
the one after the Dex page says the zoning is done.

## Acceptance, line by line

| what | where it is held |
|---|---|
| 183's failing line raises nothing; what a folder cannot run; a part put back and noted | `tests/unit/test_a_law_this_folder_cannot_run_and_a_part_of_the_step_that_fails.py` |
| study 184's own design zoned to "done" with a curvature law in its dex, nothing started after, the push beside the blind draw; with the three mends taken out the same test stops at `operations/focus.py, verdict`, the host's error | `tests/integration/test_study_184_zones_to_its_end_and_takes_nothing_after_its_last_zone_postgres.py` |
| a zone that ends is saved though the next choice fails, and says where; a search failing on every step given up after its wait | `tests/integration/test_the_zoning_ends_as_a_state_and_a_failing_part_stops_nothing_else_postgres.py` |
| the claim and the stop agree at every size, on the worker's own code | `tests/unit/test_a_law_pushed_beside_the_first_is_claimed_and_stopped_by_one_rule.py` |
| study 184's design, criterion and reader agree; the reader on made-up bundles | `tests/unit/test_study_184_is_the_zoning_run_to_its_end_on_the_mended_loop.py` |
| the alert and the Dex page's count | `tests/ui/dashboard_smoke.js` |
| the full lane green | the Verification below |

## Verification

4510 passed, 41 skipped in 1324.38s (3 lanes at once)
