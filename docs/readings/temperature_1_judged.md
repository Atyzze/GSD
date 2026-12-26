# At which steady temperature does a283415b come soonest from nothing to its closed sheet of squares and stay on it, at N=64 and at N=256; and does a temperature that changes along the run, begun warm and cooled, bring it there sooner than the best steady one?

Every number here is counted again from the committed rows: python3 -m graph_scale_dynamics.research.temperature_reading. Beta is one over the temperature, so a low beta is hot. In brackets: where the 90% interval begins and ends. k, M and B are thousands, millions and billions of sweeps.

**The short of it.** The law is `a283415b…babe`, drawn at beta 4 (beta is one over the temperature: low is hot).

- **N=64: steady beta 3.25**, warmer than drawn. The slowest quarter of 1,000 fresh seeds needs 3.74 million sweeps, 5.5 times fewer than at beta 4.
- **N=256: steady beta 4.0**, the law as drawn: 1.7 billion sweeps for the slowest quarter of 60 fresh seeds. A step of 0.25 either way takes 1.7 times as long.
- **Why that one and no other.** Colder, a run gets caught: at N=64 from about beta 3.6 on, the longer it has waited the longer it still has to (a run that outlasted nine in ten has 2 times the mean wait before it at 3.6, 3 times at 4, 6.5 times at 4.5; at N=256 the seeds are too few to say). Hotter, the sheet itself does not last: below beta 2.94 at N=64 and 3.38 at N=256 a finished one no longer stands for nine tenths of the time. The best beta lies between the two, where a run that has waited is no worse off than one that begins.
- **A larger graph wants a colder law.** N=128 was run to test that, with its answer written down first: 3.62 said, 3.56 seen (3.38 to 3.64). The line through the three sizes is beta 4.00 + 0.55 x ln(N/256), 0.38 colder at every doubling, which says 4.75 at N=1,024 (4.5 to 4.9). No time to the sheet was measured there, so that is what the line says and not what was seen. The pilot of build 1152 points the same way: at 1,024 nodes beta 4 levelled off above the sheet and beta 5 went on.
- **A temperature that changes along the run is not faster.** At N=64 the best of 60 profiles needs as many sweeps as the best steady beta (1.00 times as fast, 0.92 to 1.08, on 1,000 fresh seeds each), and it is itself all but steady. At N=256 the best of 12 is 0.79 times as fast (0.54 to 1.19, 60 seeds each). At the best steady beta the wait still to come is the same however long a run has waited, as it is for one rare step, so a hot spell at the beginning has nothing to shorten.
- **Cooled after the sheet is reached, it costs nothing.** At N=64 a run that goes from 3.25 to 4 evenly over 20 million sweeps is as fast (0.97, 0.87 to 1.08) and ends at the law's own beta. It was chosen after the race was seen.

**One prediction that failed besides P3.** By the logarithm of the size a finished sheet of 1,024 nodes should have been lost at beta 3.82 and hotter. Four seeds at each beta, 300 million sweeps each: it stood on its lowest energy for 90% to 98% of the time from 3.5 to 3.9, and for 99% and more from 4 on. Either the line does not hold for staying, or 300 million sweeps are too few to see so large a sheet go.

![Time to the final form by steady temperature and size](temperature_1_map.png)

![Changing temperatures beside steady ones](temperature_1_profiles.png)

What was not done as the criterion says:

- The search looks one step finer round the best steady temperature at N=64 (two halvings, not one), so that a changing one does not win by an end temperature that fell between two steady ones. Settled before the search began.
- A temperature or profile is left after its first seeds (six, or four for a profile) where fewer than half came there or they stood on it less than half the time: 5 of the 60 profiles at N=64. At N=256 also where their geometric mean was over three times the best steady one's. Settled while the race at N=64 ran, before the one at N=256.
- At N=256 the race had two rounds, 12 profiles on 8 seeds and 3 on 24, in place of three. Settled before it began, to spare time.
- From about 18:20 on 2026-12-25 a run was also cut after five million changes. That cuts runs at N=256 at beta 3.75 and hotter only, and each counts as as long as it ran.
- Fewer seeds than the criterion's: at N=64 79 at beta 5, 60 at 2.9, 5.5 and 6, 72 at 2.75 and 6 at 2.5 (these two are the search's own runs, cut sooner); at N=256 12 of 32 at beta 3.75, 6 of 8 at 3.5, 12 of 24 at 5.5.
- The runs were to be made from a copy of the code set apart. Until 20:57 some or all were made from the tree being worked on, whose bookkeeping changed meanwhile and whose moves did not. 78 of those rows, drawn at random over both sizes, steady and changing, were run again with the code as it stood at 20:44: all 78 the same to the last digit.
- At N=128 beta 3.25 was stopped after 12 of 60 seeds, whose slowest quarter took about four times as long as at 3.5; 3.375 and 3.625 were added after 3.25, 3.5 and 3.75 were seen, to place the bottom.
- No sheet was put down at N=128: the square start is made for square numbers only. Runs that came to the sheet there stood on it for 85% of the time at beta 3.25, which is why 3.25 does not count at that size.

## Steady temperatures at N=64

| beta | seeds | came there | sweeps, middle seed | sweeps, slowest quarter | nine in ten by | stands on it | the best is so many times as fast | seconds a seed |
|---|---|---|---|---|---|---|---|---|
| 2.5 | 6 | 33% | 31.1M (17.2M to 31.1M) | 31.1M (31.1M to 31.1M) | 31.1M | 8.3% | too few came to say | 91 |
| 2.75 | 72 | 100% | 3.68M (2.97M to 4.38M) | 12.3M (9.87M to 14.6M) | 12.6M | 74.0% | 3.57 (2.84 to 4.38), p 5e-05 | 5.4 |
| 2.9 | 60 | 100% | 2.08M (1.08M to 2.83M) | 5.65M (4.56M to 6.9M) | 5.88M | 91.3% | 1.64 (1.29 to 2.06), p 0.0038 | 1.6 |
| 3 | 400 | 100% | 1.39M (1.29M to 1.53M) | 4.24M (3.85M to 4.62M) | 4.39M | 96.6% | 1.23 (1.07 to 1.41), p 0.012 | 0.75 |
| 3.1 | 400 | 100% | 1.4M (1.26M to 1.55M) | 3.92M (3.6M to 4.25M) | 4.12M | 97.8% | 1.14 (0.99 to 1.30), p 0.035 | 0.58 |
| 3.2 | 400 | 100% | 1.22M (1.07M to 1.35M) | 3.66M (3.34M to 3.96M) | 3.81M | 98.3% | 1.06 (0.93 to 1.22), p 0.41 | 0.44 |
| **3.25** | 300 | 100% | 1.2M (1.05M to 1.31M) | 3.45M (3.1M to 3.83M) | 3.53M | 99.3% |  | 0.34 |
| 3.3 | 400 | 100% | 1.18M (1.1M to 1.32M) | 3.61M (3.29M to 3.95M) | 3.63M | 99.2% | 1.05 (0.91 to 1.21), p 0.27 | 0.38 |
| 3.4 | 400 | 100% | 1.21M (1.09M to 1.36M) | 3.98M (3.55M to 4.47M) | 3.97M | 99.1% | 1.15 (0.98 to 1.35), p 0.15 | 0.28 |
| 3.5 | 400 | 100% | 1.39M (1.27M to 1.53M) | 4.79M (4.32M to 5.31M) | 4.93M | 99.6% | 1.39 (1.19 to 1.61), p 0.0029 | 0.3 |
| 3.6 | 400 | 100% | 1.67M (1.5M to 1.85M) | 6.66M (5.88M to 7.53M) | 6.3M | 99.7% | 1.93 (1.64 to 2.27), p 5e-05 | 0.21 |
| 3.75 | 400 | 100% | 1.92M (1.66M to 2.15M) | 9.48M (8.15M to 11M) | 9.49M | 99.9% | 2.75 (2.29 to 3.31), p 5e-05 | 0.4 |
| 4 | 400 | 100% | 3.02M (2.58M to 3.28M) | 18.2M (15.1M to 21.6M) | 20.6M | 99.9% | 5.28 (4.26 to 6.52), p 5e-05 | 0.46 |
| 4.25 | 300 | 100% | 4.07M (3.52M to 5.04M) | 29.9M (23.6M to 37.3M) | 30.6M | 100.0% | 8.66 (6.70 to 11.18), p 5e-05 | 0.3 |
| 4.5 | 300 | 100% | 6.42M (5.67M to 8.22M) | 90.2M (64.3M to 125M) | 88.6M | 100.0% | 26.15 (18.46 to 36.53), p 5e-05 | 1.8 |
| 5 | 79 | 99% | 18.2M (11.8M to 29.6M) | 348M (172M to 698M) | 509M | 100.0% | 100.77 (50.03 to 200.33), p 5e-05 | 0.73 |
| 5.5 | 60 | 92% | 66.5M (40.2M to 218M) | 4.61B (2.08B to 7.77B) | 4.23B | 100.0% | 1337.22 (598.82 to 2184.80), p 5e-05 | 1.1 |
| 6 | 60 | 85% | 126M (81.2M to 299M) | 10.1B (4.7B to 14.7B) | 14.5B | 100.0% | too few came to say | 1.6 |

A sheet put there stands on it for: 7% at 2.5, 19% at 2.6, 36% at 2.7, 73% at 2.8, 86% at 2.9, 95% at 3, 97% at 3.1, 99% at 3.25, 99% at 3.5, 100% at 4. Nine tenths from beta 2.94 on.
The bottom of the curve: beta 3.25 (3.19 to 3.32) by the slowest quarter, 3.25 (3.18 to 3.30) by the geometric mean of all seeds.

How much longer a run waits, on average, once it has waited longer than so many of the others (looked at after the runs, no bar):

| beta | at the start | after 10% | after 25% | after 50% | after 75% | after 90% |
|---|---|---|---|---|---|---|
| 3.25 | 1.65M (1.51M to 1.81M) | 1.42M (1.29M to 1.58M) | 1.43M (1.26M to 1.6M) | 1.45M (1.25M to 1.66M) | 1.6M (1.32M to 1.92M) | 1.72M (1.32M to 2.15M) |
| 4 | 8.03M (6.77M to 9.34M) | 8.19M (6.82M to 9.76M) | 9.07M (7.44M to 10.9M) | 11.6M (9.35M to 14M) | 17.8M (14.1M to 22.3M) | 24.2M (17.3M to 32.2M) |
| 5.5 | 1.78B (964M to 2.75B) | 1.98B (1B to 3B) | 2.37B (1.32B to 3.68B) | 3.48B (1.99B to 5.08B) | 5.6B (3.08B to 8.53B) | 8.73B (5.09B to 12.3B) |

## Steady temperatures at N=128

| beta | seeds | came there | sweeps, middle seed | sweeps, slowest quarter | nine in ten by | stands on it | the best is so many times as fast | seconds a seed |
|---|---|---|---|---|---|---|---|---|
| 3.25 | 12 | 100% | 107M (66M to 294M) | 356M (246M to 371M) | 364M | 85.4% | 3.94 (2.61 to 4.96), p 0.00045 | 1.8e+02 |
| 3.375 | 60 | 100% | 47.7M (38.2M to 54.4M) | 127M (101M to 150M) | 125M | 94.1% | 1.41 (1.01 to 1.89), p 0.037 | 22 |
| **3.5** | 60 | 100% | 33.4M (24.7M to 44.5M) | 90.3M (70.6M to 116M) | 86.5M | 98.2% |  | 8.3 |
| 3.625 | 60 | 100% | 37.8M (30.2M to 54.6M) | 119M (95M to 140M) | 119M | 99.1% | 1.32 (0.96 to 1.77), p 0.083 | 7 |
| 3.75 | 60 | 100% | 42.9M (33.1M to 52.5M) | 121M (90.3M to 155M) | 121M | 99.0% | 1.34 (0.93 to 1.90), p 0.087 | 3.9 |
| 4 | 60 | 100% | 59.2M (41.4M to 79.9M) | 203M (149M to 275M) | 222M | 99.1% | 2.25 (1.52 to 3.30), p 0.0013 | 4 |
| 4.25 | 60 | 100% | 78.2M (65.5M to 96.4M) | 397M (270M to 557M) | 365M | 99.7% | 4.40 (2.77 to 6.75), p 5e-05 | 3.4 |

The bottom of the curve: beta 3.56 (3.38 to 3.64) by the slowest quarter, 3.58 (3.38 to 3.67) by the geometric mean of all seeds.

How much longer a run waits, on average, once it has waited longer than so many of the others (looked at after the runs, no bar):

| beta | at the start | after 10% | after 25% | after 50% | after 75% | after 90% |
|---|---|---|---|---|---|---|
| 3.5 | 46M (37.6M to 55.9M) | 37.7M (28.6M to 47.4M) | 36.7M (26.7M to 48.3M) | 39.4M (26.6M to 54.8M) | 41.7M (20.6M to 64.7M) | 60.1M (29M to 95.2M) |
| 4 | 93.2M (71.6M to 119M) | 85.6M (61.1M to 113M) | 91.3M (63.6M to 121M) | 96.7M (64.7M to 139M) | 117M (63M to 177M) | 130M (43.6M to 247M) |
| 4.25 | 172M (121M to 235M) | 172M (118M to 239M) | 187M (120M to 262M) | 225M (139M to 334M) | 275M (125M to 461M) | 447M (164M to 752M) |

## Steady temperatures at N=256

| beta | seeds | came there | sweeps, middle seed | sweeps, slowest quarter | nine in ten by | stands on it | the best is so many times as fast | seconds a seed |
|---|---|---|---|---|---|---|---|---|
| 3.25 | 6 | 0% | 420M (419M to 426M) | 426M (423M to 427M) | 427M | - | too few came to say | 1.2e+02 |
| 3.5 | 6 | 0% | 1.1B (1.09B to 1.36B) | 1.35B (1.14B to 1.54B) | 1.54B | - | too few came to say | 3.4e+02 |
| 3.75 | 12 | 92% | 1.2B (916M to 1.97B) | 2.92B (1.86B to 3.61B) | 3.2B | 98.1% | 1.75 (1.07 to 2.63), p 0.027 | 2.5e+02 |
| **4** | 32 | 100% | 484M (422M to 707M) | 1.66B (1.18B to 2.05B) | 1.65B | 99.7% |  | 38 |
| 4.25 | 32 | 100% | 727M (545M to 971M) | 2.88B (1.85B to 3.91B) | 3.78B | 99.7% | 1.73 (1.06 to 2.71), p 0.061 | 29 |
| 4.5 | 32 | 100% | 1.24B (751M to 2.51B) | 8.64B (5.66B to 10.8B) | 8.8B | 99.9% | 5.19 (3.22 to 7.89), p 0.00045 | 38 |
| 5 | 24 | 79% | 2.32B (1.71B to 5.26B) | 15.6B (8.16B to 19.8B) | 19.4B | 100.0% | too few came to say | 32 |
| 5.5 | 12 | 50% | 14B (2.54B to 20B) | 20B (18.8B to 20B) | 20B | 100.0% | too few came to say | 56 |
| 6 | 12 | 17% | 20B (20B to 20B) | 20B (20B to 20B) | 20B | 100.0% | too few came to say | 74 |

A sheet put there stands on it for: 12% at 3, 31% at 3.1, 49% at 3.2, 70% at 3.3, 97% at 3.4, 98% at 3.5, 99% at 3.75, 100% at 4, 100% at 4.5. Nine tenths from beta 3.38 on.
The bottom of the curve: beta 4.01 (3.90 to 4.06) by the slowest quarter, 4.06 (3.89 to 4.13) by the geometric mean of all seeds.

How much longer a run waits, on average, once it has waited longer than so many of the others (looked at after the runs, no bar):

| beta | at the start | after 10% | after 25% | after 50% | after 75% | after 90% |
|---|---|---|---|---|---|---|
| 4 | 783M (615M to 973M) | 629M (440M to 834M) | 590M (388M to 811M) | 743M (484M to 988M) | 691M (402M to 1.01B) | 435M (105M to 837M) |
| 4.5 | 3.24B (2.26B to 4.35B) | 3.26B (2.09B to 4.52B) | 3.67B (2.39B to 5.01B) | 4.59B (3.08B to 6.13B) | 3.73B (2.26B to 5.36B) | 2.2B (672M to 4.18B) |

## How the best steady temperature follows the size

A line through the bottoms at N=64, 128, 256, by the slowest quarter: beta 4.00 at N=256 (3.89 to 4.04) and +0.55 x ln(N/256) (0.44 to 0.60), which is +0.38 at every doubling. By the geometric mean of all seeds the rate is 0.57 (0.44 to 0.65). As a power it is 4.00 x (N/256)^0.152 (0.125 to 0.169). Past the largest size run, each row is what the line says and not what was seen.

| N | the bottom seen | the line in ln N | the power |
|---|---|---|---|
| 64 | 3.25 (3.19 to 3.32) | 3.24 | 3.24 |
| 128 | 3.56 (3.38 to 3.64) | 3.62 | 3.60 |
| 256 | 4.01 (3.90 to 4.06) | 4.00 | 4.00 |
| 512 | not run | 4.38 (4.21 to 4.45) | 4.45 (4.26 to 4.53) |
| 1,024 | not run | 4.75 (4.52 to 4.86) | 4.94 (4.65 to 5.10) |
| 4,096 | not run | 5.51 (5.14 to 5.70) | 6.10 (5.52 to 6.43) |
| 16,384 | not run | 6.27 (5.76 to 6.54) | 7.54 (6.56 to 8.13) |
| 65,536 | not run | 7.03 (6.38 to 7.37) | 9.31 (7.79 to 10.27) |
| 1,048,576 | not run | 8.55 (7.61 to 9.05) | 14.21 (10.99 to 16.40) |

A finished sheet put down there stands on its lowest energy for nine tenths of the time: at N=64 from beta 2.94, at N=256 from beta 3.38, at N=1,024 at every beta tried, 3.5 and colder.
At N=1,024: 90% at 3.5, 97% at 3.6, 98% at 3.7, 96% at 3.8, 90% at 3.9, 99% at 4, 100% at 4.25, 100% at 4.5.

## Changing temperatures at N=64

| on fresh seeds | seeds | came there | sweeps, middle seed | sweeps, slowest quarter | nine in ten by | stands on it |
|---|---|---|---|---|---|---|
| as drawn: steady 4 | 1000 | 100% | 3.05M (2.89M to 3.33M) | 20.6M (18.1M to 23.3M) | 21.8M | 99.9% |
| best steady: steady 3.25 | 1000 | 100% | 1.23M (1.16M to 1.3M) | 3.74M (3.52M to 3.96M) | 3.93M | 99.1% |
| best changing: straight 3.153 to 3.206 over 9.691e+04 | 1000 | 100% | 1.25M (1.17M to 1.35M) | 3.75M (3.54M to 3.95M) | 3.89M | 98.7% |

The best steady one against the law as drawn: 5.51 times as fast by the slowest quarter (4.81 to 6.33), 2.49 at the middle seed (2.28 to 2.78), sooner in 73% of all pairs of seeds (p 5e-05).

The best changing one against the law as drawn: 5.50 times as fast by the slowest quarter (4.78 to 6.28), 2.44 at the middle seed (2.23 to 2.75), sooner in 73% of all pairs of seeds (p 5e-05).

The best changing one against the best steady one: 1.00 times as fast by the slowest quarter (0.92 to 1.08), 0.98 at the middle seed (0.90 to 1.08), sooner in 50% of all pairs of seeds (p 0.59).

**Taken by the rule: steady 3.25.**

The last round of the race, 160 seeds each: straight 3.153 to 3.206 over 9.691e+04, 3.24M; by factors 3.711 to 3.342 over 1.865e+05, 3.29M; one step 2.561 to 3.272 over 1.266e+05, 3.65M; by factors 3.332 to 3.242 over 2.433e+06, 4.01M; one step 3.239 to 3.381 over 1.573e+06, 4.11M.

In the first round 50 profiles began warmer than they ended, their middle one with a geometric mean of 2.98M sweeps; 5 began colder, 1.45M. The best changing one spends 100% of a middle seed's time within a tenth of the best steady beta.

## Changing temperatures at N=256

| on fresh seeds | seeds | came there | sweeps, middle seed | sweeps, slowest quarter | nine in ten by | stands on it |
|---|---|---|---|---|---|---|
| best steady, and as drawn: steady 4 | 60 | 100% | 658M (545M to 794M) | 1.68B (1.27B to 2.17B) | 1.6B | 99.3% |
| best changing: by factors 4.567 to 4.113 over 9.33e+07 | 60 | 100% | 732M (589M to 937M) | 2.11B (1.56B to 2.76B) | 2.09B | 99.5% |

The best changing one against the best steady one: 0.79 times as fast by the slowest quarter (0.54 to 1.19), 0.88 at the middle seed (0.62 to 1.21), sooner in 44% of all pairs of seeds (p 0.87).

**Taken by the rule: steady 4.**

The last round of the race, 24 seeds each: by factors 4.567 to 4.113 over 9.33e+07, 1.27B; by factors 4.51 to 3.956 over 1.726e+08, 1.48B; straight 3.881 to 3.946 over 4.848e+07, 1.58B.

## Profiles that are plainly cooled, on fresh seeds

Chosen after the race was seen, so no bar rests on them.

| N | profile | seeds | sweeps, middle seed | sweeps, slowest quarter | stands on it | times as fast as the best steady one, slowest quarter | sooner in so many pairs of seeds |
|---|---|---|---|---|---|---|---|
| 64 | by doublings 2.731 to 3.571 over 5.934e+04 | 500 | 1.45M (1.34M to 1.59M) | 5.85M (5.15M to 6.63M) | 99.5% | 0.64 (0.56 to 0.74) | 44% |
| 64 | one step 2.561 to 3.272 over 1.266e+05 | 1000 | 1.29M (1.21M to 1.37M) | 3.75M (3.53M to 3.96M) | 99.0% | 1.00 (0.92 to 1.08) | 48% |
| 64 | straight 3.25 to 4 over 2e+07 | 500 | 1.31M (1.19M to 1.42M) | 3.86M (3.51M to 4.25M) | 99.5% | 0.97 (0.87 to 1.08) | 49% |

## From other starts

| start | steady 3.25: middle seed, slowest quarter | steady 4: middle seed, slowest quarter |
|---|---|---|
| N=64, bcc | 1.37M, 4M (60 of 60) | 2.93M, 15.4M (60 of 60) |
| N=64, cubic | 1.01M, 3.38M (60 of 60) | 2.51M, 12.7M (60 of 60) |
| N=64, random | 895k, 2.75M (60 of 60) | 3M, 20.5M (60 of 60) |
| N=64, tesseract | 1.31M, 3.54M (60 of 60) | 2.38M, 15.5M (60 of 60) |
| N=64, triangular | 1.13M, 3.35M (60 of 60) | 2.03M, 18.7M (60 of 60) |

## The predictions

| | said before the runs | held |
|---|---|---|
| T1 | at N=64 the best steady beta lies below 4, the law as drawn, and its slowest quarter needs at least 1.5 times fewer sweeps | yes |
| T2 | the best steady beta is higher (colder) at N=256 than at N=64 | yes |
| T3 | on the hot side the final form is lost: at N=64 a sheet put there stands on it for less than nine tenths of the time at beta 2.75 and hotter, and at N=256 the beta below which it is lost is higher than at N=64 | yes |
| P1 | at N=64 the best changing temperature is not taken by the rule: once the graph is nearly a sheet, what it waits for is one rare step, and a steady temperature waits for that as well as any | yes |
| P2 | at N=256 neither | yes |
| P3 | of the 60 profiles at N=64, those that begin warmer than they end have a lower geometric mean than those that begin colder, by the middle of each kind | **no** |
| P4 | the best changing temperature at N=64 spends most of its time within a tenth of the best steady beta | yes |
