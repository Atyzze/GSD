# Build 955: 186 read so far, and a read-in that runs the record's longer chains

**Type: the reading of study 186's bundle and dex** (sent 2026-12-04 11:41: the bundle of 10:35Z, the dex of
10:00Z, 186 zoning on 953) **and what it calls for**. Made on 954. No frozen source is touched, no decision rule
moves, the schema is the same, and no output of a law moves (`tools/outputs_of_a_law.py --against` 954's record:
0 changed).

## 186 so far

A progress reading: the zoning had begun and no zone was mapped, so the predictions are reported, not judged
(`python3 tools/study_compare.py <bundle> --dex <dex>`).

- **P1 holds**: every chain 186 ran again is the record's to the bit, 27,148 under the same execution and 11,192
  under an execution recorded otherwise; none apart.
- **P2 holds where read**: 1,366 of 1,366 rung readings taken from the very same chains are the same to 12 digits.
  Each start's numbers against dex 185's need dex 185.
- **P3 fails on 8 of the record's 315 laws**: their words at 4,096 differ (307 the same); at 16,384, 82 of 82 read
  on both are the same; the class, 87 of 93 read at the same sizes (the 6 among the 8). **The cause is the chains
  read, not the science.** Each of the 8 was read in the record on chains its campaign had run again longer (64 or
  128 sweeps against 16). 186's read-in ends at 4,096, where the engine closes a
  law ("ladder complete") before it asks for a longer chain: it read every law on its first chain (334 of 334). Of
  the record's laws, 107 were read on longer chains and 208 on first chains alone; all 8 are among the 107, and the
  208 all read the same. Run again here on 954, S183-C5-G61's nine recorded chains at 1,024 and 4,096, its longer ones
  too, come out to the bit; read on its first chains its word at 4,096 is 186's (DDDDAKDD), on its longer ones the
  record's (DDDDDKDD).
- **P4 and P5 are not read**: P4 needs 185's bundle, and 186 had mapped no zone.
- 20 laws' prints differ from the dex's: 12 were read in the record on longer chains; 8 on the same chains, their
  prints taken outside 185's read-in by earlier studies and carried since (7 within tolerance, their words the
  same). The 70 laws 185's read-in ran on first chains print the same.

## What changed

1. **A read-in runs the longer chain its record ran** (`operations/dex_check.longer_owed`, `buy_longer`). Before a
   law read to its level is judged, each size where the record holds its chains at a longer length than here is run
   once more at that length on the record's seeds; the law is taken up again and judged once they have run, and its
   reading takes the longest run of each seed, as the record's campaign did. The store's longer chain takes the length
   it is given, on named seeds (`DecisionStore.enqueue_seeds(longer_to=)`). 186's read-in is done and is not touched;
   a study reading dex 186 in on 955 runs 2,760 longer chains of 115 laws at 4,096 on seeds 0 to 2 first (8.6
   chain-hours as recorded, against 6.1 for all the dex's first chains at that size).
2. **`tools/study_compare.py` reads the dex a study writes** (contract `gsd-study-compare-3`). A run the dex folded
   into an earlier row as the same is the study's own (P1); a rung is compared only with one read from the very same
   chains (law, N, seed, start, length and digest), the folder it was read in not a reading (P2); the words at 16,384
   and the class only where both read those sizes, each law apart with the lengths read here and in the record (P3).
   Without `--was-dex` the new dex's other runs are the record, and what needs 185's files is said not read.

## Tests

`tests/unit/test_the_read_in_runs_the_longer_chain_its_record_ran.py`,
`tests/integration/test_the_read_in_runs_the_longer_chain_its_record_ran_postgres.py` (a law decided at its level,
the record's longer chain bought once on its seeds, the law waiting on it, then judged on both lengths),
`tests/unit/test_study_compare_reads_a_dex_that_folds_the_study_s_runs.py`.

## For the operator

- **Let 186 run to its end on 953**, then send its bundle and dex with **185's bundle** (study_185_2026-12-03T14-43-59Z)
  and **dex 185** (dex_185_2026-12-03T14-46-25Z): P4, P5 and P2's numbers need them. 955 changes nothing 186 runs.
- **955 goes into the next folder.** A dex read in there runs the record's longer chains before its laws are judged,
  and the focus line says how many laws wait on one.

## Verification

GATE_RESULT
