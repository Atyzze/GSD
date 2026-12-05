# Build 964: what nothing calls

**Type: cleaning, removals only; no behaviour moves.** Made on 963. No frozen source is touched (78 frozen, 0
drifted), the science identity is the same to the bit before and after (`science_contract.parts`,
`science_identity.science_fingerprint`), the schema is the same, and no output of a law moves
(`tools/outputs_of_a_law.py --against` 960's record: 0 changed). 183 lines out of 31 files.

## Removed: 40 names that no code, test, tool or page references

Found by walking every top-level definition of the package and counting its uses as a name, an attribute, an import
or an identifier in a string, over the package, `tools/`, `main.py`, the tests and the pages' scripts (a name in a
module's own `__all__` alone is not a use); each also searched in the docs (none is named there). Every module
still imports, and the tree is clean of unused imports after them.

`calibration/__init__.py`: `PUBLIC`, `what_reads_a_start`; `calibration/contract.py`: `ENV_DEV_MODE`;
`calibration/probe_groups.py`: `root_of`; `db/repo_shared.py`: `_DETERMINISTIC_ANALYSIS_FAILURE_SQL`,
`CAMPAIGN_LINK_PURPOSES`, `CAMPAIGN_LINK_CHANNELS`; `observability/conditions.py`: `WEAR`, `READS`, `FLAGS`;
`observability/console_log.py`: `CONSOLE_LOG_CONTRACT`; `observability/law_status.py`: `SETTLED_STATES`;
`operations/outliers.py`: `LUCKY`; `operations/push_reach.py`: `lead_level`; `reporting/cycle_record.py`:
`CYCLE_RECORD_CONTRACT`; `reporting/study_explorer.py`: `GROWTH_CONTROLS`; `reporting/study_reading.py`:
`_latest_by_law`; `research/certificate_known_answers.py`: `rung_envelope`; `research/compute_efficiency.py`:
`NEIGHBOURHOOD_OPS`; `research/curvature_reading.py`: `CURVATURE_TEST_CONTRACT`; `research/d_s_slack.py`:
`settled_share`; `research/document_claims.py`:
`_span`; `research/instrument_claims.py`: `INSTRUMENT_CLAIMS_CONTRACT`; `research/look_alikes.py`:
`LOOK_ALIKES_CONTRACT`, `crossover_length`; `research/planted_geometries.py`: `PLANTED_CONTRACT`;
`research/runaway_energy.py`: `RUNAWAY_VERSION`; `research/score_known_answers.py`: `FIRST_LEVEL`;
`research/search_measure.py`: `dimension_landscape` (66 lines, the landscape's exposure bins, read by nothing since
962); `research/strata.py`: `SET_ASIDE`; `research/structure_reading.py`: `DIAMETER_EXPONENT_AT_MOST`,
`GAP_EXPONENT_AT_LEAST`; `research/study_compare.py`: `_held_terms`; `scheduling/base_block.py`:
`LIVE_SIMULATE_STATUSES`, `LIVE_ANALYSIS_STATUSES`; `scheduling/limits.py`: `REFUSAL_ABOVE_WINDOW`,
`REFUSAL_BELOW_WINDOW`; `scheduling/work_groups.py`: `GROUP_NAMES`; `services/proposer/blind.py`:
`GRID_DYNAMICS_KEYS`; `services/worker/engine_registry.py`: `COMPILED`.

## Looked at and left

- **One name in a source pinned by its own test**: `research/degree_prediction_extended.PREDICTOR_CONTRACT`. The
  file's hash is the committed predictor's (`tests/unit/test_the_extended_predictor.py`), so it stays as it is.

- **37 names in frozen sources** (167 lines; the largest `measurements/box_covering.dimension_concordance`, 47, and
  `measurements/walk_dimension.einstein_relation_check`, 44): removing one changes the file's hash and so the science
  a dex is read under. They go when a build next moves the science for its own reason.
- **38 names only tests read** (253 lines): most are the tests' own seams (a cache reset, a constant a test pins) or
  an oracle a test compares against (`research/law_paths.law_paths`, `known_structures.four_point_thinness`,
  `strata.reweighted_rate`); `services/calibration_core.run_probe_ladders` (90) is run by the scientific lane.
- **The tools of finished pilots and studies** are not archived here. Read one by one, few are free to go: the
  studies' readers are one chain (187's reads 185's, down to 181's) and 172's and 173's are in the list every bundle
  is read by (`docs/agent/NEXT_BUILD.md`, "Reading a study's bundle"); `tools/held_by_a_gate.py` writes the list the
  Dex page's "run them on" reads; most others carry the instrument's known answers. Three are plainly free
  (`d_s_error_check`, `map_first_ten`, `engine_diet`: no test, no caller, no page of the operator's). The archive is
  made with `docs/TOOLS.md`, which holds a section for each (966).
- **The depth worker's state** in the focus (`focus.contenders`, the depth list, `depth_reach.judge` and `keep`): the
  push reads a contender's campaign (`push.home_of`), so it is cut with the schema build (965), read first.

## Verification

4719 passed, 41 skipped in 1620.51s (3 lanes at once)
