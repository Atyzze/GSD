# Build 939: a seed evolving then probing, and the pages saying what they count

**Type: a page build, the operator's points of 2026-12-02 18:55 to 19:04 on study 185's pages, made while 938's
gate ran.** Made on 938. Nothing a study runs by itself changes; what moves is what the pages show and an action on
the law page, three more seeds of a size on a press.

## What was asked, and what was made

* **A seed's bar evolving, then probing, with its time and an end.** The push table called a seed whole once its
  chains ended, while its probes still read it, and the plots gain a size only when they have: N=65,536 of a pushed law
  read *whole* on the table and was missing from its plots. Each simulation's probe is now read beside it
  (`push.run_rows`, `analysis_queue`): a seed is *evolving* (an orange bar filling against the size's time a seed),
  then *to probe* (dashed green) and *probing* (the same bar, empty again, filling green against a probe's time at the
  size: the law's own, else every law's, else priced from the sizes below, `push.probe_prices`), then *whole and read*
  (yellow). Each bar says on hover its time evolved and probed, what is left of each and when it is read; each size
  says how many are in each state, what is left and about when the size is read, in local time.
* **"dex" and "verified up to"** on the Top page: the dex's largest size, the global record anyone can browse as soon
  as a dex is read in, and the largest size this folder ran itself; sorted by the first, then the second.
* **The Dex page's phases say what they are and what they count**: each phase a line of what it does under its name
  (`dex_groups.WHAT`), every count with its unit (laws, laws read at N=16,384, zones, central laws), the phase now
  said with its words at the top, and a zone searched named by its place in the order ("4th of 24 in the order").
  "387 of 387" was 266 laws classed at 4,096 and 121 read again at 16,384 added together: the class phase now counts
  its own work alone, the laws read again at 16,384, so its bar moves as they are read (938 already gave a phase not
  begun no share).
* **+3 seeds on every rung that has run** (`push.more_seeds`): three new seeds of the law at that size in the page's
  campaign, numbered after its last, so a plot gains seeds on a press. A size not yet run keeps its push button, which
  climbs every rung below first. Refused where a seed would not fit with both reserves kept. The seeds run when that
  campaign's kind of work runs (the zone search's, the blind ladder's or the push's); the answer says which.

**Not made here**: the bundle and dex sent with these points are read with 185's and 186's first bundles (940); a
progress reading of them goes with this build's delivery.

## What moves

* `candidate.html`, `map.js`, `system.css`; `/api/focus/law`'s `runs` (each seed's probe and what is left, each size's
  probe time and end); the Dex page's `timeline` (`unit`, `what`, the class phase's own count); `/api/focus` takes
  `do: more_seeds`.
* `push.RUN_STATES` gains `probing` and `to probe`. Nothing under `decisions/`, `scaleflow/`, `measurements/`,
  `engine/` or `engine_rs/` moved; no frozen source, no schema.
* `db/decision_store.py`: `enqueue_seeds` takes the seeds named (`named`) and who asked (`by`), so three more seeds go
  through the engine's one path of starting a law (`tests/contract/test_one_decision_mechanism.py`); every other
  caller is as before.
* `tools/outputs_of_a_law.py --against` the record the untouched 937 wrote (938 moved none of it): 0 outputs changed.

## Acceptance, line by line

| what | where it is held |
|---|---|
| a seed probing before whole, with what is left and an end | `tests/unit/test_the_push_table_prices_every_rung_from_64.py`; `tests/ui/candidate_smoke.js` |
| three more seeds after the last, refused where the size has not run | `tests/integration/test_the_first_zone_is_searched_by_stepping_and_halving_postgres.py` |
| the class phase counts its own work; every phase its unit and words | `tests/unit/test_the_check_s_time_left_is_priced_from_the_record_and_the_phases_share_one_timeline.py`; `tests/ui/dashboard_smoke.js` |
| "dex" and "verified up to" | `tests/ui/dashboard_smoke.js` |
| the full lane green | the Verification below |

## Verification

4564 passed, 41 skipped in 1409.45s (3 lanes at once)
