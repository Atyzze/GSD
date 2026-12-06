# Build 982: consolidation milestone and final audit

**Type: correctness and shared infrastructure**

Follows build: 981

This is an unverified local candidate, not an approved release. Do not install it in a running study before the normal release gate passes. No new study bundle or live host observation was supplied.

## Changes

The identical reporting `finite_size_fit` and `ladder_trend` functions formerly in calibration/deviation.py and services/calibration_core.py now have one owner, calibration/fitting.py. The calibration package exposes the shared functions to the service. Frozen calibration/finite_size.py retains its distinct scientific fitting policy; there was no freeze reanchoring of modified science.

Forty golden output cases from 970 cover edge inputs, noisy fits and different omega values. All match exactly. 83 focused tests passed. A cumulative run of the ten new consolidation suites passed 119 tests; 33 selected numerical scientific tests and both JavaScript smoke suites passed. Exact-body scan: 26 groups and 45 surplus bodies in 970, 10 groups and 15 surplus bodies in 982. All 78 frozen sources, database schema, estimator fingerprint and 27 calibration-family cell fingerprints match 970.

See `docs/agent/CONSOLIDATION_FINAL_982.md` for all 17 finding dispositions, partial migrations, intentional independent implementations, scan method and residual backlog. This finishes the ten-stage programme with the two inserted handovers. The full gate was attempted but PostgreSQL warm-up failed twice (Psycopg absent), and the lanes were interrupted at the execution time limit. Native parity and live PostgreSQL tests remain required. No deployment or release approval.


## Verification

tests skipped (--skip-tests); this archive is not verified
