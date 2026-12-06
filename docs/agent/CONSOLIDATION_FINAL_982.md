# Consolidation programme: final audit at 982

The ten implementation stages are complete within the scope recorded below. Builds 975 and 980 were additional documentation-only checkpoints. Read `CONSOLIDATION_HANDOVER_975.md`, `CONSOLIDATION_HANDOVER_980.md` and build notes 971–982 for the individual changes. A fresh context can use this archive without the original conversation. No new context was actually launched during implementation. The last observed live study is still the state supplied at 970; no live deployment was performed.

## Finding disposition

| Finding | Build | Canonical responsibility and remaining distinctions |
|---|---|---|
| R01 | 973 | Study membership and campaign descriptors; explicit historical/live/standing-control populations. |
| R02 | 976 | Shared failure capture, counting and history; step, tick and focus recovery policies remain distinct. |
| R03 | 972 | Shared reading-comparison primitives; grouping and historical verification apply separate policies. |
| R04 | 977 | Shared fenced-operation retry, renewal and reconciliation; retain distinct SQL ownership predicates and checkpoint policies. |
| R05 | 974 | Shared ordinary atomic file publication; specialized content-addressed and multi-file publication remain separate. Multiple atomic renames are not a transaction. |
| R06 | 982 | Shared reporting fit and ladder trend in calibration/fitting.py. Frozen tolerance fit remains separate because its grid, normalization and boundary semantics differ. |
| R07 | 978 | Shared HTTP/ETag client and Dex/Top live-resource lifecycle. Other complex page refresh loops remain specialized. Partial migration. |
| R08 | 973, 978 | Canonical campaign attributes and shared law URL construction. Full backend identity parsing and partial frontend search grammar remain distinct. Context-specific labels remain. |
| R09 | 979 | Python and browser ladder aggregation deliberately retained for API compatibility and local filtering, with cross-language parity fixtures. |
| R10 | 979 | Shared table sorting, filtering and rendering primitives; Top cells/rows and Explorer-specific filters remain specialized. |
| R11 | 978 | Shared HTTP host/path parsing with explicit normalization policies. API and public proxy retain separate authorization. |
| R12 | 974 | Nine control-document readers share decoding. Known study mutation paths are guarded by a cooperative advisory lock. Not a universal document CAS; other direct flags remain. No mixed-version controllers. |
| R13 | 971, 981 | Common strict numeric, permissive conversion, JSON and statistical primitives for migrated non-frozen consumers. Frozen helpers retained. |
| R14 | 973, 981 | Shared law-reading preparation and research/classification toolkit. Counting-based pair disagreement; independent pairwise reference kept for testing. |
| R15 | 979 | Common duration styles, progress state and geometry. Specialized charts and text remain. |
| R16 | 977 | Shared process-resource measurement, reservation interpretation, termination and affinity enforcement. |
| R17 | 971 | One envelope-validation contract, set and compact-array index strategies retained. |

## Structural measurement

The same exact-body scan was applied to 970 and 982: parse all Python modules below graph_scale_dynamics, inspect function and async-function bodies with at least four source lines (including nested methods), remove an initial docstring, and group equal AST representations without source coordinates. Surplus copies equal the sum of group sizes minus one per group. This is a conservative structural measurement, not a semantic or cross-language clone detector.

| Metric | 970 | 982 |
|---|---:|---:|
| Function bodies inspected | 4408 | 4385 |
| Exact-body groups | 26 | 10 |
| Surplus exact-body copies | 45 | 15 |

83 existing production source files changed and 17 were added, counting .py, .js, .css, .html and .sql below the package; none were wholly removed. Remaining exact-body groups include frozen numeric helpers, AST visitors, frozen decision and known-answer routines, graph pair canonicalization in independent research, small text readers, Dex/seed dict normalization, boot identity lookup, two research probe selectors and API classification extraction. These residuals are lower-priority or protected; do not rewrite frozen code solely for clone counts. Other partially migrated responsibilities are disclosed above.

## Verification

- 83 focused fitting, calibration, structure, fingerprint and boundary tests passed. 40 golden reporting-fit cases from 970 match exactly.
- 119 cumulative new consolidation regression tests passed together. 33 scientific numerical tests passed. Dashboard and candidate JavaScript smoke suites both returned OK. These counts overlap with earlier focused runs; they are not a full-suite count.
- All 78 frozen scientific source hashes match 970; database schema hash unchanged (bb6eef34a8677d4346b0e8552a593eff38960a37ef298395b6f8136a6bfbc57a). Calibration estimator fingerprint e639334808716378 and cell fingerprints match for all 27 families.
- Full gate was attempted. PostgreSQL warm-up failed twice because Psycopg is absent; the lanes subsequently started and were interrupted at the execution time limit. Native Rust extension/toolchain and Python zstandard are also unavailable. Focused Python tests used GSD_ENGINE=python and the bundled calibration seed was copied to the local calibration path (excluded from release archives).
- Full native parity, live PostgreSQL concurrent mutation/fencing, full calibration, real-browser pixel comparison and extended campaign/fleet benchmarks remain unverified. Run the normal release gate on a provisioned host before deployment. All archives are unverified candidates; no release approval or remote PR.

## Residual backlog

Before a new feature build, validate 982 on the target environment. Do not mix controllers across the cooperative mutation-lock boundary. The original separate backlog includes bounded Dex decoding, full graph-state and RNG replay digests, credential hardening, connection saturation, migration infrastructure and complete calibration/test isolation. Legacy counter-verification keys remain compatible; some contextual display strings still use legacy wording. Stronger complete-graph replay evidence is not implemented. Further broad cleanup of specialized GUI refreshes and remaining control flags is optional and should have its own acceptance criteria. The separate Study 187 research agenda is retained; no further implementation build is commissioned by the consolidation request.
