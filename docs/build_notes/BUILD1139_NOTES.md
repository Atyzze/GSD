**Type: study 198, committed before it starts: the fleet sweeps every parameter of every law with a class; its criterion and its reader; 13 laws put in by the program itself. No reading moves.**

# Build 1139: study 198

The operator, 2026-12-22 20:03: "sweep all parameters of all the laws that are currently classified and tried to find universality behavior basically". The seventh of the ten builds. 1138 made the sweep; this build asks the
fleet for it. No schema change; it goes over a running folder and changes nothing there: the rules act only in 198.

## What changed

- **Study 198**: 197's rules on laws of its own, with a dex read in. Half of the workers find how far each law can go in its weights, its temperature, its locality and its share of swaps. The centre of every class goes
  first, then every other law with a class that is not archived, then new classes as the blind draw finds them. About 125 core hours for the 750 laws of dex 195: 16 hours with 8 of 16
  workers on it.
- **The 13 laws that lock lattices no law of the dex does** are put into `import/` by the program at the first start. Nothing has to be done by hand.
- **Its criterion is committed before it starts**: W1 to W3 have no exception (every law swept, no locked start moves, the 13 lock what they were made to), W4 to W6 are set a tenth or more under what the sandbox showed.
- **198 takes 197's place where 197 was not started**: it holds 197's rules and reads 197's V1 to V5 on its own runs.

## Tried

Study 198 was started here in a folder of its own on two workers, with the compact dex of the study of dex 195 in its `import/` (115 laws with a class), and stopped after about an hour and a half of work, most of it beside a gate. It is a trial, not a reading.

- The program put the 13 laws in, read the dex in, and began the sweeps with the centres of the classes by itself. Home's Workers name them "its limits".
- **Six laws were swept, none failed**, eleven minutes of one core each beside other work. They have 26 edges in a weight at zero temperature.
- All 5 edges at which a locked start is the first to change are the formula's. All 5 locked starts run beside the edge that would end their lock stayed. 24 of the 26 edges came out the same on a second seed.
- All 6 have a limit in the moves: 5 in the locality, 3 in the share of swaps.
- 184 runs of a start proved unable to move, and none moved. The 13 laws put in had not run yet when it was stopped, so W3 is untried on real runs; that they lock what they should is worked out and tested.
- The reader (`tools/study_198_reading.py`) reads the bundle the trial made. It had counted laws with a start not read as laws with a class; that is mended, with a test.

## Code

- `resources/readings/study_198_design.json`, `study_198_criterion.json`, `studies.json`; `tests/fixtures/committed_readings.json` moved with them. `tools/study_198_reading.py` (new, held by the freeze).
- `operations/hand_fed.py`: `given_by_the_design`; `operations/imports.py` calls it.
- Tests: `test_study_198_sweeps_every_parameter_of_every_law_with_a_class.py`.

## What the operator decides

Nothing new. Merge 1137 and 1138, then this, and start 198 in a new, empty folder with the newest dex in its `import/`.

## Verification

GATE_RESULT
