# The certificate audited on known answers (992)

Criterion: `graph_scale_dynamics/resources/readings/certificate_audit_criterion_1.json` (committed 2026-12-07T00:05:00Z).

## Counted over the late run, the cycle-rank split set from the chains' own spread

**C10: too strict.** The known-answer law reached its answer in every run (worst 3.07 standard deviations; K1 holds); the certificate certified 47 of 54 runs (K2 fails).

| N | mean degree | certified | worst z | least effective samples a run | refused by |
|---|---|---|---|---|---|
| 64 | 2 | 5 of 6 | 2.03 | 45.4, 87.1, 52.8, 71.0, 67.6, 47.2 | STATIONARITY_DRIFT (1) |
| 64 | 4 | 6 of 6 | 2.28 | 17.3, 18.3, 39.7, 39.4, 33.7, 38.4 | - |
| 64 | 8 | 3 of 6 | 2.81 | 13.2, 13.9, 26.6, 18.2, 15.6, 17.9 | EFFECTIVE_SAMPLES_BELOW_TARGET (3), STATIONARITY_DRIFT (2) |
| 256 | 2 | 6 of 6 | 3.01 | 53.2, 51.7, 44.0, 59.2, 58.2, 37.0 | - |
| 256 | 4 | 6 of 6 | 3.07 | 36.2, 22.4, 28.4, 30.3, 40.1, 40.5 | - |
| 256 | 8 | 4 of 6 | 2.44 | 22.6, 21.3, 13.6, 21.0, 13.8, 18.5 | EFFECTIVE_SAMPLES_BELOW_TARGET (2), STATIONARITY_DRIFT (1) |
| 1,024 | 2 | 6 of 6 | 1.97 | 52.7, 67.8, 48.7, 26.8, 74.4, 65.5 | - |
| 1,024 | 4 | 6 of 6 | 2.5 | 34.2, 35.5, 30.5, 35.5, 16.9, 38.1 | - |
| 1,024 | 8 | 5 of 6 | 2.45 | 11.6, 19.2, 24.3, 31.6, 19.4, 23.1 | EFFECTIVE_SAMPLES_BELOW_TARGET (1), STATIONARITY_DRIFT (1) |

**B, 187's equilibrium laws at N=256.** At x64, 29 of 36 end at the ceiling (B1 fails); at x256, 14 of 36 are certified. T7: of the seeds certified only at x256, 7 held their structure and 0 moved. Of the 7 certified already at x64, 7 held their structure to x256 and 0 moved.

## Counted over the late run, the cycle-rank split set from the chains' own spread, the drift widened by its own correlation time

**C10: too strict.** The known-answer law reached its answer in every run (worst 3.07 standard deviations; K1 holds); the certificate certified 47 of 54 runs (K2 fails).

| N | mean degree | certified | worst z | least effective samples a run | refused by |
|---|---|---|---|---|---|
| 64 | 2 | 5 of 6 | 2.03 | 45.4, 87.1, 52.8, 71.0, 67.6, 47.2 | STATIONARITY_DRIFT (1) |
| 64 | 4 | 6 of 6 | 2.28 | 17.3, 18.3, 39.7, 39.4, 33.7, 38.4 | - |
| 64 | 8 | 3 of 6 | 2.81 | 13.2, 13.9, 26.6, 18.2, 15.6, 17.9 | EFFECTIVE_SAMPLES_BELOW_TARGET (3), STATIONARITY_DRIFT (2) |
| 256 | 2 | 6 of 6 | 3.01 | 53.2, 51.7, 44.0, 59.2, 58.2, 37.0 | - |
| 256 | 4 | 6 of 6 | 3.07 | 36.2, 22.4, 28.4, 30.3, 40.1, 40.5 | - |
| 256 | 8 | 4 of 6 | 2.44 | 22.6, 21.3, 13.6, 21.0, 13.8, 18.5 | EFFECTIVE_SAMPLES_BELOW_TARGET (2) |
| 1,024 | 2 | 6 of 6 | 1.97 | 52.7, 67.8, 48.7, 26.8, 74.4, 65.5 | - |
| 1,024 | 4 | 6 of 6 | 2.5 | 34.2, 35.5, 30.5, 35.5, 16.9, 38.1 | - |
| 1,024 | 8 | 5 of 6 | 2.45 | 11.6, 19.2, 24.3, 31.6, 19.4, 23.1 | EFFECTIVE_SAMPLES_BELOW_TARGET (1), STATIONARITY_DRIFT (1) |

