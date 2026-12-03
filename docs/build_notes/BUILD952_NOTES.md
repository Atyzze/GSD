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
  the Rust engine, each rung read by the analyser's own analysis and summary. **R1 fails**: 195 of 200 runs (1,600
  chains) are their record to the bit; 5 at 4,096 are not, their bcc and cubic chains run 2 or 4 times shorter or
  longer than recorded, each recorded by study 178, 181 or 182 on the builds before 942. **R2 fails**: 52 of 60 rungs
  are the dex's reading to the last digit, 8 are not, by at most 1.8e-15 (`proof_rehearsal_1_judged.json`).
- **Their control on 944** (`proof_rehearsal_1_control_944.json`): build 944 itself, run in the same sandbox on the
  same 13, reads each exactly as 952 does. **None of the 13 is the overhaul's**: the 5 runs moved between the builds
  they were recorded on and 944; the 8 rungs are the operator's host against this sandbox.
- **So 186 is read where 185 ran itself** (`study_186_criterion_2.json`, committed before 186 starts; the first stays
  as committed): its chains, rungs, numbers and words against the runs 185 made on 942 to 944, floats to 12
  significant digits; the laws dex 185 carries from 176 to 184 counted beside and judged against nothing.
  `tools/study_compare.py` reads it so by default (contract `gsd-study-compare-2`).
- **Rehearsal 2** (`proof_rehearsal_criterion_2.json`, committed before it ran): the 10 laws whose runs 185 made
  itself, R1 to the bit and R2 to 12 digits: REHEARSAL2_RESULT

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

## Verification

GATE_RESULT
