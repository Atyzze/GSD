# Build 945: what a class is for, whether the moves reach a lattice, and the overhaul's design

**Type: readings and tools, on the operator's word** of 2026-12-03 15:53 (the analysis and the plan for 945 to 953)
and 18:30 ("Agree with all recommendations, make all the builds"). Nothing that runs changes: no frozen source, no
schema, no engine (`tools/science_freeze.py`: 78 sources, 0 drifted). The header's build mark reads GSD B945.

## Why

The operator asked for the data and code analysed whole, the classes judged and bettered, and the data restructured
with dex 185 still readable, and then, before the starts or the classes are redone, what a class is for (18:10). The
answer agreed at 18:30: read first, in this build, on data already in hand; build the data layer next (946 to 948);
the reading layer on what this build reads (949 to 951); 186 the proof run (952); the handover (953). The whole plan
is `docs/agent/OVERHAUL.md`.

## What it read

- **B, what a class is** (`tools/class_reading.py`; criterion `class_reading_criterion_1.json`, committed after the
  sandbox preview of the same day, whose numbers it names; judged `docs/readings/class_reading_1_judged.md`). B5
  fails, the rest hold. On study 185's 2,275 laws read with all eight starts at 4,096, the paper and a law's terms
  predict each start's word for 79 to 83% by nearest neighbours (the most common word 57 to 67%); every start's word
  is told by the other seven and the law for 90 to 94%, so all eight add something. On dex 185's 315 laws the
  outcomes anchored on the calibration table's lattices are order-free and move 0.39% of law pairs under one
  standard error of noise, where today's grouping moves 24 to 46 laws under random orders. The class 949 reads is the
  eight settled words (117 classes, 916's 37 their projection): adding the outcomes moves eight times the law pairs
  under noise, so they are read beside it. d_B decides no anchor and 0.1% of the words.
- **C, can the moves reach a geometry** (`tools/reach_geometry.py`; criterion `reach_geometry_criterion_1.json`,
  committed before its seeds ran; judged `docs/readings/reach_geometry_1_judged.md`). R3 fails, the rest hold: no arm
  brings P1 from empty to its lattice. A hundred times the sweeps ends at 0.78 of the torus's energy at 1,024 and 0.75
  at 4,096; cooled from beta 0.5 to 8 at 0.83, 0.79 and 0.73 at 16,384; cooled to beta 2, below the same sweeps at
  beta 2. The ends are a glass of squares: a node of degree 4 in 99%, up to 0.8 squares a node, d_s 3.7 to 5.1
  where the torus reads 2.0. The survey's negatives are bounded by its dynamics.
- **The audits** (`tools/class_audit.py`, `tools/data_audit.py`) give the analysis's counts on 185's bundle and dex:
  313 of 315 laws' words read back from their numbers; 25 laws flip a word under noise in 1 draw in 20, 10 in 1 in 4;
  129 of 295 laws change a word at 16,384; 95 MB of 312 in copies (the calibration table twelve times); 3,370 of
  47,942 seeds whose six lattice chains never ran; 308 seeds at two multipliers; 14,387 dex reading rows for 4,686
  distinct readings; the focus flag 1.6 MB in 56 keys.
- **Study 185's record** (`tools/study_record.py`, `graph_scale_dynamics/resources/readings/study_185_record.json`):
  every law of dex 185 with its words at 4,096 and 16,384 and its 916 class, every zone; 186 is read against it.

## What changed

- `graph_scale_dynamics/research/`: `class_audit.py`, `class_prediction.py`, `reach_geometry.py`, `study_record.py`,
  `data_audit.py`; `tools/`: the five tools above, in `docs/TOOLS.md`.
- The readings: the two criteria (committed alone first), C's 31 runs and both judged files, 185's record, each
  pinned in `tests/fixtures/committed_readings.json`, which this build moves, and indexed in `docs/readings/README.md`.
- `graph_scale_dynamics/resources/ui/system.js`: the header's build mark reads GSD B945.
- `docs/agent/OVERHAUL.md`: what a class is for, the design, the map of 944's inventory, the builds 946 to 953 with
  their acceptance, study 186 as the proof run, the decisions taken.
- The starts' trial of the analysis (ten starts on 16 laws) is kept for 948, where the registry gives the new starts
  builders the fleet's own path reads; here it would have needed a patch of the calibration's families.

## Tests

`tests/unit/test_a_class_is_read_by_what_it_predicts.py` (anchors, settled words, the projection, the predictors,
and reading B chosen by its own numbers as its criterion says), `test_the_moves_are_asked_whether_they_reach_a_lattice.py`
(the cooled law, one run, the judgement of the committed runs), `test_study_185_is_recorded_before_186_reads_it.py`
(the record, its differences, the data audit), and a smoke case for the header's mark in `tests/ui/dashboard_smoke.js`.

## For the operator

- Nothing to apply: 945 runs nothing differently. Merge 928 to 945 in order.

## Verification

4609 passed, 41 skipped in 1487.51s (3 lanes at once)
