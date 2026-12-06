# Build 976: one way to fail and recover

**Type: correctness and shared infrastructure**

Follows build: 975

This is an unverified local candidate, not an approved release. Do not install it in a running study before the normal release gate passes. No new study bundle or live host observation was supplied.

`operations/failures.py` owns exception descriptions, originating source frames, occurrence timestamps and counters, best-effort rollback, named failure history and whole-step recovered history. `step_parts`, `ticks` and `focus` delegate. `FailureTracker` supports the existing distinct history keys for parts and ticks; whole-focus promotion occurs only after recovery. Serialized flags and history remain compatible. Part-specific state undo, database error propagation, tick exception selection and whole-focus behavior remain explicit. Source-frame selection now consistently requires the actual package directory, not a similarly named archive root. The tracker captures a single timestamp for a new occurrence. This is not a new transaction across the two failure-history flags.

25 focused tests passed, including repeated/independent failure histories, clearing, rollback policies, controller recovery, persistence, comment contract and science freeze. No changed frozen source. Full gate remains blocked.


## Verification

tests skipped (--skip-tests); this archive is not verified
