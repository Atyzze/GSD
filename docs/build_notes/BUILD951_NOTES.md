# Build 951: the pages and readers on the rows

**Type: the pages, on the operator's word** of 2026-12-03 18:30 (every recommendation of `docs/agent/OVERHAUL.md`).
No schema change, no frozen source; nothing a decision reads moves (`tools/science_freeze.py`, 0 drifted).

## What changed

- **A law's page says its class first** (`docs/ARCHITECTURE.md`, "The pages on the rows"): its eight settled words
  (`law_place.settled_of`, contract `gsd-law-place-2`), the unsettled starts named for a pointer resting on it, then
  the strip of the eight starts, then scheme 916's class as its projection, and each start's outcome beside (the
  lattice it reads like, d1 to d4, or none).
- **Each start over N beside its control**: the law's `rung_readings` rows, each probe with its standard error,
  beside its own lattice untouched at the nearest size of the table in force (`law_place.curves_of`; the page's
  `startCurves`, folded under the class).
- **The Top page reads the classes** the class reader wrote with the newest dex: each by its words, its laws and
  zones, the 916 classes it projects to, its outcomes (`focus_route.classes_of`; `map.js`, `topClasses`).
- **A study bundle carries the rows**: `readings`, `rung_readings`, `zones`, `zone_edges`, `classes`, `law_class`
  and `outcomes` as gzip NDJSON tables, each in `tables/README.json` (`study_tables.row_tables`); every file the
  bundle carried before is as it was, so every reader of `docs/agent/NEXT_BUILD.md` reads it as before.

## What 951 leaves, and why

- **"Batches" on every page and file is not made.** The word sits in about 220 places of the pages' text and 470 of
  the dashboard's smoke harness, threaded through the API's field names (`campaign_id`), the bundle's member names
  (`campaign_N_reports_...`) and the stored names a dex 185 reader still reads (`S185-C8-G...`). A rename of the
  words a person reads alone, with the smoke harness rewritten beside it, is its own build; done in a hurry it would
  leave pages half in one word and half in the other. It is the first item after 953 (`docs/agent/OVERHAUL.md`).

## Tests

`tests/unit/test_a_law_page_reads_its_class_first_and_each_start_beside_its_control.py` (the class by its settled
words with 916 as its projection and each start's anchor; each start over N beside its control at the nearest size,
none for a start without a lattice; the Top page's classes from the rows); `tests/ui/candidate_smoke.js` (the class
line says the settled class first, 916's after it, the unsettled start for a pointer, the outcomes, each start's
curves in the starts' order with their controls); `tests/ui/dashboard_smoke.js` (the Top page's classes, and a
folder with no dex saying they are to come); `tests/integration/test_the_study_s_state_is_rows_beside_its_steering_postgres.py`
(a bundle carries the rows as tables, as the views read them).

## For the operator

- Nothing to apply. A law's page shows its class by its words first; the Top page has a classes panel once the
  folder writes a dex.

## Verification

4640 passed, 41 skipped in 1800.52s (3 lanes at once)
