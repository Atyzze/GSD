# Build 965: the per-seed view reads the chain from empty; the rung view's missing rows explained

**Type: a schema change of one view; it starts only in a new folder** (the ledger refuses a database made on another
`schema.sql`: `db/repo.init_db`). Made on 964. No frozen source is touched (78 frozen, 0 drifted), no output of a law
moves (`tools/outputs_of_a_law.py --against` 960's record: 0 changed), and nothing a study runs or decides reads the
view: it feeds the bundle's per-seed table (`tables/readings.ndjson.gz`) and the comparison's account of a
difference (`study_compare.tables_of`).

## The view `readings`: the chain from empty carries its dimensions

A measurement keeps the chain from empty's probes under each probe's own key, as the estimators write them (`d_s`
under `d_s.d_s`, `d_V` under `d_V.d_V_window`, `d_B` under `d_B.d_B`, `d_w` under `d_w.d_w`), and every other start's
under `value` (`chain_probes`). The view read `value` for all, so no row of the empty start carried a dimension: in
186's last bundle, 0 of its 52,224 rows of the empty start (19,993 carry a half-volume radius), beside 38,210 of the
other starts' 306,415 with a `d_s` (959 found it). The view now reads `value`, and where there is none the probe's
own key (`schema.sql`, four `COALESCE`). The errors were read already (`se` is the key on both sides). The test
(`tests/integration/test_the_primitives_read_as_rows_postgres.py`) now writes the empty chain as the estimators do;
it had written it as the view expected, which is how the fault passed. The schema's pinned checksum
(`tests/contract/test_boundaries.py`, `SHIPPED_SCHEMA_SHA256`) moves from b4d820831b0f to 37fb7f5fe56e: a database
made on 964 or before is refused by 965 with its reason and the way out (archive what is needed, a fresh folder).

## The view `rung_readings`: no fault in today's code

959 found no row for 2,072 of 186's 4,393 rungs of campaign 11. Read on 186's last bundle: they are every rung of 476
of its 958 laws, all run on three seeds; the 302 laws run on one seed and 180 run on three have their rows. By the
order the laws were made (their graph numbers): the one-seed laws are the earliest (1 to 3,491; the dex's own laws,
whose rows the dex fills when it reads them, `dex_claims.filled_starts`), the laws without rows the middle (939 to
8,233), the three-seed laws with rows the latest (median 8,952). 186 was started on 953 and brought to 956 and 957 in
its folder: a summary written before 956 carries no per-start block unless the dex read its law, and since 956 the
analyzer writes the block with every summary (`services/analyzer/main.py`, `rung_starts.of_measurements`). So a
folder started on today's code, as 187 will be, has a row for every rung and start; nothing to change.

## What is left before 187, and what is not

Nothing a study runs, decides or records waits on another cleaning build now: 961 (one reading), 963 (one price) and
this view are the changes 187 will run on. **966** is housekeeping that changes none of that (the old tables beside
947's rows, the depth worker's state, the tools archived, the docs, the gate's time); asked which first, the operator
chose it before 187 (2026-12-05 17:32). **967** writes 187's third criterion and starts it
(`docs/agent/NEXT_BUILD.md`).

## Verification

4719 passed, 41 skipped in 1641.52s (3 lanes at once)
