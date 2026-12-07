# Build 986: starts by choice

**Type: a law's page and the press** (the operator, 2026-12-06 14:28: "checkboxes per start, to not only filter the
plots below but also to allow new seeds to be pushed that do NOT compute ALL starts"). Made on 985. No frozen source
is touched (78 frozen, 0 drifted), the schema is 966's, no output of a law moves (`tools/outputs_of_a_law.py
--against` 984's record: 0 changed) and `tests/fixtures/committed_readings.json` does not move.

## What it changes on a host

- **A box a start** on a law's page, under the controls. Unticked, a start leaves the plots and "each start over N";
  the page remembers it.
- **A press with a start unticked** (+3 seeds, or a push one size past the deepest the law ran whole) runs the
  chain from empty and the ticked starts alone, first in the queue, in a campaign of its own for that set of starts
  ("seeds of chosen starts"; part P, so the decision engine never acts on it). A push of chosen starts is not held
  back by a whole seed's price; the worker's own admission still prices each seed.
- **Partial, never whole.** Those seeds are shown in amber in the seeds column and as rows marked partial in "each
  start over N", with the largest component in a column of its own. No count, class, score, price, window or zone
  takes them in: the one reading takes another campaign's seed only from a campaign of the same starts, their chains
  are keyed apart, and the push's rows, sizes and probe prices leave their campaigns out.
- **What it saves**, measured here on the sparse anchor law, a seed of empty and random beside all eight, run and
  probes together: 9 s and 102 MiB against 40 s and 181 MiB at 4,096; 26 s and 214 MiB against 201 s and 477 MiB at
  16,384; 143 s and 594 MiB against 626 s and 1.41 GiB at 65,536. Time falls four to eight times; memory two to
  2.4 times, the gap growing with N.
- The blind draw and the push list are untouched; a press with every start ticked is a whole seed with the key it had.

## The operator's words of the day, in the pages

- **Two gates at once** (16:51): the rule and how, `docs/agent/NEXT_BUILD.md` step 6 and
  `docs/agent/ENVIRONMENT.md`, section 9.
- **The dex is the root, 186 left behind, a law's name** (17:10), **and the plan approved** (17:22, "what gets
  the most solid work done"): their words in `docs/HISTORY.md`; the plan in `docs/agent/NEXT_BUILD.md`: 987 the dex
  as the root, 988 the zone made solid, 989 the names `C1 a7fe~b23ac64b~d0fb` and the pages, 990 study 188 designed
  with the dex and blind side by side, 991 the handover. 187 is not judged against 186.

## What it does not do

- A push of chosen starts is three seeds at one size, not a ladder: a push never skips a rung, and the rungs below
  have run whole.
- The two-chains plots still draw the home campaign's whole seeds; a partial reading is read in the table.

## The tests

`tests/integration/test_seeds_of_chosen_starts_run_apart_postgres.py` (a press of chosen starts makes its campaign,
its jobs and their keys, the one reading and the push's rows keep it out, the page reads it as partial; a press of
every start keeps its key; the refusals; one such seed run here at 4,096, its census empty and random alone).
`tests/ui/door_check.js`, run by `tests/unit/test_the_door_in_a_browser.py`, now ticks and unticks a start in
Chromium: the lines and the table rows go, the choice is kept, the press names the ticked starts, a push names them.

## Verification

4923 passed, 41 skipped in 2718.45s (3 lanes at once)
