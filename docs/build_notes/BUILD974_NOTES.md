# Build 974: one way to persist state

**Type: correctness and shared infrastructure**

Follows build: 973

This is an unverified local candidate, not an approved release. Do not install it in a running study before the normal release gate passes. No new study bundle or live host observation was supplied.

## Shared persistence

`infrastructure/files.py` owns unique sibling staging, atomic replacement, cleanup, optional file and directory synchronization, and unchanged-content detection. Report/evidence/bundle/overview/landscape writers and resume checkpoint publication delegate to it. Serialization and volatile report policies remain with their consumers. Checkpoint and note are staged before publication, but two renames are not a single atomic transaction.

`db/control_documents.py` owns dictionary flag decoding, optional contract validation, writes and guarded read-modify-write. Nine duplicated readers now delegate. A short-lived session advisory lock covers the full load-to-save operation for the known focus, push, seed, Dex, scout and controller mutators, including the API verification command. Nested calls on the same repository reuse the lock. The existing transaction lock for row publication remains. This is cooperative exclusion, not universal CAS: any future writer must use the guard; a full deployment must not run older unguarded controllers alongside it. Direct replacement by the low-level save API remains possible.

Tests: 41 passed and one stale traceback assertion failed on the initial focused run; updated the assertion for the Build 972 call structure. Follow-up: 25 passed (file staging, concurrent fake-repository mutations, row persistence, controller recovery, architecture boundaries, code style and science freeze). Added a two-connection PostgreSQL concurrency test; not run here. 78 frozen sources unchanged. Live lock contention, lock loss, crash durability and full performance remain to be verified on a provisioned host.


## Verification

tests skipped (--skip-tests); this archive is not verified
