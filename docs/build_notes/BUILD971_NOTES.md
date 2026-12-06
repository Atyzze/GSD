# Build 971: one truth for artifacts

**Type: artifact-integrity correction and shared validation** (follows 970; first of the operator-approved 971 to 980 plan after two code reviews).

Follows build: 970

This is a candidate, not an approved release. The archive is named `GSD971_unverified.tar.zst` by design; do not install it in a running study before the normal release gate passes. No new study bundle was supplied; the last known state of 187 is the handover at 970, not a new observation.

## What was made

`artifact_store/envelope.validate_raw_envelope` is the authoritative contract for `raw-simulation-envelope-v2` in the worker, analyzer and archive reader. The worker's `streaming_envelope._validate_core` and independent endpoint checks are removed. The worker validates the whole envelope before its first blob write. The exception name `StreamingEnvelopeError` remains an alias of `EnvelopeValidationError` for callers that catch it.

The shared validator checks headers, producing-job identity, chain names, checkpoint block names, acceptance, graph invariants, trajectory list type, final count and degree, late change, provenance and finite values. A checkpoint block must name a declared chain exactly once. Numeric primitives in `domain/numeric.py` distinguish actual integers from Boolean or convertible values, and finite numbers from non-finite or overflowing values. The previous ordinary validator was the baseline; both paths now refuse Boolean moves and late-change move indices, malformed checkpoint blocks, duplicate checkpoint names and unhashable names with the same exception. The four discrepant examples from the review (fractional endpoint, invalid environment, duplicate chain name, invalid trajectory type) are rejected before publication. This does not add a comprehensive JSON schema for every optional trajectory, snapshot or provenance field.

The set-based edge index remains the ordinary path. `artifact_store/edge_validation.array_edge_index` shares the same canonical edge iteration, but uses sorted unsigned 64-bit keys and bounded binary-search batches for late-change subset and disjointness checks. For sizes above the key range it uses exact pairs instead of wrapping a key. The streaming histogram uses the existing `retention.degree_histogram` with compact array storage. Validated edge lists need not be traversed a second time for non-finite checks: every endpoint has already been checked as an integer. Other values receive the ordinary recursive finite check. The original blob publication and serialization format is retained.

No frozen source, native engine, schema, estimator, calibration value, scoring rule, study criterion or GUI code is changed. No existing evidence is rewritten. Valid payloads remain readable. Previously accepted malformed artifacts may be rejected by the worker now, as intended. No change was made to the live host or its study folders.

## Tests and measurements

`tests/unit/test_one_envelope_contract.py`: malformed headers, checkpoint and chain identities, numeric endpoints, missing blocks, late-change relations, non-finite values and producing-job mismatches fail in both entry points before any publication. Valid fixtures with and without retained checkpoints and skipped blocks round-trip all artifacts unchanged. Random set/array equivalence cases, unsigned-key limits and search-batch boundaries are exercised. `test_one_shot_sampling.py` exercises publication on completed, capped and budget-cut Python runs; `test_execution_budget_contract.py` covers the worker child.

A controlled local fixture with a late change was published by the original 970 and the candidate. All four blob digests and sizes matched (raw, compact, checkpoint, chain record). A synthetic graph of 250,000 nodes, 499,997 edges, 50,000 added and 50,000 removed late edges was checked in separate processes, with the streaming path stopped at its first blob write. On this host the 970 streaming validation plus histogram took 0.342 s and increased peak RSS by 32.23 MiB; the candidate took 0.400 s and 4.62 MiB. The ordinary path took 2.064 s / 56.49 MiB before and 0.449 s / 55.91 MiB after. These are single-run observations, not end-to-end fleet benchmarks or a guarantee at other sizes.

The full release gate is blocked in this sandbox: no installed Rust extension or toolchain, PostgreSQL runtime or psycopg, and no zstandard Python module. The local calibration seed was copied to the excluded runtime table for tests. The official packager's unverified mode is used, not a passed full gate; the operator still owns the release number and final merge. There is no remote repository connection or live Study 187 rehearsal. The full outputs-of-a-law comparison requires the native environment and is not certified here. See the candidate's next-build handoff for the 972 to 980 sequence and the separate study agenda.

The final focused run passed 102 tests (including the new differential suite, worker execution, boundary and documentation checks); three separate actual Python one-shot publication cases passed as well. The full gate was attempted: PostgreSQL warm-up failed twice because Psycopg was absent, and the remaining lanes were interrupted at the sandbox command limit.

After setting the candidate build identity to 971, 88 tests passed in a separate run (two deliberately deselected slower one-shot tests), including build identity and actual Python simulation publication. These counts overlap the earlier focused run.

The packager also completed syntax compilation, offline lock validation, wheel build, clean install and runtime-fingerprint validation before compression was interrupted by the command limit. Packaging is retried in unverified mode without repeating the wheel check.

## Verification

tests skipped (--skip-tests); this archive is not verified
