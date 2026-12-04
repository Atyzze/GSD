# Build 947: schema 3, the primitives as rows

**Type: the data layer, on the operator's word** of 2026-12-03 18:30 (every recommendation of
`docs/agent/OVERHAUL.md`). **The schema changes**: a folder made before 947 is refused by the ledger and a study
starts in a new folder on 947 or later, as the plan says; no frozen source and no engine changes
(`tools/science_freeze.py`: 78 sources, 0 drifted), no reading moves.

## What changed

- **Schema 3** (`resources/schema/schema.sql`, its hash in `tests/contract/test_boundaries.py`): the table
  `seed_chains`, every finished seed's chains as rows, written with the job's result in one transaction; and the
  views `laws`, `batches`, `batch_laws`, `seeds`, `chain_runs`, `readings` and `rung_readings` over what the fleet
  already writes (`docs/ARCHITECTURE.md`, "The primitives as rows"). A view reads its table, so a reading row is the
  measurement's number and a rung reading the rung summary's, to the last digit, by construction.
- The worker's child keeps each chain's summary from the compact evidence it already writes
  (`artifact_store/retention.chain_summaries`) and hands it to the commit with the execution's key.
- `operations/rows.py` reads the rows: chain runs, seeds, readings and rung readings, by law, batch and N.
- What the plan had beside this and is left to the build that needs it: the seed looked up by its identity before
  it is queued, so 944's comparison of job specs (`operations/kept_runs.py`) still decides what a push counts; the
  `seeds` view is what will replace it (950, with batches).

## Tests

`tests/integration/test_the_primitives_read_as_rows_postgres.py` (a seed's chains as rows, a seed run twice one
seed with two runs, laws, batches and their laws; each start's probes a reading, each start over its seeds a rung
reading, the numbers beside them left out); `tests/integration/slice_driver.py` checks the rows of the real
vertical slice against the bundle's chain table, the measurements and the rung summaries (`check_the_rows`);
`tests/unit/test_a_seed_s_chains_are_kept_as_the_bundle_reads_them.py`.

## For the operator

- 947 starts in a new folder only: the ledger refuses a database made before it. 185's folder stays on 946 or
  earlier; 186 starts on 952.

## Verification

4618 passed, 41 skipped in 1375.43s (3 lanes at once)
