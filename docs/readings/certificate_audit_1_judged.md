# The certificate audited on known answers (992)

Criterion: `graph_scale_dynamics/resources/readings/certificate_audit_criterion_1.json` (committed 2026-12-07T00:05:00Z).

## Counted over the last chunk

**C10: too strict.** The known-answer law reached its answer in every run (worst 3.43 standard deviations; K1 holds); the certificate certified 8 of 54 runs (K2 fails).

| N | mean degree | certified | worst z | least effective samples a run | refused by |
|---|---|---|---|---|---|
| 64 | 2 | 2 of 6 | 3.43 | 15.5, 11.5, 15.5, 20.7, 16.6, 13.6 | EFFECTIVE_SAMPLES_BELOW_TARGET (4), STARTS_STRUCTURAL_DISAGREED (1), STATIONARITY_DRIFT (1) |
| 64 | 4 | 0 of 6 | 1.92 | 13.6, 10.4, 12.2, 10.0, 11.6, 12.6 | EFFECTIVE_SAMPLES_BELOW_TARGET (6), STARTS_STRUCTURAL_DISAGREED (4), STATIONARITY_DRIFT (1) |
| 64 | 8 | 0 of 6 | 2.81 | 6.2, 9.1, 16.3, 8.6, 4.7, 8.1 | EFFECTIVE_SAMPLES_BELOW_TARGET (5), STARTS_STRUCTURAL_DISAGREED (5), STATIONARITY_DRIFT (1) |
| 256 | 2 | 2 of 6 | 2.76 | 8.4, 21.8, 12.0, 7.2, 17.3, 15.7 | EFFECTIVE_SAMPLES_BELOW_TARGET (4), STATIONARITY_DRIFT (1) |
| 256 | 4 | 0 of 6 | 3.07 | 5.7, 5.3, 9.7, 8.1, 6.6, 9.0 | EFFECTIVE_SAMPLES_BELOW_TARGET (6) |
| 256 | 8 | 0 of 6 | 2.44 | 12.8, 9.2, 5.2, 13.4, 11.2, 4.9 | EFFECTIVE_SAMPLES_BELOW_TARGET (6), STARTS_STRUCTURAL_DISAGREED (1), STATIONARITY_DRIFT (1) |
| 1,024 | 2 | 4 of 6 | 2.6 | 18.2, 12.6, 26.6, 9.3, 21.8, 17.4 | EFFECTIVE_SAMPLES_BELOW_TARGET (2) |
| 1,024 | 4 | 0 of 6 | 2.5 | 11.2, 11.9, 13.9, 11.9, 13.9, 15.5 | EFFECTIVE_SAMPLES_BELOW_TARGET (6) |
| 1,024 | 8 | 0 of 6 | 2.45 | 4.6, 9.4, 5.2, 4.3, 6.7, 4.8 | EFFECTIVE_SAMPLES_BELOW_TARGET (6), STARTS_STRUCTURAL_DISAGREED (1), STATIONARITY_DRIFT (3) |

**B, 187's equilibrium laws at N=256.** At x64, 36 of 36 end at the ceiling (B1 holds); at x256, 12 of 36 are certified. T7: of the seeds certified only at x256, 12 held their structure and 0 moved. Of the 0 certified already at x64, 0 held their structure to x256 and 0 moved.

**C, 187's zero-temperature laws at N=256.** 8 of 36 certify at x64 and 22 of 36 at x256. Rest refusals by kind: {"coarsens_slowly": 62, "other": 3} (R5 not borne out).

## Counted over the late run

**C10: too strict.** The known-answer law reached its answer in every run (worst 3.07 standard deviations; K1 holds); the certificate certified 37 of 54 runs (K2 fails).

| N | mean degree | certified | worst z | least effective samples a run | refused by |
|---|---|---|---|---|---|
| 64 | 2 | 4 of 6 | 2.03 | 45.4, 87.1, 52.8, 71.0, 67.6, 47.2 | STARTS_STRUCTURAL_DISAGREED (1), STATIONARITY_DRIFT (1) |
| 64 | 4 | 2 of 6 | 1.92 | 17.3, 18.3, 39.7, 39.4, 41.2, 38.4 | STARTS_STRUCTURAL_DISAGREED (4) |
| 64 | 8 | 0 of 6 | 2.81 | 13.2, 13.9, 26.6, 18.2, 15.6, 17.9 | EFFECTIVE_SAMPLES_BELOW_TARGET (3), STARTS_STRUCTURAL_DISAGREED (5), STATIONARITY_DRIFT (2) |
| 256 | 2 | 6 of 6 | 3.01 | 53.2, 51.7, 44.0, 59.2, 58.2, 37.0 | - |
| 256 | 4 | 6 of 6 | 3.07 | 36.2, 22.4, 28.4, 30.3, 40.1, 40.5 | - |
| 256 | 8 | 3 of 6 | 2.44 | 22.6, 21.3, 13.6, 21.0, 13.8, 18.5 | EFFECTIVE_SAMPLES_BELOW_TARGET (2), STARTS_STRUCTURAL_DISAGREED (1), STATIONARITY_DRIFT (1) |
| 1,024 | 2 | 6 of 6 | 1.97 | 52.7, 67.8, 48.7, 26.8, 74.4, 65.5 | - |
| 1,024 | 4 | 6 of 6 | 2.5 | 34.2, 35.5, 30.5, 35.5, 16.9, 38.1 | - |
| 1,024 | 8 | 4 of 6 | 2.45 | 11.6, 19.2, 24.3, 31.6, 19.4, 23.1 | EFFECTIVE_SAMPLES_BELOW_TARGET (1), STARTS_STRUCTURAL_DISAGREED (1), STATIONARITY_DRIFT (1) |

**B, 187's equilibrium laws at N=256.** At x64, 29 of 36 end at the ceiling (B1 fails); at x256, 13 of 36 are certified. T7: of the seeds certified only at x256, 7 held their structure and 0 moved. Of the 7 certified already at x64, 7 held their structure to x256 and 0 moved.

