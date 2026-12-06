# Build 981: one research toolkit

**Type: correctness and shared infrastructure**

Follows build: 980

This is an unverified local candidate, not an approved release. Do not install it in a running study before the normal release gate passes. No new study bundle or live host observation was supplied.

## Research and classification primitives

`classes/metrics.py` owns `law_sets`, `pairs_moved` and `perturbed`, consumed by both class audit and production checked reading. The pair-disagreement numerator is calculated as left-pair count + right-pair count - twice the joint-pair count over the common laws. Normal hashable reflexive labels use a linear counting algorithm; non-reflexive or unhashable labels retain a pairwise fallback. The independent quadratic oracle lives in the regression tests. Perturbation preserves iteration order, exact RNG calls, shapes and final random state. A one-off local 3,000-law synthetic comparison gave identical 0.03594642658663999, 0.3990 seconds reference vs 0.00352 seconds counting (113.4x); not a fleet benchmark. The tests include 200 randomized comparisons, edge cases and 50,000 laws.

40 functions in 33 existing modules were migrated to shared classification, numeric, median, timestamp, gzip-row and recursive JSON primitives. `domain/numeric.py` distinguishes actual finite int/float (reject bool) from explicit permissive conversion (including the legacy bool/text acceptance). Nonrepresentable huge integers return None instead of raising OverflowError in migrated non-frozen readers. `infrastructure/json_values.py` shares traversal with separate key and report-scalar policies; strict artifact validation is not replaced by null normalization. `infrastructure/records.py` shares ISO parsing and streamed gzip NDJSON loading with explicit missing-file policy. Dex groups, claims and focus's type reading also reuse `LawReading`. Existing public function names remain imported aliases or narrow wrappers. Equivalent routines in the frozen sources stay independent; no broad conversion of scientific code.

Checks: 90 focused tests, followed by 45 passed and 1 native skip, including reference equivalence, RNG state, report normalization, calibrated structure, artifact contract and domain reading tests. The runs are not the full gate. All 78 frozen files unchanged. No live host, native engine or database benchmark.


## Verification

tests skipped (--skip-tests); this archive is not verified
