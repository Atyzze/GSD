# Build 1031: 191 closed, every dex in contract 4, the heal said whole

**Type: the dex, at the plan of 2026-12-09 21:16** (`docs/agent/PLAN_1031.md`, its first row; the operator at 20:03:
"verifying all the data is healed/properly-recorded, export it as the new proper dex export format, v4"). Made on
1030. No engine, no schema, no frozen source, no decision changes; no output of a law moves. What a folder writes
changes (each start's table beside its rows), not what it runs, so no start in the sandbox: the PostgreSQL tests that
write and read a folder's dex (20 files, 55 tests) run it.

## 191, read at 1030's session

191's bundle of 18:56:03Z and its folder's dex of 18:49:34Z (`tools/study_191_reading.py`, `tools/dex.py heal`):
dex 187 is healed as far as 191's design reaches. All 376 of its laws have a verdict; no seed reads otherwise than its
record where both certified (M3 holds, H1). Of 7,495 recorded seeds: 1,113 verified, 1,496 healed, 620 refused, none
differ, 4,266 unread: about 2,370 above the size their law was refused at here (224 of the 376 laws stopped), 931
above N=16,384, 929 the record's seeds beyond the three a read-in takes, 24 queued, 15 of one law that never ran
here. M5 and M6 hold; M2 fails on its words (since 1026); **M4 fails**: 30 zero-temperature seeds certified here at
their first length ran longer than the record ran them (today's run length, 991; the criterion's "what follows":
named with the runs, `heal.json`'s H2). M1 read "not yet": the upload events had left the focus's last 200 (mended
here). The folder's dex: 488 laws, 265 in 50 classes (26 of one law, the largest six holding 60%), 223 not classed,
dex 190's 19 numbers kept. By the operator's decisions of 21:16, 191 stops and 187's unread seeds stay unverified
prior. The dex converted to contract 4 (`dex_191v4_2026-12-09T18-49-34Z.tar.zst`, sent at 20:32) reads back the same:
488 laws, 52,911 chains, 2,990 readings, the same class numbers.

## What changed

- **Every dex is written in contract 4**, the dex of each start (`dex.WRITTEN_AS`, `gsd-dex-4`, 1021): a folder's
  dex at each write and every press; a contract is named only to write another. Every reader took contract 4 since
  1021 (`read_part`, `dex_check.recorded`, `study_seed.read`, the import listing), checked here on 191's dex.
- **The heal said whole** (`heal.unread_why`, `dex.read_in_bounds`, `dex.heal_said`): at each write, each record
  read in as unverified prior says, beside its seeds' verdicts by size, why each unread seed is unread: above the size
  its law stopped at here, above the size the read-in reads to, beyond the seeds a read-in takes, its law not run here,
  or to come. The Dex page's register draws it, size by size (`healBlock`).
- **An upload is kept** in the focus's `uploads` beside its events, which keep their last 200 (`focus_route.UPLOADS`);
  191's reader reads both (`uploads_of`).

## The tests

- `tests/unit/test_a_healed_record_is_merged_with_another_dex.py`: each unread seed says why.
- `tests/unit/test_study_191_draws_blind_and_reads_two_dexes_in_as_they_arrive.py`: an upload read past 200 events.
- `tests/integration/test_a_dex_without_verdicts_is_read_in_as_unverified_prior_postgres.py`: the reasons at a real
  write, against the read-in's own size and seeds; `test_study_191_starts_blind_..._postgres.py`: the upload kept.
- `tests/ui/dashboard_smoke.js`: the heal drawn whole. Two tests that listed a written dex's files list the starts'.

## Verification

5180 passed, 41 skipped in 1649.52s (3 lanes at once)
