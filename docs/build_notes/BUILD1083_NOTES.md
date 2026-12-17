# Build 1083: 193 recorded, its blind draw counted

**Type: a reader, two committed readings and their test; nothing 193 runs or records changes** (`docs/agent/PLAN_1081.md`,
row 1083; the operator, 2026-12-15 13:41: "agree with all recommendations, start building all the way up to 1090").
Made on 1082.

## What changed

- **The blind draw's census as one table** (`research/blind_census.py`, `gsd-blind-census-1`; `tools/blind_census.py`):
  a study bundle's blind laws by regime, how far each was read, how many score and in which band, on which chain,
  and the dimension a twin reads where a twin scores. Read from the bundle's laws table and the blind campaigns its
  `study.json` names; nothing is run again.
- **193's census committed** (`study_193_blind_census.json`, from the bundle of 2026-12-15 09:26Z): 10,000 blind
  laws, 5,095 at zero temperature; 85 score, 82 of them at zero temperature; 17 score on a twin, every one a line,
  d 1.00 to 1.21; the other 68 score on a lattice they were given. Read to 65,536 or past: 169.
- **193's record pinned** (`study_193_record.json`, by `tools/study_record.py --write` on
  `dex_193_2026-12-15T09-20-58Z`, sha256 `55f290a15ddc0b14...`): 485 zones, 710 laws, 351 read at the size the
  record reads, 282 at two sizes, 16 classes by scheme 916; read with the estimator 187's record was
  (`e639334808716378`), so the two compare. It is the base 194 is read against.

## What it does not do, and why

- **193 is not stopped**: the operator's word was to let it run its push list and heal step out (decision 1 of the
  plan). The blind draw is complete in the bundle of the 15th, so its census and the dex's laws are what 194 is read
  against; the push list adds depth to laws already in the record, and the heal step adds the central section, read
  by 1085's reader whenever a newer dex comes.
- No bar is judged: R1 to R7 were read at 1081 on the same bundle (`docs/agent/PLAN_1081.md`).

## Outputs of a law

None move.

## The tests

- `tests/unit/test_193_is_recorded_and_its_blind_draw_counted_as_the_base_194_is_read_against.py` (new): the census
  on rows made for it; 193's census and record as committed; the reader on a bundle folder.
- `tests/fixtures/committed_readings.json`: the two new readings pinned by their sha256.

## What the operator does

Nothing: no restart is needed for 1083 (1081 and 1082 still wait for theirs).

## Verification

310 passed in 152.04s (fast lane, 55 test files); the capacity lane, alone after it: 6 passed in 183.87s (0:03:03)
