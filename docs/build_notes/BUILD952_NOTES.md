# Build 952: study 186 ready as the proof run

**Type: the proof run's design and its reader, on the operator's word** of 2026-12-03 18:30 (every recommendation
of `docs/agent/OVERHAUL.md`). No schema change, no frozen source (`tools/science_freeze.py`, 0 drifted).

## What changed

- **Study 186 is the overhaul's proof run** (`graph_scale_dynamics/resources/readings/study_186_design.json`): 185's
  design field for field, on 185's own search seeds, chain seeds and seed policy (tied), with one plan key more,
  `focus_plan.search.check: every law`, so the register runs every law of dex 185 again here (`register.mode_for`)
  to 4,096 on the record's seeds 0 to 2, then 16,384 on seed 0, then the zoning as 185's. Scheme 916 acts; the class
  reader of 949 is shown beside and acts on nothing. Its criterion (`study_186_criterion.json`, P1 to P5: chains to
  the bit, numbers to the digits, words and 916 classes, decisions, zones; what may differ named) was committed with
  the design before the comparison was written (commit "952: study 186's design and the criteria ...").
- **935's design for 186 is 187** (`study_187_design.json`, `study_187_criterion.json`, `tools/study_187_reading.py`,
  its tests), renumbered with no field moved but its name; `studies.json` lists 185, 186, 187.
- **`tools/study_compare.py`** (`research/study_compare.py`; `docs/ARCHITECTURE.md`, "Study 186 read against 185"):
  186's bundle and dex against 185's bundle, dex and record, P1 to P5. Read on 185 against itself, every study's runs:
  P1 30,266 of 30,266 chains, P2 2,520 of 2,520 starts' numbers at 4,096 and 1,190 of 1,190 rung readings, P3 315 of
  315 laws, P5 95 of 95 zones, each the same; on 185's own runs alone, P1 1,560 of 1,560, P2 1,016 of 1,016 and 58 of
  58, P3 127 of 127 (188 laws carried from older builds); P4 17,065 of 17,127 decision sequences, the other 62 given otherwise by 185's own
  facts on this build's rules. **Those 62 are not the overhaul's**: replayed on 944 itself (a clone at 945's base),
  185's decisions differ in exactly the same places: 61 sequences `run_next` as recorded and `stop` replayed, one
  with a decision of no inputs to replay, and 10,109 of 17,225 decisions in one recorded fact
  (`first_chunk.from_sizes`, empty when written, filled on replay): the price 185's first days ran under (942)
  against the one its replay reads (944). 186 is read against what 185's facts give now; they are named, not excused.
- **Rehearsal 1** (`tools/proof_rehearsal.py`, `research/proof_rehearsal.py`; criterion
  `proof_rehearsal_criterion_1.json`, committed before any seed was run again): 20 laws of dex 185, one of each of 20
  classes of scheme 916, their seeds 0 to 2 at 64, 256 and 1,024 and seed 0 at 4,096 run again from the dex alone in
  the Rust engine, each rung read by the analyser's own analysis and summary. As first judged
  (`proof_rehearsal_1_judged.json`): **R1 failed**, 195 of 200 runs their record to the bit and 5 at 4,096 not, their
  bcc and cubic chains 2 or 4 times shorter or longer; **R2 failed**, 52 of 60 rungs to the last digit and 8 apart by
  at most 1.8e-15. Build 944 itself, in the same sandbox, read all 13 exactly as 952 did
  (`proof_rehearsal_1_control_944.json`), so none is the overhaul's.
- **Rehearsal 2** (`proof_rehearsal_criterion_2.json`, committed before it ran): the 10 laws whose runs 185 made
  itself, R1 to the bit and R2 to 12 digits. As first judged (`proof_rehearsal_2_judged.json`): R2 held, 30 of 30
  rungs; R1 failed, 94 of 100 runs to the bit and 6 at 4,096 not, the same bcc and cubic pattern.
- **The cause was the rehearsal's, not the engine's.** Each of the 6, and the 5 of rehearsal 1, is a seed the study
  ran twice under two executions (the same law, size and seed in the same campaign, pushed again at a larger
  multiplier: x16 then x128, say); `operations/zone_bench.spec_of` (934) keyed a job by its seed alone, kept the first
  run's execution and the last run's chains, and so compared a run with the other run's record. Keyed by its execution
  too, a seed run twice is two runs, each against its own chains (952; a test holds it). Run again that way
  (`--again`), **rehearsal 2 holds whole** (`proof_rehearsal_2_again_judged.json`): 106 of 106 runs, 848 chains, to
  the bit, and 30 of 30 rungs to 12 digits, every run 185 made itself on 942 to 944 come again on 952. Rehearsal 1's
  seeds run twice, run again the same way (`proof_rehearsal_1_again_judged.json`): 201 of 209 runs (1,672 chains) to the bit; the 8 apart are each the second run of a seed run twice, escalated to x32 or x128 by a longer chain in a study before 185, whose execution the dex does not record: rebuilt from the study's design today (its cap x64, its budget 1.6e12 units) it runs otherwise (7) or is refused by its budget (1), so rehearsal 1 still fails as its criterion reads it, for the reach of a rebuilt execution and not for anything 952 runs. What stays of
  rehearsal 1 is the floor of floats: 8 rungs within 1.8e-15 of a record read on the operator's host.
- **186's criterion, three times, each before it starts** (the first two stay as committed): the first read every
  run to the last digit; the second, on rehearsal 1 and its control, read 185's own runs alone, for a reason the
  pairing then explained away; **the third** (`study_186_criterion_3.json`), which `tools/study_compare.py` reads by
  default, reads every run dex 185 holds under the same execution as 186's own, its floats to 12 significant digits.

## What 952 leaves, and why

- **The two settling seeds at 16,384 where a word changes** are not in 186's design: they would buy the second size
  on more than seed 0 in the run that must show nothing moved. 187's seeds 3 to 5 read every zone again on other seeds.

## Tests

`tests/unit/test_study_186_reads_185_again_as_the_proof_run.py` (186 is 185's design on 185's seeds, every law read
again, tied; its criterion with its design); `tests/unit/test_study_186_is_read_against_185_whole.py` (a chain or rung
compared only with the one run the same way, to the last digit; the words, the class and the numbers; each decision
against what 185's own facts give now; a zone by its centre and edges; the rehearsal's laws taken one class at a
time); 935's tests renumbered 187; 185's test lets 186 share its seeds.

## For the operator

- **Start 186** in a new folder on 952 with dex 185 in its `import/` (`docs/OPERATIONS.md`, "Starting study 186").
  When it is done, send its bundle and dex: `tools/study_compare.py` reads them against 185's.
- `tests/fixtures/committed_readings.json` moves: the pins of 186's design and three criteria, of 187's design and
  criterion as renumbered, of the studies index (`studies.json`) and of the rehearsals' criteria and readings.

## Verification

4650 passed, 41 skipped in 1755.51s (3 lanes at once)
