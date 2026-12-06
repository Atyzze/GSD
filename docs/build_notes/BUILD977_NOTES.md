# Build 977: one execution infrastructure

**Type: correctness and shared infrastructure**

Follows build: 976

This is an unverified local candidate, not an approved release. Do not install it in a running study before the normal release gate passes. No new study bundle or live host observation was supplied.

`db/fenced_operations.py` owns transient-DB fallback, lease renewal/outage notification and ambiguous-write reconciliation/retry. Worker and analyzer retain their distinct write predicates and adapters, retry timing, logging, timeout and checkpoint policies. Unknown results with a reconciliation callback are read before any renewal or replay; analyzer attempt close retains its existing idempotent retry policy. Candidate-rebuild bounded retry is deliberately not changed. Shared SQL release deadlines do not abstract away the table-specific ownership predicates.

`operations/process_resources.py` owns process-tree memory/CPU sampling, peaks and reservation preference (PSS, USS, RSS). Shared child termination retains service-local ownership. Workload shares reject non-finite numeric inputs, normalize large finite weights without overflow, and preserve spare-capacity policy. CPU pinning uses the process's initially permitted affinity rather than assuming dense CPU numbering; running children verify all sampled thread masks, retry partial failures and do not cache failed application. External cpuset changes may require restarting a previously pinned executor to acquire a new baseline. No scientific or schema changes.

51 focused tests passed: shared primitives, existing worker/analyzer database outage and ambiguous reply tests, scheduling, failed affinity retry, architecture boundaries, comment and freeze contracts. Live PostgreSQL fencing and real fleet/affinity performance remain unverified. Full gate remains blocked.


## Verification

tests skipped (--skip-tests); this archive is not verified
