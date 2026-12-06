# Consolidation handover at 975

This is a handover-only candidate after four implementation builds (971–974). It changes release metadata and documentation, not runtime logic. Use the complete archive as the baseline in a fresh context. The source and test results, not this summary, are authoritative. No new operator host data was supplied; the last reported Study 187 state is still 970's handoff.

## Start here

1. Read `CLAUDE.md`, `docs/agent/ENVIRONMENT.md` (especially section 10), `docs/agent/NEXT_BUILD.md`, this page, and the notes of 971–975. Verify `BUILD_NUMBER`, manifest, schema and the science freeze. Work in a clone, not a running study. Run the normal baseline release gate when the dependencies are present. Do not mix builds in the same live folder.
2. The operator asked for the consolidation roadmap to be implemented through its end, inserting a handover-only build after each four implementation builds. Numbering is 971–974, handover 975, 976–979, handover 980, 981–982. No new science or unrelated features. A new context can continue directly with 976. Keep each candidate and its build notes; do not claim passed release or approval from a local check.
3. The sandbox used for 971–974 lacked the Rust extension/toolchain, psycopg/PostgreSQL and the Python zstandard module. Tests used `GSD_ENGINE=python` and copied the bundled calibration seed to the excluded local probe calibration table. The official packager produced `_unverified` archives, not passed releases. Never silently skip a failing full gate. The supplied tree contains no remote checkout or current live study.

## Completed mechanisms and evidence

| Build | Canonical owner | Result and limitations |
|---|---|---|
| 971 | `artifact_store/envelope.py`, `edge_validation.py`, `domain/numeric.py` | One validator; set/array indexes intentionally differ. 102 focused tests, later overlapping 88 and 59; valid fixture digests matched 970. Local synthetic streaming memory improvement. |
| 972 | `observability/reading_comparison.py`, `operations/dex3.py` | Explicit missing evidence, coverage and counter conflict; versioned Dex 4 manifest, legacy readers. 47 passed, 1 native skip. Whole-table decompression remains unbounded. Historical exact-counter keys retained for criteria, not full graph identity. |
| 973 | `domain/campaign.py`, `operations/study_membership.py`, `operations/law_reading.py` | Canonical campaign/reading access; historical and live inclusion policies are explicit. 39 focused tests passed. |
| 974 | `infrastructure/files.py`, `db/control_documents.py` | Unique staging, shared typed flag reads, guarded focus/push/seed/Dex/scout mutations. 41 passed, one old traceback expectation failed; corrected for 972, then 25 passed. PostgreSQL concurrency test added but not executed. Cooperative lock, not universal CAS; direct low-level replacements and old writers remain unsafe for mixed-version mutation. Body/note and body/meta are pairs of atomic renames, not multi-file transactions. |

All 78 frozen sources remain unchanged; schema hash unchanged. Each archive uses the project release allowlist. No source was re-anchored to hide scientific drift.

## Remaining implementation scope

- **976:** `operations/step_parts.py`, `ticks.py`, `focus.failed/passed` and `lifecycle_recovery.py`: share source-location extraction, failure records, occurrence history and rollback, preserve per-step undo and DB propagation policies, tick error filtering, focus historical recovery shape. Use 974's `ControlDocument` where appropriate. Preserve serialized flags and existing failure history. Test repeated failures, independent clearing and recovery.
- **977:** worker/analyzer lease renewal and outage logging (`LeaseThroughAnOutage`, `ClaimThroughAnOutage`, `unless_the_database_is_away`); shared process-tree resource sampler, PSS/USS/RSS, termination. Keep fenced SQL ownership predicates and simulation checkpoint policy explicit. Fix non-finite shares and affinity enforcement retries; test DB outage reconciliation and stale lease ownership. Full host lane required.
- **978:** shared ETag client, error semantics and live refresh lifecycle in `resources/ui/system.js`; migrate candidate and repeated Dex/Top logic; share canonical law URL construction and clipboard. Web/API request parsing and host normalization share a primitive but permissions remain separate. Test 304, forced refresh, overlapping requests, subpath and admin access.
- **979:** common Top/Explorer table sorting/filtering/rendering as feasible, common progress geometry, duration styles, ladder parity or remove unused duplicated aggregate. Preserve existing scientific tie-breaking and GUI behavior. No framework rewrite.
- **980:** second handover-only build; update this account with actual outcomes and limitations. No runtime edits.
- **981:** research/classification `law_sets`, `pairs_moved`, `perturbed`; retain independent reference oracle, verify counting algorithm on valid partitions. Consolidate equivalent numeric and JSON utilities, do not change distinct validation policies or frozen sources incidentally.
- **982:** consolidate identical non-frozen `finite_size_fit` and `ladder_trend` in `calibration/deviation.py` and `services/calibration_core.py`. The frozen `calibration/finite_size.py` has distinct scientific policies; retain it unless equivalence and operator-approved re-anchoring are demonstrated. Audit every redundancy finding R01–R17, report what remains, run the full gate on the proper host.

Separate backlog: full graph-state replay digests, bounded Dex decoding, administrative authentication and connection saturation hardening, schema migrations. Do not hide these in the programme. The independent Study 187 reading agenda stays in NEXT_BUILD; judge only on new supplied evidence against its committed criterion. No production deployment is authorized by these candidates.
