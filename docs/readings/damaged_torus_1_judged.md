# The lattice law from damaged tori, judged

Read by `tools/damaged_torus.py judge` from `damaged_torus_1_runs.json` against `graph_scale_dynamics/resources/readings/damaged_torus_criterion.json` (committed 2026-12-02T00:08:26Z, before any run of its seeds).

**Failing: D1, D8.**

| | prediction | |
|---|---|---|
| D1 | it keeps a whole torus: by the law's own moves the whole torus ends edge for edge on every seed at beta 4, beta 8 and zero temperature, and with no more than 2 edges in a thousand nodes differing at beta 2, at every size and both lengths | **fails** |
| D2 | it melts at beta 1: the whole torus ends with more edges differing than it has nodes, on every seed, by both ways of moving | **holds** |
| D3 | it mends nothing by its own moves: from 1 in 256 to 1 in 4, at every size, both lengths and every temperature from beta 2 to zero, no seed ends at the torus's energy, and the median of the edges that differ at the end is above the number that differed at the start | **holds** |
| D4 | nor by the local walk: the same, with the given starts moved by the walk | **holds** |
| D5 | the damage spreads: from 1 in 16 the median of the edges that differ at the end is more than twice the number at the start, by both ways, at every size, both lengths and every temperature from beta 2 to zero | **holds** |
| D6 | a quarter rewired is all forgotten: at ten times the sweeps, by the law's own moves, the starts with 1 in 4 and with every edge rewired and the chain from empty end within 0.03 of one another in their share of the torus's energy (medians), at both sizes | **holds** |
| D7 | from empty it does not get there, and less so the larger the graph: the chain from empty ends below 0.85 of the torus's energy at every size, temperature and length (median), and lower at each larger size of the same length and temperature | **holds** |
| D8 | the probes see the damage: on the ladder's first seed, by the law's own moves, the whole torus's end is read as the plain torus (d_s within 0.1, half-volume radius within 1), the radius falls at each step from whole to 1 in 256 to 1 in 64 to 1 in 16 at every size, and the 1 in 256 end's radius is below 0.9 of the plain torus's | **fails** |
| D9 | the walk moves the labels and not the geometry: by the local walk at beta 2 the whole torus ends with edges that differ on every seed at every size and both lengths, keeps at least 0.995 of the torus's energy on every seed, and on the ladder's first seed is read by the probes as the plain torus (d_s within 0.1, radius within 1) | **holds** |

## Where a prediction fails

* **D1**, the law's own moves, beta 2, 2,500 sweeps, N=1,024, the torus whole: 3 of 5 seeds end edge for edge, at most 4 edges differing.
* **D8**, the law's own moves, beta 2, 250 sweeps, N=16,384, the torus whole: the whole torus's end reads d_s 1.93 beside the plain torus's 2.01, half-volume radius 61.8 beside 64.0; the radius by step 61.8, 21.3, 14.4, 10.4.

## What is mended

For each way of moving, temperature and length, over the sizes run: on how many runs the whole torus ends edge for edge, and of the starts from 1 in 256 to 1 in 4 rewired the largest damage whose median ends nearer the torus than it began and the largest that ends edge for edge on every seed.

| moved by | temperature | sweeps | sizes | the whole torus ends edge for edge, of runs | its most edges differing | largest damage ending nearer | largest damage mended whole |
|---|---|---|---|---|---|---|---|
| the law's own moves | beta 1 | 250 | 4,096 | 0 of 5 | 9,098 | none | none |
| the law's own moves | beta 2 | 250 | 1,024, 4,096, 16,384 | 13 of 15 | 1 | none | none |
| the law's own moves | beta 4 | 250 | 4,096 | 5 of 5 | 0 | none | none |
| the law's own moves | beta 8 | 250 | 4,096 | 5 of 5 | 0 | none | none |
| the law's own moves | zero temperature | 250 | 4,096 | 5 of 5 | 0 | none | none |
| the law's own moves | beta 2 | 2,500 | 1,024, 4,096 | 7 of 10 | 4 | none | none |
| the local walk | beta 1 | 250 | 4,096 | 0 of 5 | 9,057 | none | none |
| the local walk | beta 2 | 250 | 1,024, 4,096, 16,384 | 0 of 15 | 932 | none | none |
| the local walk | beta 4 | 250 | 4,096 | 5 of 5 | 0 | none | none |
| the local walk | beta 8 | 250 | 4,096 | 5 of 5 | 0 | none | none |
| the local walk | zero temperature | 250 | 4,096 | 5 of 5 | 0 | none | none |
| the local walk | beta 2 | 2,500 | 1,024, 4,096 | 0 of 10 | 2,116 | none | none |

## The damage ladder, at beta 2

| moved by | temperature | sweeps | N | start | edges differing, start | at the end: median (least to most) | seeds edge for edge | seeds at the torus's energy | share of the torus's energy, start | at the end | squares a node | nodes of degree 4 | d_s (plain) | half-volume radius (plain) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| the law's own moves | beta 2 | 250 | 1,024 | from empty | 2,048 | 4,102 (4,090 to 4,106) | 0 of 5 | 0 of 5 | -20.000 | 0.520 | 0.440 | 96.9% | 4.18 (1.95) | 6.1 (16.0) |
| the law's own moves | beta 2 | 250 | 1,024 | the torus whole | 0 | 0 (0 to 0) | 5 of 5 | 5 of 5 | 1.000 | 1.000 | 1.000 | 100.0% | 1.95 (1.95) | 16.0 (16.0) |
| the law's own moves | beta 2 | 250 | 1,024 | 1 in 256 rewired | 16 | 25 (22 to 31) | 0 of 5 | 0 of 5 | 0.951 | 0.973 | 0.983 | 98.8% | 2.23 (1.95) | 11.9 (16.0) |
| the law's own moves | beta 2 | 250 | 1,024 | 1 in 64 rewired | 64 | 124 (114 to 168) | 0 of 5 | 0 of 5 | 0.803 | 0.907 | 0.919 | 96.5% | 2.52 (1.95) | 9.2 (16.0) |
| the law's own moves | beta 2 | 250 | 1,024 | 1 in 16 rewired | 256 | 1,099 (1,023 to 1,126) | 0 of 5 | 0 of 5 | 0.217 | 0.696 | 0.662 | 94.7% | 3.58 (1.95) | 7.0 (16.0) |
| the law's own moves | beta 2 | 250 | 1,024 | 1 in 4 rewired | 1,024 | 3,580 (3,504 to 3,650) | 0 of 5 | 0 of 5 | -1.596 | 0.535 | 0.459 | 96.9% | 4.14 (1.95) | 6.4 (16.0) |
| the law's own moves | beta 2 | 250 | 1,024 | every edge rewired | 4,096 | 4,088 (4,078 to 4,100) | 0 of 5 | 0 of 5 | -4.675 | 0.531 | 0.450 | 97.3% | 4.17 (1.95) | 6.2 (16.0) |
| the law's own moves | beta 2 | 250 | 4,096 | from empty | 8,192 | 16,408 (16,396 to 16,424) | 0 of 5 | 0 of 5 | -20.000 | 0.291 | 0.233 | 97.7% | 5.65 (1.89) | 7.2 (32.0) |
| the law's own moves | beta 2 | 250 | 4,096 | the torus whole | 0 | 0 (0 to 0) | 5 of 5 | 5 of 5 | 1.000 | 1.000 | 1.000 | 100.0% | 1.89 (1.89) | 32.0 (32.0) |
| the law's own moves | beta 2 | 250 | 4,096 | 1 in 256 rewired | 64 | 100 (97 to 109) | 0 of 5 | 0 of 5 | 0.951 | 0.973 | 0.982 | 98.7% | 2.37 (1.89) | 16.5 (32.0) |
| the law's own moves | beta 2 | 250 | 4,096 | 1 in 64 rewired | 256 | 514 (508 to 532) | 0 of 5 | 0 of 5 | 0.804 | 0.902 | 0.912 | 96.8% | 3.07 (1.89) | 11.8 (32.0) |
| the law's own moves | beta 2 | 250 | 4,096 | 1 in 16 rewired | 1,024 | 3,448 (3,332 to 3,501) | 0 of 5 | 0 of 5 | 0.230 | 0.673 | 0.630 | 95.3% | 4.48 (1.89) | 8.6 (32.0) |
| the law's own moves | beta 2 | 250 | 4,096 | 1 in 4 rewired | 4,096 | 13,368 (13,256 to 13,592) | 0 of 5 | 0 of 5 | -1.766 | 0.357 | 0.297 | 97.0% | 5.57 (1.89) | 7.5 (32.0) |
| the law's own moves | beta 2 | 250 | 4,096 | every edge rewired | 16,384 | 16,409 (16,407 to 16,412) | 0 of 5 | 0 of 5 | -5.016 | 0.302 | 0.240 | 98.0% | 5.69 (1.89) | 7.2 (32.0) |
| the law's own moves | beta 2 | 250 | 16,384 | from empty | 32,768 | 65,702 (65,670 to 65,724) | 0 of 5 | 0 of 5 | -20.000 | 0.122 | 0.101 | 97.8% | 7.29 (2.01) | 8.5 (64.0) |
| the law's own moves | beta 2 | 250 | 16,384 | the torus whole | 0 | 0 (0 to 1) | 3 of 5 | 3 of 5 | 1.000 | 1.000 | 1.000 | 100.0% | 1.93 (2.01) | 61.8 (64.0) |
| the law's own moves | beta 2 | 250 | 16,384 | 1 in 256 rewired | 256 | 408 (406 to 417) | 0 of 5 | 0 of 5 | 0.951 | 0.972 | 0.982 | 98.6% | 2.97 (2.01) | 21.3 (64.0) |
| the law's own moves | beta 2 | 250 | 16,384 | 1 in 64 rewired | 1,024 | 1,953 (1,894 to 1,972) | 0 of 5 | 0 of 5 | 0.807 | 0.901 | 0.912 | 96.6% | 3.94 (2.01) | 14.4 (64.0) |
| the law's own moves | beta 2 | 250 | 16,384 | 1 in 16 rewired | 4,096 | 11,756 (11,614 to 12,107) | 0 of 5 | 0 of 5 | 0.235 | 0.676 | 0.637 | 95.2% | 5.55 (2.01) | 10.4 (64.0) |
| the law's own moves | beta 2 | 250 | 16,384 | 1 in 4 rewired | 16,384 | 50,331 (50,077 to 50,538) | 0 of 5 | 0 of 5 | -1.778 | 0.257 | 0.210 | 97.4% | 7.09 (2.01) | 9.0 (64.0) |
| the law's own moves | beta 2 | 250 | 16,384 | every edge rewired | 65,536 | 65,695 (65,682 to 65,718) | 0 of 5 | 0 of 5 | -5.011 | 0.121 | 0.102 | 97.8% | 7.29 (2.01) | 8.6 (64.0) |
| the local walk | beta 2 | 250 | 1,024 | from empty | 2,048 | 4,102 (4,090 to 4,106) | 0 of 5 | 0 of 5 | -20.000 | 0.520 | 0.440 | 96.9% | 4.18 (1.95) | 6.1 (16.0) |
| the local walk | beta 2 | 250 | 1,024 | the torus whole | 0 | 48 (20 to 100) | 0 of 5 | 1 of 5 | 1.000 | 0.999 | 0.998 | 100.0% | 1.95 (1.95) | 16.0 (16.0) |
| the local walk | beta 2 | 250 | 1,024 | 1 in 256 rewired | 16 | 167 (130 to 184) | 0 of 5 | 0 of 5 | 0.951 | 0.963 | 0.987 | 97.7% | 2.07 (1.95) | 13.2 (16.0) |
| the local walk | beta 2 | 250 | 1,024 | 1 in 64 rewired | 64 | 484 (448 to 514) | 0 of 5 | 0 of 5 | 0.803 | 0.882 | 0.925 | 94.5% | 2.32 (1.95) | 10.3 (16.0) |
| the local walk | beta 2 | 250 | 1,024 | 1 in 16 rewired | 256 | 1,840 (1,711 to 1,864) | 0 of 5 | 0 of 5 | 0.217 | 0.716 | 0.740 | 92.0% | 3.03 (1.95) | 7.8 (16.0) |
| the local walk | beta 2 | 250 | 1,024 | 1 in 4 rewired | 1,024 | 3,619 (3,491 to 3,634) | 0 of 5 | 0 of 5 | -1.596 | 0.512 | 0.519 | 92.5% | 4.01 (1.95) | 6.5 (16.0) |
| the local walk | beta 2 | 250 | 1,024 | every edge rewired | 4,096 | 4,076 (4,073 to 4,083) | 0 of 5 | 0 of 5 | -4.675 | 0.098 | 0.473 | 90.4% | 4.28 (1.95) | 6.0 (16.0) |
| the local walk | beta 2 | 250 | 4,096 | from empty | 8,192 | 16,408 (16,396 to 16,424) | 0 of 5 | 0 of 5 | -20.000 | 0.291 | 0.233 | 97.7% | 5.65 (1.89) | 7.2 (32.0) |
| the local walk | beta 2 | 250 | 4,096 | the torus whole | 0 | 180 (162 to 276) | 0 of 5 | 1 of 5 | 1.000 | 0.999 | 0.998 | 100.0% | 1.88 (1.89) | 31.9 (32.0) |
| the local walk | beta 2 | 250 | 4,096 | 1 in 256 rewired | 64 | 556 (499 to 644) | 0 of 5 | 0 of 5 | 0.951 | 0.966 | 0.986 | 98.0% | 2.28 (1.89) | 19.9 (32.0) |
| the local walk | beta 2 | 250 | 4,096 | 1 in 64 rewired | 256 | 2,008 (1,954 to 2,053) | 0 of 5 | 0 of 5 | 0.804 | 0.882 | 0.926 | 94.5% | 2.76 (1.89) | 13.6 (32.0) |
| the local walk | beta 2 | 250 | 4,096 | 1 in 16 rewired | 1,024 | 7,249 (7,054 to 7,491) | 0 of 5 | 0 of 5 | 0.230 | 0.710 | 0.736 | 92.4% | 3.89 (1.89) | 9.5 (32.0) |
| the local walk | beta 2 | 250 | 4,096 | 1 in 4 rewired | 4,096 | 14,518 (14,394 to 14,600) | 0 of 5 | 0 of 5 | -1.766 | 0.330 | 0.405 | 89.6% | 5.50 (1.89) | 7.5 (32.0) |
| the local walk | beta 2 | 250 | 4,096 | every edge rewired | 16,384 | 16,479 (16,428 to 16,488) | 0 of 5 | 0 of 5 | -5.016 | -0.164 | 0.296 | 85.3% | 5.64 (1.89) | 7.0 (32.0) |
| the local walk | beta 2 | 250 | 16,384 | from empty | 32,768 | 65,702 (65,670 to 65,724) | 0 of 5 | 0 of 5 | -20.000 | 0.122 | 0.101 | 97.8% | 7.29 (2.01) | 8.5 (64.0) |
| the local walk | beta 2 | 250 | 16,384 | the torus whole | 0 | 714 (576 to 932) | 0 of 5 | 0 of 5 | 1.000 | 0.999 | 0.998 | 100.0% | 2.02 (2.01) | 63.3 (64.0) |
| the local walk | beta 2 | 250 | 16,384 | 1 in 256 rewired | 256 | 2,327 (2,144 to 2,469) | 0 of 5 | 0 of 5 | 0.951 | 0.966 | 0.986 | 98.0% | 2.57 (2.01) | 25.7 (64.0) |
| the local walk | beta 2 | 250 | 16,384 | 1 in 64 rewired | 1,024 | 7,895 (7,609 to 7,922) | 0 of 5 | 0 of 5 | 0.807 | 0.884 | 0.929 | 94.6% | 3.41 (2.01) | 16.9 (64.0) |
| the local walk | beta 2 | 250 | 16,384 | 1 in 16 rewired | 4,096 | 28,427 (28,059 to 28,965) | 0 of 5 | 0 of 5 | 0.235 | 0.707 | 0.733 | 92.3% | 4.80 (2.01) | 11.5 (64.0) |
| the local walk | beta 2 | 250 | 16,384 | 1 in 4 rewired | 16,384 | 57,759 (57,575 to 57,990) | 0 of 5 | 0 of 5 | -1.778 | 0.205 | 0.343 | 86.2% | 6.97 (2.01) | 8.7 (64.0) |
| the local walk | beta 2 | 250 | 16,384 | every edge rewired | 65,536 | 67,190 (67,115 to 67,214) | 0 of 5 | 0 of 5 | -5.011 | -0.684 | 0.175 | 74.2% | 7.34 (2.01) | 8.0 (64.0) |

## The temperature profile

| moved by | temperature | sweeps | N | start | edges differing, start | at the end: median (least to most) | seeds edge for edge | seeds at the torus's energy | share of the torus's energy, start | at the end | squares a node | nodes of degree 4 | d_s (plain) | half-volume radius (plain) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| the law's own moves | beta 1 | 250 | 4,096 | from empty | 8,192 | 16,800 (16,796 to 16,825) | 0 of 5 | 0 of 5 | -20.000 | 0.149 | 0.309 | 78.8% |  |  |
| the law's own moves | beta 1 | 250 | 4,096 | the torus whole | 0 | 8,880 (8,775 to 9,098) | 0 of 5 | 0 of 5 | 1.000 | 0.235 | 0.382 | 78.6% |  |  |
| the law's own moves | beta 1 | 250 | 4,096 | 1 in 256 rewired | 64 | 9,150 (8,898 to 9,313) | 0 of 5 | 0 of 5 | 0.951 | 0.229 | 0.379 | 78.4% |  |  |
| the law's own moves | beta 1 | 250 | 4,096 | 1 in 64 rewired | 256 | 9,936 (9,848 to 10,278) | 0 of 5 | 0 of 5 | 0.804 | 0.213 | 0.358 | 78.3% |  |  |
| the law's own moves | beta 1 | 250 | 4,096 | 1 in 16 rewired | 1,024 | 11,970 (11,896 to 12,048) | 0 of 5 | 0 of 5 | 0.230 | 0.180 | 0.339 | 78.7% |  |  |
| the law's own moves | beta 1 | 250 | 4,096 | 1 in 4 rewired | 4,096 | 15,355 (15,147 to 15,425) | 0 of 5 | 0 of 5 | -1.766 | 0.157 | 0.322 | 78.2% |  |  |
| the law's own moves | beta 1 | 250 | 4,096 | every edge rewired | 16,384 | 16,802 (16,776 to 16,829) | 0 of 5 | 0 of 5 | -5.016 | 0.151 | 0.304 | 78.3% |  |  |
| the law's own moves | beta 4 | 250 | 4,096 | from empty | 8,192 | 16,398 (16,390 to 16,404) | 0 of 5 | 0 of 5 | -20.000 | 0.298 | 0.230 | 98.3% |  |  |
| the law's own moves | beta 4 | 250 | 4,096 | the torus whole | 0 | 0 (0 to 0) | 5 of 5 | 5 of 5 | 1.000 | 1.000 | 1.000 | 100.0% |  |  |
| the law's own moves | beta 4 | 250 | 4,096 | 1 in 256 rewired | 64 | 103 (95 to 107) | 0 of 5 | 0 of 5 | 0.951 | 0.972 | 0.982 | 98.7% |  |  |
| the law's own moves | beta 4 | 250 | 4,096 | 1 in 64 rewired | 256 | 499 (457 to 546) | 0 of 5 | 0 of 5 | 0.804 | 0.902 | 0.911 | 96.8% |  |  |
| the law's own moves | beta 4 | 250 | 4,096 | 1 in 16 rewired | 1,024 | 3,744 (3,512 to 3,910) | 0 of 5 | 0 of 5 | 0.230 | 0.668 | 0.626 | 95.7% |  |  |
| the law's own moves | beta 4 | 250 | 4,096 | 1 in 4 rewired | 4,096 | 13,526 (13,232 to 13,641) | 0 of 5 | 0 of 5 | -1.766 | 0.357 | 0.286 | 97.9% |  |  |
| the law's own moves | beta 4 | 250 | 4,096 | every edge rewired | 16,384 | 16,395 (16,388 to 16,405) | 0 of 5 | 0 of 5 | -5.016 | 0.293 | 0.227 | 98.7% |  |  |
| the law's own moves | beta 8 | 250 | 4,096 | from empty | 8,192 | 16,391 (16,382 to 16,407) | 0 of 5 | 0 of 5 | -20.000 | 0.291 | 0.225 | 98.5% |  |  |
| the law's own moves | beta 8 | 250 | 4,096 | the torus whole | 0 | 0 (0 to 0) | 5 of 5 | 5 of 5 | 1.000 | 1.000 | 1.000 | 100.0% |  |  |
| the law's own moves | beta 8 | 250 | 4,096 | 1 in 256 rewired | 64 | 101 (99 to 115) | 0 of 5 | 0 of 5 | 0.951 | 0.973 | 0.981 | 98.8% |  |  |
| the law's own moves | beta 8 | 250 | 4,096 | 1 in 64 rewired | 256 | 500 (486 to 535) | 0 of 5 | 0 of 5 | 0.804 | 0.900 | 0.914 | 96.5% |  |  |
| the law's own moves | beta 8 | 250 | 4,096 | 1 in 16 rewired | 1,024 | 3,603 (3,562 to 3,854) | 0 of 5 | 0 of 5 | 0.230 | 0.665 | 0.628 | 95.4% |  |  |
| the law's own moves | beta 8 | 250 | 4,096 | 1 in 4 rewired | 4,096 | 13,652 (13,512 to 13,759) | 0 of 5 | 0 of 5 | -1.766 | 0.351 | 0.278 | 97.9% |  |  |
| the law's own moves | beta 8 | 250 | 4,096 | every edge rewired | 16,384 | 16,401 (16,392 to 16,404) | 0 of 5 | 0 of 5 | -5.016 | 0.291 | 0.227 | 98.5% |  |  |
| the law's own moves | zero temperature | 250 | 4,096 | from empty | 8,192 | 16,368 (16,360 to 16,377) | 0 of 5 | 0 of 5 | -20.000 | 0.304 | 0.231 | 99.0% |  |  |
| the law's own moves | zero temperature | 250 | 4,096 | the torus whole | 0 | 0 (0 to 0) | 5 of 5 | 5 of 5 | 1.000 | 1.000 | 1.000 | 100.0% |  |  |
| the law's own moves | zero temperature | 250 | 4,096 | 1 in 256 rewired | 64 | 106 (94 to 108) | 0 of 5 | 0 of 5 | 0.951 | 0.981 | 0.977 | 99.6% |  |  |
| the law's own moves | zero temperature | 250 | 4,096 | 1 in 64 rewired | 256 | 592 (527 to 648) | 0 of 5 | 0 of 5 | 0.804 | 0.919 | 0.891 | 99.3% |  |  |
| the law's own moves | zero temperature | 250 | 4,096 | 1 in 16 rewired | 1,024 | 4,022 (3,932 to 4,236) | 0 of 5 | 0 of 5 | 0.230 | 0.688 | 0.592 | 99.3% |  |  |
| the law's own moves | zero temperature | 250 | 4,096 | 1 in 4 rewired | 4,096 | 13,573 (13,528 to 13,643) | 0 of 5 | 0 of 5 | -1.766 | 0.374 | 0.286 | 99.2% |  |  |
| the law's own moves | zero temperature | 250 | 4,096 | every edge rewired | 16,384 | 16,370 (16,361 to 16,374) | 0 of 5 | 0 of 5 | -5.016 | 0.304 | 0.232 | 99.0% |  |  |
| the local walk | beta 1 | 250 | 4,096 | from empty | 8,192 | 16,800 (16,796 to 16,825) | 0 of 5 | 0 of 5 | -20.000 | 0.149 | 0.309 | 78.8% |  |  |
| the local walk | beta 1 | 250 | 4,096 | the torus whole | 0 | 8,864 (8,529 to 9,057) | 0 of 5 | 0 of 5 | 1.000 | 0.779 | 0.746 | 97.1% |  |  |
| the local walk | beta 1 | 250 | 4,096 | 1 in 256 rewired | 64 | 9,395 (9,293 to 9,695) | 0 of 5 | 0 of 5 | 0.951 | 0.743 | 0.727 | 95.0% |  |  |
| the local walk | beta 1 | 250 | 4,096 | 1 in 64 rewired | 256 | 11,225 (10,891 to 11,479) | 0 of 5 | 0 of 5 | 0.804 | 0.664 | 0.677 | 92.6% |  |  |
| the local walk | beta 1 | 250 | 4,096 | 1 in 16 rewired | 1,024 | 13,516 (13,369 to 13,651) | 0 of 5 | 0 of 5 | 0.230 | 0.502 | 0.536 | 88.7% |  |  |
| the local walk | beta 1 | 250 | 4,096 | 1 in 4 rewired | 4,096 | 16,438 (16,346 to 16,466) | 0 of 5 | 0 of 5 | -1.766 | 0.115 | 0.323 | 78.0% |  |  |
| the local walk | beta 1 | 250 | 4,096 | every edge rewired | 16,384 | 16,713 (16,675 to 16,733) | 0 of 5 | 0 of 5 | -5.016 | -0.336 | 0.261 | 73.0% |  |  |
| the local walk | beta 4 | 250 | 4,096 | from empty | 8,192 | 16,398 (16,390 to 16,404) | 0 of 5 | 0 of 5 | -20.000 | 0.298 | 0.230 | 98.3% |  |  |
| the local walk | beta 4 | 250 | 4,096 | the torus whole | 0 | 0 (0 to 0) | 5 of 5 | 5 of 5 | 1.000 | 1.000 | 1.000 | 100.0% |  |  |
| the local walk | beta 4 | 250 | 4,096 | 1 in 256 rewired | 64 | 289 (270 to 308) | 0 of 5 | 0 of 5 | 0.951 | 0.964 | 0.989 | 97.7% |  |  |
| the local walk | beta 4 | 250 | 4,096 | 1 in 64 rewired | 256 | 1,317 (1,316 to 1,454) | 0 of 5 | 0 of 5 | 0.804 | 0.890 | 0.942 | 94.5% |  |  |
| the local walk | beta 4 | 250 | 4,096 | 1 in 16 rewired | 1,024 | 6,125 (5,990 to 6,277) | 0 of 5 | 0 of 5 | 0.230 | 0.716 | 0.760 | 91.4% |  |  |
| the local walk | beta 4 | 250 | 4,096 | 1 in 4 rewired | 4,096 | 14,373 (14,166 to 14,416) | 0 of 5 | 0 of 5 | -1.766 | 0.321 | 0.410 | 89.2% |  |  |
| the local walk | beta 4 | 250 | 4,096 | every edge rewired | 16,384 | 16,481 (16,442 to 16,484) | 0 of 5 | 0 of 5 | -5.016 | -0.168 | 0.289 | 85.3% |  |  |
| the local walk | beta 8 | 250 | 4,096 | from empty | 8,192 | 16,391 (16,382 to 16,407) | 0 of 5 | 0 of 5 | -20.000 | 0.291 | 0.225 | 98.5% |  |  |
| the local walk | beta 8 | 250 | 4,096 | the torus whole | 0 | 0 (0 to 0) | 5 of 5 | 5 of 5 | 1.000 | 1.000 | 1.000 | 100.0% |  |  |
| the local walk | beta 8 | 250 | 4,096 | 1 in 256 rewired | 64 | 298 (258 to 310) | 0 of 5 | 0 of 5 | 0.951 | 0.966 | 0.989 | 97.9% |  |  |
| the local walk | beta 8 | 250 | 4,096 | 1 in 64 rewired | 256 | 1,322 (1,179 to 1,335) | 0 of 5 | 0 of 5 | 0.804 | 0.889 | 0.941 | 94.5% |  |  |
| the local walk | beta 8 | 250 | 4,096 | 1 in 16 rewired | 1,024 | 5,997 (5,732 to 6,216) | 0 of 5 | 0 of 5 | 0.230 | 0.713 | 0.766 | 91.2% |  |  |
| the local walk | beta 8 | 250 | 4,096 | 1 in 4 rewired | 4,096 | 14,348 (14,262 to 14,406) | 0 of 5 | 0 of 5 | -1.766 | 0.321 | 0.410 | 88.9% |  |  |
| the local walk | beta 8 | 250 | 4,096 | every edge rewired | 16,384 | 16,489 (16,433 to 16,507) | 0 of 5 | 0 of 5 | -5.016 | -0.174 | 0.296 | 84.6% |  |  |
| the local walk | zero temperature | 250 | 4,096 | from empty | 8,192 | 16,368 (16,360 to 16,377) | 0 of 5 | 0 of 5 | -20.000 | 0.304 | 0.231 | 99.0% |  |  |
| the local walk | zero temperature | 250 | 4,096 | the torus whole | 0 | 0 (0 to 0) | 5 of 5 | 5 of 5 | 1.000 | 1.000 | 1.000 | 100.0% |  |  |
| the local walk | zero temperature | 250 | 4,096 | 1 in 256 rewired | 64 | 289 (234 to 323) | 0 of 5 | 0 of 5 | 0.951 | 0.967 | 0.991 | 97.8% |  |  |
| the local walk | zero temperature | 250 | 4,096 | 1 in 64 rewired | 256 | 1,202 (1,075 to 1,246) | 0 of 5 | 0 of 5 | 0.804 | 0.889 | 0.946 | 94.0% |  |  |
| the local walk | zero temperature | 250 | 4,096 | 1 in 16 rewired | 1,024 | 5,899 (5,792 to 6,092) | 0 of 5 | 0 of 5 | 0.230 | 0.713 | 0.769 | 91.2% |  |  |
| the local walk | zero temperature | 250 | 4,096 | 1 in 4 rewired | 4,096 | 14,477 (14,184 to 14,505) | 0 of 5 | 0 of 5 | -1.766 | 0.319 | 0.406 | 89.1% |  |  |
| the local walk | zero temperature | 250 | 4,096 | every edge rewired | 16,384 | 16,475 (16,452 to 16,490) | 0 of 5 | 0 of 5 | -5.016 | -0.172 | 0.297 | 85.3% |  |  |

## Ten times the sweeps

| moved by | temperature | sweeps | N | start | edges differing, start | at the end: median (least to most) | seeds edge for edge | seeds at the torus's energy | share of the torus's energy, start | at the end | squares a node | nodes of degree 4 | d_s (plain) | half-volume radius (plain) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| the law's own moves | beta 2 | 2,500 | 1,024 | from empty | 2,048 | 4,079 (4,077 to 4,089) | 0 of 5 | 0 of 5 | -20.000 | 0.746 | 0.664 | 98.6% |  |  |
| the law's own moves | beta 2 | 2,500 | 1,024 | the torus whole | 0 | 0 (0 to 4) | 3 of 5 | 3 of 5 | 1.000 | 1.000 | 1.000 | 100.0% |  |  |
| the law's own moves | beta 2 | 2,500 | 1,024 | 1 in 256 rewired | 16 | 40 (27 to 49) | 0 of 5 | 0 of 5 | 0.951 | 0.979 | 0.980 | 99.4% |  |  |
| the law's own moves | beta 2 | 2,500 | 1,024 | 1 in 64 rewired | 64 | 265 (207 to 300) | 0 of 5 | 0 of 5 | 0.803 | 0.921 | 0.912 | 98.6% |  |  |
| the law's own moves | beta 2 | 2,500 | 1,024 | 1 in 16 rewired | 256 | 2,069 (2,040 to 2,126) | 0 of 5 | 0 of 5 | 0.217 | 0.768 | 0.706 | 97.7% |  |  |
| the law's own moves | beta 2 | 2,500 | 1,024 | 1 in 4 rewired | 1,024 | 3,836 (3,815 to 3,853) | 0 of 5 | 0 of 5 | -1.596 | 0.747 | 0.670 | 98.4% |  |  |
| the law's own moves | beta 2 | 2,500 | 1,024 | every edge rewired | 4,096 | 4,095 (4,094 to 4,100) | 0 of 5 | 0 of 5 | -4.675 | 0.743 | 0.664 | 98.2% |  |  |
| the law's own moves | beta 2 | 2,500 | 4,096 | from empty | 8,192 | 16,395 (16,382 to 16,404) | 0 of 5 | 0 of 5 | -20.000 | 0.640 | 0.535 | 99.1% |  |  |
| the law's own moves | beta 2 | 2,500 | 4,096 | the torus whole | 0 | 0 (0 to 1) | 4 of 5 | 4 of 5 | 1.000 | 1.000 | 1.000 | 100.0% |  |  |
| the law's own moves | beta 2 | 2,500 | 4,096 | 1 in 256 rewired | 64 | 92 (82 to 104) | 0 of 5 | 0 of 5 | 0.951 | 0.982 | 0.981 | 99.4% |  |  |
| the law's own moves | beta 2 | 2,500 | 4,096 | 1 in 64 rewired | 256 | 635 (626 to 681) | 0 of 5 | 0 of 5 | 0.804 | 0.928 | 0.912 | 98.8% |  |  |
| the law's own moves | beta 2 | 2,500 | 4,096 | 1 in 16 rewired | 1,024 | 5,863 (5,551 to 6,088) | 0 of 5 | 0 of 5 | 0.230 | 0.727 | 0.645 | 98.2% |  |  |
| the law's own moves | beta 2 | 2,500 | 4,096 | 1 in 4 rewired | 4,096 | 14,976 (14,856 to 15,082) | 0 of 5 | 0 of 5 | -1.766 | 0.646 | 0.547 | 98.8% |  |  |
| the law's own moves | beta 2 | 2,500 | 4,096 | every edge rewired | 16,384 | 16,380 (16,375 to 16,397) | 0 of 5 | 0 of 5 | -5.016 | 0.638 | 0.537 | 99.0% |  |  |
| the local walk | beta 2 | 2,500 | 1,024 | from empty | 2,048 | 4,079 (4,077 to 4,089) | 0 of 5 | 0 of 5 | -20.000 | 0.746 | 0.664 | 98.6% |  |  |
| the local walk | beta 2 | 2,500 | 1,024 | the torus whole | 0 | 428 (404 to 514) | 0 of 5 | 2 of 5 | 1.000 | 0.999 | 0.998 | 100.0% |  |  |
| the local walk | beta 2 | 2,500 | 1,024 | 1 in 256 rewired | 16 | 580 (561 to 670) | 0 of 5 | 0 of 5 | 0.951 | 0.969 | 0.982 | 98.4% |  |  |
| the local walk | beta 2 | 2,500 | 1,024 | 1 in 64 rewired | 64 | 1,322 (1,195 to 1,388) | 0 of 5 | 0 of 5 | 0.803 | 0.888 | 0.906 | 96.1% |  |  |
| the local walk | beta 2 | 2,500 | 1,024 | 1 in 16 rewired | 256 | 2,712 (2,484 to 2,730) | 0 of 5 | 0 of 5 | 0.217 | 0.751 | 0.734 | 95.9% |  |  |
| the local walk | beta 2 | 2,500 | 1,024 | 1 in 4 rewired | 1,024 | 3,774 (3,759 to 3,792) | 0 of 5 | 0 of 5 | -1.596 | 0.673 | 0.641 | 95.2% |  |  |
| the local walk | beta 2 | 2,500 | 1,024 | every edge rewired | 4,096 | 4,063 (4,058 to 4,075) | 0 of 5 | 0 of 5 | -4.675 | 0.298 | 0.630 | 94.3% |  |  |
| the local walk | beta 2 | 2,500 | 4,096 | from empty | 8,192 | 16,395 (16,382 to 16,404) | 0 of 5 | 0 of 5 | -20.000 | 0.640 | 0.535 | 99.1% |  |  |
| the local walk | beta 2 | 2,500 | 4,096 | the torus whole | 0 | 1,894 (1,646 to 2,116) | 0 of 5 | 0 of 5 | 1.000 | 0.998 | 0.997 | 100.0% |  |  |
| the local walk | beta 2 | 2,500 | 4,096 | 1 in 256 rewired | 64 | 2,410 (2,384 to 2,789) | 0 of 5 | 0 of 5 | 0.951 | 0.967 | 0.979 | 98.3% |  |  |
| the local walk | beta 2 | 2,500 | 4,096 | 1 in 64 rewired | 256 | 5,015 (4,662 to 5,164) | 0 of 5 | 0 of 5 | 0.804 | 0.892 | 0.903 | 96.4% |  |  |
| the local walk | beta 2 | 2,500 | 4,096 | 1 in 16 rewired | 1,024 | 10,223 (10,098 to 10,291) | 0 of 5 | 0 of 5 | 0.230 | 0.738 | 0.715 | 95.3% |  |  |
| the local walk | beta 2 | 2,500 | 4,096 | 1 in 4 rewired | 4,096 | 15,109 (15,070 to 15,173) | 0 of 5 | 0 of 5 | -1.766 | 0.568 | 0.551 | 95.0% |  |  |
| the local walk | beta 2 | 2,500 | 4,096 | every edge rewired | 16,384 | 16,296 (16,282 to 16,329) | 0 of 5 | 0 of 5 | -5.016 | 0.208 | 0.521 | 93.2% |  |  |

## How to read the columns

The edges that differ count the torus's edges that are missing and the edges that are not the torus's, by label, so a torus whose labels have moved differs though it is a torus: the walk does that to the whole torus at beta 2, and the energy, the squares, the degrees and the probes say it is one still. The torus's energy is the law's lowest, 4 below zero a node; a chain at it holds a square a node and every node at degree 4, and 923's check stands: several small tori reach that energy too, so the probes are what say one lattice. The probes read the first seed's end graphs of the ladder.

What follows, as the criterion committed it: holding: the lattice law keeps a torus it is given whole and mends none it is not, at any temperature, by either way of moving; the build's reading says so with the numbers, and the edges that differ after a damage of 1 in 256 is offered to the operator as a way to tell a law that mends a lattice from one that only keeps it, for the keepers the dex parks. A prediction failing: it is named with its numbers and no band is moved; if D3 or D4 fails because a damage is mended, the largest damage mended is the finding, by size, way and temperature.
