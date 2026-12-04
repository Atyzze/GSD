# Build 950: the study's state as rows

**Type: the data layer, on the operator's word** of 2026-12-03 18:30 (every recommendation of
`docs/agent/OVERHAUL.md`). One schema change (the overhaul's second and last); no frozen source, no engine, probe,
score or decision rule moves (`tools/science_freeze.py`, 0 drifted past 948's anchor).

## What changed

- **The flag keeps the fleet's steering; the study's readings and records are rows** (`docs/ARCHITECTURE.md`,
  "The study's state as rows"). The focus state stays one dict in code, so every page, bundle and dex reads what it
  read; on a database each key of `focus.ROWS` (22 keys: the readings `dex_groups`, `dex_check`, `regions`, `zones`,
  `register`, `names`, `universality`, `scouts`, and the records of what was done) is a row of the new table
  `study_state`, and the flag `study_focus` keeps the rest with the keys held in rows named. On 185's state the flag
  would be 86,739 bytes where it was 1,611,547 (the acceptance asked at most 100 KB on a mini-study); the rows hold
  1,524,799, the largest `done` (412,066).
- **A save writes only what changed**, in one transaction under one advisory lock (`repo.save_study_state`): the rows
  whose sha256 moved, the rows of keys the state dropped (no other row), then the flag. Two saves at once end as the
  last one whole, as one flag did. A load reads the flag and the rows in one statement; a flag naming a row the
  database does not hold raises, never reads as empty. A repo with no rows keeps the whole state in the flag.
- **Views over the rows**: `zones` and `zone_edges` (the zones the study searched, an edge a row), and `classes`,
  `law_class` and `outcomes` from the class reader's block of the newest dex the folder wrote (`dex.write_folder`
  keeps it as the row `classes`); `operations/rows.py` reads them.
- **The schema** (`resources/schema/schema.sql`, its hash in `tests/contract/test_boundaries.py`): a database from
  before 950 is refused by the ledger, the intended cost; 186 starts in a new folder.

## What 950 leaves, and why

- **"Batches" in every page and file** moves to 951, the build that rewrites the pages: said in 950 it would be a
  second pass over the same pages, and a page half in batches and half in campaigns reads worse than either.
- **The seed looked up by its identity before it is queued** is not made. A seed's execution key folds in the
  digest of the engine's sources (`services/worker/child.py`), so it is one identity within a build and another
  across builds, where 944's comparison of job specs (`operations/kept_runs.py`) reads the same chains as the same on
  any build; replacing it before 186 would change which seeds a push counts in no way the proof run can show. The
  `seeds` view reads a seed by its key; 953 decides whether the comparison retires.

## Tests

`tests/unit/test_the_study_s_readings_leave_the_flag_for_rows.py` (a repo without rows keeps the whole state; the
readings are rows written when they change; a key dropped leaves its row and no other; missing rows are said; the
steering stays in the flag); `tests/integration/test_the_study_s_state_is_rows_beside_its_steering_postgres.py` (the
state whole through PostgreSQL, a row rewritten only when it changes, the zones and edges as rows, two saves at once
ending as the last one whole, the class block as classes, law_class and outcomes); and the dex grouping study test
now holds its flag under 100 KB with its readings in rows.

## For the operator

- A folder on 950 needs a new database (the ledger refuses an older one): start 186 in a new folder, as planned.
- `tests/fixtures/committed_readings.json` does not move.

## Verification

4636 passed, 41 skipped in 1808.53s (3 lanes at once)
