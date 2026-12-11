# Build 1047: the constants in one home

**Type: a fold, nothing moving** (`docs/agent/PLAN_1042.md`, its 1047; `docs/agent/PLAN_1025.md`, its 1033: "the
probes' names (16 modules), the six lattices, the twin starts' names (nine places) ... none set alike in two modules").
Made on 1046. No engine, no schema, no frozen source, no decision rule and no output of a law moves: every module
keeps its names, now read from one place.

## What changed

- **`graph_scale_dynamics/domain/names.py`**, the one home of the lists of names more than one module set alike: the
  four probes (`PROBES`), the three that read space (`SPACE_PROBES`), the three exponents (`EXPONENTS`), the twin
  starts (`TWINS`), the six lattices (`LATTICES`), the accounting signs (`SIGNS`), the kinetic shares (`SHARES`), the
  run's digest (`DIGEST`), the damaged torus's probes (`PROBED`) and a bundle's endings (`ARCHIVE_ENDINGS`). Like the
  rest of `domain/` it imports nothing of the package.
- **32 modules and `tools/table_rule.py`** read them from there under the names they had (`probe_groups.GEOMETRY_CHANNELS`,
  `landscape_chains.PROBE_KEYS`, `probes_known_answers.EVERY_PROBE`, `fingerprint.NEVER_MOVED`,
  `zone_search.KINETIC` among them), so no caller changes; `conditions.ORDER` is the twins and the lattices, and
  `job_creation.RESERVED_START_NAMES` the twins as a set; `calibration/rule.PROBES`, never read in its module, is gone
  and `tools/table_rule.py` reads the home. 19 places set the four probes at 1046; one does now, beside
  the three frozen sources that keep their own.
- **What stays twice, and why**: a frozen source cannot import (`docs/agent/SCIENCE_FREEZE.md`): the probes in
  `decisions/engine.py`, `law_score.py` and `two_chains.py`; the twins in `structure_gate.py`, `two_chains.py` and
  `space_score.py`; the signs in `engine/engine.py`; `DIMENSION`, `APART_BY_HISTORY` and `SHAPED` in both
  `decisions/depth.py` and `decisions/starts_rule.py`; the work parts in `engine/engine.py` and
  `scaleflow/one_shot.py`. A test holds the home to what the frozen sources say.

## The tests

`tests/contract/test_what_was_merged_has_one_home.py`: no list of two or more names is set alike in two modules
outside the frozen sources (the scan of 1016, made a test), and the home says what the frozen sources say (the
probes, the space probes, the twins as `chain_list` names them, the signs, and `study_design.STARTS_READING_KEYS`
against `decisions/engine.SPEC_DECIDES_WHEN`). `tests/contract` whole: 86 passed.

## Verification

5283 passed, 41 skipped in 1651.51s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.68s (0:03:03)
