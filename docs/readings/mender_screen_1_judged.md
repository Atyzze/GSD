# The parked keepers, tested for mending

Read by `tools/mender_screen.py judge` from `mender_screen_1_runs.json` against `graph_scale_dynamics/resources/readings/mender_screen_criterion.json` (committed 2026-12-02T03:04:57Z, before any run of its seeds).

**Every prediction holds.** Of 175 pairs of a law and a lattice it keeps (150 laws), 0 mend.

| | prediction | |
|---|---|---|
| M1 | the control does not mend: P1 from the square lattice is classed neither mends nor clears, as 924 read it | **holds** |
| M2 | an edge taken out comes back only by lottery where the lattice has no triangle: over the pairs on the square, cubic, bcc and tesseract lattices where anything moved, the median share of the edges taken out that are back is at most 0.2 | **holds** |
| M3 | and more often where it has: the same median over the pairs on the triangular and fcc lattices is above that of the lattices without triangles, the local move being able to put back an edge between two neighbours of a node | **holds** |
| M4 | no parked keeper mends its lattice | **holds** |

## What each keeper does with its lattice damaged

Each law started at the lattice it keeps, whole and with 1 in 256 of its edges taken out and as many put between random pairs, at N=4,096, 250 sweeps, 3 seeds; the word is given on the medians.

| lattice | pairs | mends | clears | eases | frozen | spreads | collapses | loses |
|---|---|---|---|---|---|---|---|---|
| square | 15 | 0 | 0 | 1 | 0 | 14 | 0 | 0 |
| triangular | 78 | 0 | 0 | 1 | 0 | 20 | 57 | 0 |
| cubic | 4 | 0 | 0 | 0 | 0 | 4 | 0 | 0 |
| bcc | 58 | 0 | 3 | 9 | 0 | 30 | 16 | 0 |
| fcc | 11 | 0 | 0 | 0 | 0 | 7 | 4 | 0 |
| tesseract | 9 | 0 | 0 | 0 | 0 | 9 | 0 | 0 |
| all | 175 | 0 | 3 | 11 | 0 | 84 | 77 | 0 |

* **mends**: the edges put in are gone, the edges taken out are back, and it made no others.
* **clears**: the edges put in are gone and it made no others; the edges taken out are not back.
* **eases**: it ends nearer the lattice than the damage put it, and not clear of it.
* **frozen**: nothing moved: the whole lattice untouched, the damage as it was put.
* **spreads**: it ends farther from the lattice than the damage put it.
* **collapses**: the damage took more than half of the lattice with it.
* **loses**: the whole lattice is not kept edge for edge at this length, damaged or not.

Of the edges taken out, the median share back at the end: 0.0% on the lattices without triangles (square, cubic, bcc, tesseract), 2.1% on those with (triangular, fcc), over the pairs where anything moved.

On the first seed the probes read the damaged start's end as they read the whole start's end (half-volume radius at least 0.9 of it, d_s within 0.1, the same largest component) on 15 of 175 pairs.

Every run is called as a survey's job is, under its cap of mean degree and its budget of work for a seed. Of 528 runs, the damaged start ended at the cap in 6 and the whole start in 0; the budget stopped 0, of which 0 before the damaged start began, which are not read.

## The ten that end nearest their lattice

By the edges in which the damaged start's end differs from the lattice, beyond those of the whole start's end, as a multiple of the edges the damage changed: below 1 it ends nearer than it was put.

| law | lattice | word | apart, of the damage put |
|---|---|---|---|
| S178-C15-G2194 | bcc | clears | 0.55 |
| S178-C11-934e7e6a | bcc | clears | 0.59 |
| S181-C5-94ec1d35 | bcc | clears | 0.59 |
| S182-C5-1031f804 | bcc | eases | 0.64 |
| S181-C6-G349 | triangular | eases | 0.74 |
| S178-C11-G412 | bcc | eases | 0.76 |
| S178-C11-G415 | bcc | eases | 0.78 |
| S178-C15-G2830 | bcc | eases | 0.83 |
| S179-C12-G7 | bcc | eases | 0.90 |
| S179-C12-G46 | square | eases | 0.92 |

## Every pair

| law | its class in the dex | lattice | word | whole: lattice edges kept | whole: others | damaged: lattice edges kept | damaged: others | put in, still there | taken out, back (present in the whole start's end) | apart, of the damage put | d_s, whole to damaged | half-volume radius, whole to damaged | read as the whole | seeds whose damaged start ended at the cap |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| P1 (the control) | the control | square | spreads | 100.0% | 0.0% | 99.6% | 0.8% | 6.2% | 3.1% (100.0%) | 1.54 | 2.01 to 2.46 | 32.0 to 17.0 | no |  |
| S178-C11-934e7e6a | keeps bcc | bcc | clears | 100.0% | 0.0% | 99.6% | 0.0% | 0.0% | 1.6% (100.0%) | 0.59 | 3.01 to 3.00 | 10.0 to 10.0 | yes |  |
| S178-C15-G2194 | keeps bcc | bcc | clears | 100.0% | 0.0% | 99.6% | 0.0% | 0.0% | 0.0% (100.0%) | 0.55 | 3.01 to 2.98 | 10.0 to 10.0 | yes |  |
| S181-C5-94ec1d35 | keeps bcc | bcc | clears | 100.0% | 0.0% | 99.6% | 0.0% | 0.0% | 3.1% (100.0%) | 0.59 | 3.01 to 3.00 | 10.0 to 10.0 | yes |  |
| S178-C11-G412 | keeps bcc | bcc | eases | 100.0% | 0.0% | 99.6% | 0.2% | 0.0% | 1.6% (100.0%) | 0.76 | 3.01 to 3.03 | 10.0 to 10.0 | yes |  |
| S178-C11-G415 | keeps bcc | bcc | eases | 100.0% | 0.0% | 99.6% | 0.2% | 0.0% | 1.6% (100.0%) | 0.78 | 3.01 to 3.04 | 10.0 to 10.0 | yes |  |
| S178-C11-G562 | keeps bcc | bcc | eases | 100.0% | 0.0% | 99.6% | 0.3% | 0.0% | 3.1% (100.0%) | 0.95 | 3.01 to 3.06 | 10.0 to 10.0 | no |  |
| S178-C15-G2830 | keeps bcc | bcc | eases | 100.0% | 0.0% | 99.6% | 0.2% | 0.0% | 1.6% (100.0%) | 0.83 | 3.01 to 3.04 | 10.0 to 10.0 | yes |  |
| S179-C12-G7 | keeps bcc | bcc | eases | 100.0% | 0.1% | 99.6% | 0.4% | 71.9% | 0.0% (100.0%) | 0.90 | 3.07 to 3.06 | 10.0 to 8.7 | no |  |
| S181-C5-e09d3f94 | keeps bcc | bcc | eases | 100.0% | 0.0% | 99.6% | 0.3% | 0.0% | 3.1% (100.0%) | 0.96 | 3.01 to 3.03 | 10.0 to 10.0 | yes |  |
| S181-C6-G487 | keeps bcc and tesseract | bcc | eases | 100.0% | 0.0% | 99.6% | 0.4% | 0.0% | 4.7% (100.0%) | 0.97 | 3.01 to 3.11 | 10.0 to 9.5 | no |  |
| S182-C5-0882accb | keeps bcc | bcc | eases | 100.0% | 0.0% | 99.6% | 0.4% | 78.1% | 0.0% (100.0%) | 0.96 | 3.01 to 3.12 | 10.0 to 8.5 | no |  |
| S182-C5-1031f804 | keeps bcc | bcc | eases | 100.0% | 0.0% | 99.6% | 0.1% | 0.0% | 0.0% (100.0%) | 0.64 | 3.01 to 3.08 | 10.0 to 10.0 | yes |  |
| S179-C12-G46 | keeps square, triangular, cubic and tesseract | square | eases | 99.8% | 0.2% | 99.4% | 0.4% | 15.6% | 0.0% (100.0%) | 0.92 | 1.99 to 2.09 | 31.2 to 23.8 | no |  |
| S181-C6-G349 | keeps triangular | triangular | eases | 100.0% | 0.0% | 99.8% | 0.3% | 0.0% | 64.6% (100.0%) | 0.74 | 1.99 to 2.03 | 26.0 to 26.0 | yes |  |
| S178-C11-408dbde1 | keeps bcc | bcc | spreads | 100.0% | 0.0% | 99.5% | 0.5% | 0.0% | 1.6% (100.0%) | 1.23 | 3.01 to 3.07 | 10.0 to 10.0 | yes |  |
| S178-C11-G553 | keeps bcc | bcc | spreads | 100.0% | 0.0% | 99.6% | 0.5% | 0.0% | 0.0% (100.0%) | 1.15 | 3.01 to 3.12 | 10.0 to 10.0 | no |  |
| S178-C15-G106 | keeps bcc | bcc | spreads | 89.5% | 0.0% | 89.0% | 0.6% | 60.9% | 0.0% (92.2%) | 1.43 | 3.05 to 3.13 | 10.0 to 8.9 | no |  |
| S178-C15-G1183 | keeps bcc | bcc | spreads | 100.0% | 0.0% | 94.6% | 0.3% | 67.2% | 0.0% (100.0%) | 7.28 | 3.01 to 3.07 | 10.0 to 9.1 | yes |  |
| S178-C15-G121 | keeps bcc | bcc | spreads | 89.5% | 0.0% | 88.9% | 0.6% | 60.9% | 0.0% (92.2%) | 1.50 | 3.07 to 3.16 | 10.0 to 8.9 | no |  |
| S178-C15-G1459 | keeps bcc and tesseract | bcc | spreads | 100.0% | 0.0% | 98.9% | 0.9% | 71.9% | 1.6% (100.0%) | 2.57 | 3.01 to 3.22 | 10.0 to 8.2 | no |  |
| S178-C15-G1549 | keeps bcc | bcc | spreads | 100.0% | 0.0% | 54.7% | 8.8% | 1.6% | 1.6% (100.0%) | 69.15 | 3.01 to 4.60 | 10.0 to 7.2 | no |  |
| S178-C15-G1705 | keeps bcc | bcc | spreads | 100.0% | 0.0% | 94.2% | 0.1% | 6.2% | 0.0% (100.0%) | 7.54 | 3.01 to 3.08 | 10.0 to 10.0 | no |  |
| S178-C15-G1768 | keeps bcc and tesseract | bcc | spreads | 100.0% | 0.0% | 98.9% | 0.8% | 68.8% | 3.1% (100.0%) | 2.41 | 3.01 to 3.17 | 10.0 to 8.4 | no |  |
| S178-C15-G1798 | keeps bcc and tesseract | bcc | spreads | 100.0% | 0.0% | 99.4% | 0.9% | 31.2% | 0.0% (100.0%) | 1.91 | 3.01 to 3.22 | 10.0 to 7.8 | no |  |
| S178-C15-G1936 | keeps bcc and tesseract | bcc | spreads | 100.0% | 0.0% | 99.4% | 0.9% | 31.2% | 1.6% (100.0%) | 1.92 | 3.01 to 3.26 | 10.0 to 7.8 | no |  |
| S178-C15-G25 | keeps bcc | bcc | spreads | 88.3% | 0.1% | 87.8% | 0.6% | 65.6% | 0.0% (87.5%) | 1.34 | 3.10 to 3.26 | 10.0 to 8.6 | no |  |
| S178-C15-G2884 | keeps bcc and tesseract | bcc | spreads | 100.0% | 0.0% | 98.9% | 0.9% | 70.3% | 0.0% (100.0%) | 2.44 | 3.01 to 3.17 | 10.0 to 8.0 | no |  |
| S178-C15-G34 | keeps bcc | bcc | spreads | 89.5% | 0.0% | 88.9% | 0.6% | 70.3% | 0.0% (85.9%) | 1.55 | 3.08 to 3.14 | 10.0 to 8.8 | no |  |
| S178-C15-G43 | keeps bcc | bcc | spreads | 88.3% | 0.1% | 87.6% | 0.7% | 51.6% | 0.0% (85.9%) | 1.72 | 3.09 to 3.16 | 10.0 to 8.5 | no |  |
| S178-C15-G46 | keeps bcc | bcc | spreads | 89.4% | 0.0% | 88.8% | 0.6% | 67.2% | 0.0% (85.9%) | 1.46 | 3.04 to 3.17 | 10.0 to 8.8 | no |  |
| S178-C15-G49 | keeps bcc | bcc | spreads | 89.5% | 0.0% | 88.9% | 0.5% | 71.9% | 0.0% (90.6%) | 1.38 | 3.12 to 3.19 | 10.0 to 8.7 | no |  |
| S178-C15-G658 | keeps bcc | bcc | spreads | 88.3% | 0.1% | 87.8% | 0.6% | 59.4% | 0.0% (85.9%) | 1.33 | 3.06 to 3.16 | 10.0 to 8.7 | no |  |
| S178-C15-G691 | keeps bcc | bcc | spreads | 89.5% | 0.0% | 88.9% | 0.6% | 65.6% | 0.0% (89.1%) | 1.51 | 3.07 to 3.18 | 10.0 to 8.8 | no |  |
| S178-C15-G721 | keeps bcc | bcc | spreads | 89.5% | 0.0% | 88.9% | 0.5% | 64.1% | 0.0% (87.5%) | 1.47 | 3.08 to 3.18 | 10.0 to 8.8 | no |  |
| S178-C15-G787 | keeps bcc | bcc | spreads | 89.4% | 0.0% | 88.9% | 0.6% | 62.5% | 0.0% (85.9%) | 1.24 | 3.07 to 3.17 | 10.0 to 8.8 | no |  |
| S178-C15-G79 | keeps bcc | bcc | spreads | 89.5% | 0.0% | 88.9% | 0.6% | 62.5% | 0.0% (92.2%) | 1.40 | 3.05 to 3.15 | 10.0 to 8.8 | no |  |
| S178-C15-G82 | keeps bcc | bcc | spreads | 89.5% | 0.0% | 88.9% | 0.6% | 68.8% | 0.0% (90.6%) | 1.46 | 3.09 to 3.12 | 10.0 to 8.9 | no |  |
| S179-C12-G61 | keeps bcc | bcc | spreads | 100.0% | 0.0% | 97.9% | 0.1% | 9.4% | 0.0% (100.0%) | 2.85 | 3.01 to 3.08 | 10.0 to 10.0 | no |  |
| S181-C5-93fb8559 | keeps bcc | bcc | spreads | 100.0% | 0.0% | 86.4% | 0.3% | 75.0% | 0.0% (100.0%) | 17.73 | 3.01 to 3.15 | 10.0 to 8.9 | no |  |
| S181-C5-ae9de308 | keeps square, triangular, cubic, bcc, fcc and tesseract | bcc | spreads | 100.0% | 0.0% | 98.7% | 1.2% | 75.0% | 0.0% (100.0%) | 3.26 | 3.01 to 3.22 | 10.0 to 8.2 | no |  |
| S181-C6-G415 | keeps square, triangular, cubic, bcc, fcc and tesseract | bcc | spreads | 100.0% | 0.0% | 98.7% | 1.2% | 76.6% | 0.0% (100.0%) | 3.19 | 3.01 to 3.21 | 10.0 to 8.2 | no |  |
| S181-C6-G451 | keeps bcc | bcc | spreads | 100.0% | 0.0% | 98.9% | 0.1% | 3.1% | 1.6% (100.0%) | 1.50 | 3.01 to 3.06 | 10.0 to 9.8 | yes |  |
| S181-C6-G523 | keeps bcc | bcc | spreads | 100.0% | 0.0% | 97.5% | 0.3% | 73.4% | 0.0% (100.0%) | 3.57 | 3.01 to 3.13 | 10.0 to 8.9 | no |  |
| S182-C5-e0d1f825 | keeps bcc | bcc | spreads | 100.0% | 0.0% | 92.4% | 0.2% | 46.9% | 0.0% (100.0%) | 10.02 | 3.01 to 3.17 | 10.0 to 9.0 | no |  |
| S179-C12-G4 | keeps cubic | cubic | spreads | 100.0% | 0.1% | 99.4% | 0.9% | 20.8% | 0.0% (100.0%) | 1.79 | 3.08 to 3.09 | 12.0 to 10.5 | no |  |
| S179-C12-G46 | keeps square, triangular, cubic and tesseract | cubic | spreads | 99.9% | 0.1% | 99.4% | 0.5% | 10.4% | 6.2% (100.0%) | 1.15 | 3.04 to 3.01 | 11.9 to 10.6 | no |  |
| S181-C5-ae9de308 | keeps square, triangular, cubic, bcc, fcc and tesseract | cubic | spreads | 99.9% | 0.1% | 98.6% | 1.2% | 62.5% | 0.0% (100.0%) | 3.07 | 3.04 to 3.19 | 12.0 to 9.1 | no |  |
| S181-C6-G415 | keeps square, triangular, cubic, bcc, fcc and tesseract | cubic | spreads | 99.9% | 0.1% | 98.6% | 1.2% | 64.6% | 0.0% (100.0%) | 3.14 | 3.11 to 3.18 | 12.0 to 9.5 | no |  |
| S178-C15-G1645 | keeps fcc | fcc | spreads | 100.0% | 0.0% | 97.7% | 2.5% | 0.0% | 31.2% (100.0%) | 6.12 | 3.06 to 3.07 | 8.0 to 8.0 | yes |  |
| S178-C15-G2200 | keeps triangular and fcc | fcc | spreads | 100.0% | 0.0% | 96.3% | 3.6% | 93.8% | 34.4% (100.0%) | 9.37 | 3.06 to 3.79 | 8.0 to 5.3 | no |  |
| S179-C12-G34 | keeps triangular and fcc | fcc | spreads | 100.0% | 0.0% | 98.4% | 1.6% | 90.6% | 18.8% (100.0%) | 4.02 | 3.03 to 3.29 | 8.0 to 6.6 | no |  |
| S179-C12-G58 | keeps triangular and fcc | fcc | spreads | 100.0% | 0.0% | 98.4% | 12.3% | 16.7% | 18.8% (100.0%) | 17.82 | 3.06 to 3.51 | 8.0 to 5.3 | no |  |
| S179-C12-G73 | keeps fcc | fcc | spreads | 99.9% | 0.1% | 99.2% | 1.1% | 41.7% | 4.2% (100.0%) | 2.12 | 3.06 to 3.24 | 8.0 to 6.8 | no |  |
| S181-C5-ae9de308 | keeps square, triangular, cubic, bcc, fcc and tesseract | fcc | spreads | 100.0% | 0.0% | 99.0% | 1.0% | 96.9% | 28.1% (100.0%) | 2.57 | 3.06 to 3.20 | 8.0 to 6.8 | no |  |
| S181-C6-G415 | keeps square, triangular, cubic, bcc, fcc and tesseract | fcc | spreads | 100.0% | 0.0% | 78.8% | 4.5% | 86.5% | 17.7% (100.0%) | 32.90 | 3.06 to 3.50 | 8.0 to 6.0 | no |  |
| S178-C11-G112 | keeps square | square | spreads | 100.0% | 0.0% | 99.5% | 0.8% | 9.4% | 0.0% (100.0%) | 1.56 | 2.01 to 2.46 | 32.0 to 17.3 | no |  |
| S178-C11-G115 | keeps square | square | spreads | 100.0% | 0.0% | 99.5% | 0.8% | 15.6% | 0.0% (100.0%) | 1.59 | 2.01 to 2.45 | 32.0 to 17.0 | no |  |
| S178-C11-G130 | keeps square | square | spreads | 100.0% | 0.0% | 99.5% | 0.8% | 9.4% | 9.4% (100.0%) | 1.66 | 2.01 to 2.57 | 32.0 to 16.9 | no |  |
| S178-C11-G133 | keeps square | square | spreads | 100.0% | 0.0% | 99.6% | 0.7% | 6.2% | 3.1% (100.0%) | 1.50 | 2.01 to 2.48 | 32.0 to 17.5 | no |  |
| S178-C11-G139 | keeps square | square | spreads | 100.0% | 0.0% | 99.5% | 0.8% | 9.4% | 0.0% (100.0%) | 1.65 | 2.01 to 2.42 | 32.0 to 17.7 | no |  |
| S178-C11-G145 | keeps square | square | spreads | 100.0% | 0.0% | 99.6% | 0.8% | 3.1% | 0.0% (100.0%) | 1.52 | 2.01 to 2.43 | 32.0 to 17.4 | no |  |
| S178-C11-e3d10515 | keeps square | square | spreads | 100.0% | 0.0% | 99.6% | 0.7% | 9.4% | 3.1% (100.0%) | 1.46 | 2.01 to 2.53 | 32.0 to 16.7 | no |  |
| S178-C15-G2017 | keeps square | square | spreads | 100.0% | 0.0% | 99.5% | 0.8% | 6.2% | 0.0% (100.0%) | 1.57 | 2.01 to 2.46 | 32.0 to 16.9 | no |  |
| S178-C15-G67 | keeps square | square | spreads | 100.0% | 0.0% | 99.6% | 0.8% | 6.2% | 3.1% (100.0%) | 1.54 | 2.01 to 2.46 | 32.0 to 17.0 | no |  |
| S179-C12-G109 | keeps square | square | spreads | 100.0% | 0.0% | 98.9% | 0.9% | 75.0% | 0.0% (100.0%) | 2.51 | 2.02 to 2.49 | 32.0 to 17.4 | no |  |
| S179-C12-G130 | keeps square | square | spreads | 99.9% | 0.1% | 99.4% | 0.9% | 6.2% | 0.0% (100.0%) | 1.79 | 1.97 to 2.23 | 32.0 to 22.1 | no |  |
| S181-C5-291cbce9 | keeps square | square | spreads | 100.0% | 0.0% | 99.6% | 0.8% | 9.4% | 0.0% (100.0%) | 1.55 | 2.01 to 2.47 | 32.0 to 17.0 | no |  |
| S181-C5-ae9de308 | keeps square, triangular, cubic, bcc, fcc and tesseract | square | spreads | 99.7% | 0.3% | 98.4% | 1.3% | 56.2% | 0.0% (100.0%) | 3.06 | 1.98 to 2.50 | 31.4 to 17.0 | no |  |
| S181-C6-G415 | keeps square, triangular, cubic, bcc, fcc and tesseract | square | spreads | 99.8% | 0.2% | 98.5% | 1.2% | 59.4% | 0.0% (100.0%) | 3.03 | 2.02 to 2.44 | 32.0 to 17.9 | no |  |
| S178-C15-G1459 | keeps bcc and tesseract | tesseract | spreads | 99.5% | 0.5% | 98.3% | 1.5% | 68.8% | 0.0% (100.0%) | 2.78 | 4.14 to 4.20 | 8.0 to 7.0 | no |  |
| S178-C15-G1768 | keeps bcc and tesseract | tesseract | spreads | 99.5% | 0.5% | 98.4% | 1.4% | 56.2% | 0.0% (100.0%) | 2.69 | 4.01 to 4.16 | 8.0 to 7.0 | no |  |
| S178-C15-G1798 | keeps bcc and tesseract | tesseract | spreads | 99.7% | 0.3% | 99.1% | 1.2% | 23.4% | 0.0% (100.0%) | 1.98 | 4.14 to 4.28 | 8.0 to 6.8 | no |  |
| S178-C15-G1936 | keeps bcc and tesseract | tesseract | spreads | 99.7% | 0.3% | 99.0% | 1.3% | 29.7% | 0.0% (100.0%) | 2.19 | 4.06 to 4.30 | 8.0 to 7.0 | no |  |
| S178-C15-G2884 | keeps bcc and tesseract | tesseract | spreads | 99.5% | 0.5% | 98.5% | 1.3% | 60.9% | 0.0% (100.0%) | 2.37 | 4.14 to 4.24 | 8.0 to 7.0 | no |  |
| S179-C12-G46 | keeps square, triangular, cubic and tesseract | tesseract | spreads | 100.0% | 0.0% | 99.4% | 0.6% | 6.2% | 1.6% (100.0%) | 1.45 | 4.07 to 4.15 | 8.0 to 7.4 | yes |  |
| S181-C5-ae9de308 | keeps square, triangular, cubic, bcc, fcc and tesseract | tesseract | spreads | 99.9% | 0.1% | 98.5% | 1.3% | 81.2% | 0.0% (100.0%) | 3.35 | 4.04 to 4.16 | 8.0 to 7.0 | no |  |
| S181-C6-G415 | keeps square, triangular, cubic, bcc, fcc and tesseract | tesseract | spreads | 99.9% | 0.1% | 98.6% | 1.2% | 71.9% | 0.0% (100.0%) | 3.05 | 4.07 to 4.27 | 8.0 to 7.0 | no |  |
| S181-C6-G487 | keeps bcc and tesseract | tesseract | spreads | 99.7% | 0.3% | 99.2% | 0.7% | 14.1% | 0.0% (100.0%) | 1.18 | 4.09 to 4.13 | 8.0 to 7.2 | yes |  |
| S178-C11-G7 | keeps triangular | triangular | spreads | 100.0% | 0.0% | 79.8% | 20.4% | 2.1% | 6.2% (100.0%) | 51.97 | 1.99 to 3.90 | 26.0 to 5.4 | no |  |
| S178-C15-G1057 | keeps triangular | triangular | spreads | 100.0% | 0.0% | 50.6% | 49.8% | 0.0% | 2.1% (100.0%) | 126.94 | 1.99 to 5.35 | 26.0 to 5.1 | no |  |
| S178-C15-G1102 | keeps triangular | triangular | spreads | 100.0% | 0.0% | 88.6% | 11.9% | 0.0% | 10.4% (100.0%) | 29.76 | 1.99 to 3.10 | 26.0 to 7.9 | no |  |
| S178-C15-G1282 | keeps triangular | triangular | spreads | 100.0% | 0.0% | 57.1% | 43.2% | 0.0% | 0.0% (100.0%) | 110.21 | 1.99 to 3.26 | 26.0 to 5.9 | no |  |
| S178-C15-G1423 | keeps triangular | triangular | spreads | 100.0% | 0.0% | 50.0% | 50.3% | 0.0% | 10.4% (100.0%) | 128.35 | 1.99 to 3.16 | 26.0 to 6.1 | no |  |
| S178-C15-G1513 | keeps triangular | triangular | spreads | 100.0% | 0.0% | 94.2% | 6.2% | 4.2% | 27.1% (100.0%) | 15.32 | 1.99 to 3.10 | 26.0 to 8.2 | no |  |
| S178-C15-G1600 | keeps triangular | triangular | spreads | 100.0% | 0.0% | 51.4% | 48.9% | 0.0% | 8.3% (100.0%) | 124.86 | 1.99 to 3.19 | 26.0 to 7.2 | no |  |
| S178-C15-G1651 | keeps triangular | triangular | spreads | 100.0% | 0.0% | 66.0% | 34.5% | 0.0% | 4.2% (100.0%) | 87.73 | 1.99 to 3.66 | 26.0 to 5.5 | no |  |
| S178-C15-G1699 | keeps triangular | triangular | spreads | 100.0% | 0.0% | 92.2% | 8.3% | 2.1% | 8.3% (100.0%) | 20.58 | 1.99 to 3.21 | 26.0 to 7.8 | no |  |
| S178-C15-G2200 | keeps triangular and fcc | triangular | spreads | 100.0% | 0.0% | 96.6% | 3.2% | 93.8% | 68.8% (100.0%) | 8.41 | 1.99 to 3.10 | 26.0 to 9.5 | no |  |
| S178-C15-G2725 | keeps triangular | triangular | spreads | 99.9% | 0.1% | 98.2% | 168.5% | 97.9% | 47.9% (100.0%) | 217.81 | 2.01 to 2.28 | 26.0 to 7.4 | no | 3 |
| S178-C15-G2776 | keeps triangular | triangular | spreads | 100.0% | 0.0% | 79.8% | 20.6% | 0.0% | 10.4% (100.0%) | 52.20 | 1.99 to 4.42 | 26.0 to 5.1 | no |  |
| S178-C15-G2785 | keeps triangular | triangular | spreads | 100.0% | 0.0% | 92.2% | 8.3% | 2.1% | 12.5% (100.0%) | 20.59 | 1.99 to 3.14 | 26.0 to 7.8 | no |  |
| S178-C15-G823 | keeps triangular | triangular | spreads | 100.0% | 0.0% | 56.2% | 44.1% | 0.0% | 8.3% (100.0%) | 112.54 | 1.99 to refused | 26.0 to 5.0 | no |  |
| S179-C12-G34 | keeps triangular and fcc | triangular | spreads | 99.9% | 0.1% | 99.0% | 0.9% | 62.5% | 62.5% (100.0%) | 2.04 | 2.03 to 2.37 | 26.0 to 14.8 | no |  |
| S179-C12-G46 | keeps square, triangular, cubic and tesseract | triangular | spreads | 99.8% | 0.2% | 98.8% | 167.9% | 68.8% | 52.1% (100.0%) | 215.96 | 2.00 to 3.89 | 25.9 to 4.6 | no | 3 |
| S179-C12-G58 | keeps triangular and fcc | triangular | spreads | 100.0% | 0.0% | 96.6% | 88.4% | 6.2% | 39.6% (100.0%) | 117.56 | 1.99 to 4.71 | 26.0 to 5.0 | no |  |
| S181-C5-0d00f5d1 | keeps triangular | triangular | spreads | 100.0% | 0.0% | 85.4% | 5.5% | 27.1% | 35.4% (100.0%) | 25.79 | 1.99 to 2.29 | 26.0 to 20.0 | no |  |
| S181-C5-ae9de308 | keeps square, triangular, cubic, bcc, fcc and tesseract | triangular | spreads | 99.4% | 0.6% | 98.6% | 1.3% | 93.8% | 79.2% (100.0%) | 1.97 | 1.97 to 2.50 | 25.5 to 13.7 | no |  |
| S181-C6-G415 | keeps square, triangular, cubic, bcc, fcc and tesseract | triangular | spreads | 99.7% | 0.3% | 98.6% | 1.2% | 89.6% | 70.8% (100.0%) | 2.50 | 2.01 to 2.51 | 26.0 to 13.0 | no |  |
| S178-C11-G406 | keeps bcc | bcc | collapses | 100.0% | 0.0% | 5.7% | 0.5% | 0.0% | 0.0% (100.0%) | 121.31 | 3.01 to refused | 10.0 to 1.7 | no |  |
| S178-C11-G409 | keeps bcc | bcc | collapses | 100.0% | 0.0% | 6.8% | 0.4% | 0.0% | 0.0% (100.0%) | 119.80 | 3.01 to refused | 10.0 to 2.5 | no |  |
| S178-C11-G541 | keeps bcc and fcc | bcc | collapses | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% (100.0%) | 128.00 | 3.01 to refused | 10.0 to 0.0 | no |  |
| S178-C11-G544 | keeps bcc and fcc | bcc | collapses | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% (100.0%) | 128.00 | 3.01 to refused | 10.0 to 0.0 | no |  |
| S178-C15-G1129 | keeps bcc | bcc | collapses | 100.0% | 0.0% | 0.7% | 11.5% | 0.0% | 0.0% (100.0%) | 141.77 | 3.01 to refused | 10.0 to 2.1 | no |  |
| S178-C15-G1405 | keeps bcc | bcc | collapses | 100.0% | 0.0% | 46.9% | 1.3% | 0.0% | 0.0% (100.0%) | 69.59 | 3.01 to 1.62 | 10.0 to 28.9 | no |  |
| S178-C15-G1504 | keeps bcc | bcc | collapses | 100.0% | 0.0% | 21.6% | 0.3% | 0.0% | 0.0% (100.0%) | 100.81 | 3.01 to refused | 10.0 to 3.0 | no |  |
| S178-C15-G1528 | keeps bcc | bcc | collapses | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% (100.0%) | 128.00 | 3.01 to refused | 10.0 to 0.0 | no |  |
| S178-C15-G1942 | keeps bcc | bcc | collapses | 100.0% | 0.0% | 0.0% | 12.3% | 0.0% | 0.0% (100.0%) | 143.74 | 3.01 to refused | 10.0 to 1.0 | no |  |
| S178-C15-G1954 | keeps bcc | bcc | collapses | 100.0% | 0.0% | 0.0% | 12.1% | 0.0% | 0.0% (100.0%) | 143.45 | 3.01 to refused | 10.0 to 0.0 | no |  |
| S178-C15-G2212 | keeps bcc | bcc | collapses | 100.0% | 0.0% | 0.1% | 0.0% | 0.0% | 0.0% (100.0%) | 127.92 | 3.01 to refused | 10.0 to 0.0 | no |  |
| S178-C15-G2293 | keeps bcc | bcc | collapses | 100.0% | 0.0% | 3.0% | 0.5% | 0.0% | 0.0% (100.0%) | 124.81 | 3.01 to refused | 10.0 to 2.0 | no |  |
| S178-C15-G2629 | keeps bcc | bcc | collapses | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% (100.0%) | 128.00 | 3.01 to refused | 10.0 to 0.0 | no |  |
| S178-C15-G2707 | keeps bcc | bcc | collapses | 100.0% | 0.0% | 0.0% | 11.8% | 0.0% | 0.0% (100.0%) | 143.05 | 3.01 to refused | 10.0 to 0.0 | no |  |
| S181-C6-G127 | keeps bcc and fcc | bcc | collapses | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% (100.0%) | 128.00 | 3.01 to refused | 10.0 to 0.0 | no |  |
| S181-C6-G97 | keeps bcc | bcc | collapses | 100.0% | 0.0% | 35.1% | 0.5% | 0.0% | 0.0% (100.0%) | 83.71 | 3.01 to refused | 10.0 to 4.5 | no |  |
| S178-C11-G541 | keeps bcc and fcc | fcc | collapses | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% (100.0%) | 128.00 | 3.06 to refused | 8.0 to 0.0 | no |  |
| S178-C11-G544 | keeps bcc and fcc | fcc | collapses | 100.0% | 0.0% | 0.1% | 0.1% | 0.0% | 0.0% (100.0%) | 128.01 | 3.06 to refused | 8.0 to 1.0 | no |  |
| S178-C15-G1453 | keeps fcc | fcc | collapses | 100.0% | 0.0% | 0.4% | 35.3% | 0.0% | 0.0% (100.0%) | 172.65 | 3.06 to refused | 8.0 to 6.4 | no |  |
| S181-C6-G127 | keeps bcc and fcc | fcc | collapses | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% (100.0%) | 128.00 | 3.06 to refused | 8.0 to 0.0 | no |  |
| S178-C11-5e555264 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 0.1% | 100.0% | 0.0% | 0.0% (100.0%) | 255.78 | 1.99 to refused | 26.0 to 5.0 | no |  |
| S178-C11-8c43119d | keeps triangular | triangular | collapses | 100.0% | 0.0% | 0.2% | 99.8% | 0.0% | 0.0% (100.0%) | 255.46 | 1.99 to refused | 26.0 to 5.0 | no |  |
| S178-C11-G1 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 36.7% | 63.4% | 0.0% | 2.1% (100.0%) | 162.14 | 1.99 to 5.25 | 26.0 to 5.0 | no |  |
| S178-C11-G10 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 8.3% | 91.9% | 0.0% | 0.0% (100.0%) | 234.96 | 1.99 to refused | 26.0 to 5.0 | no |  |
| S178-C11-G13 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 6.2% | 94.0% | 0.0% | 0.0% (100.0%) | 240.45 | 1.99 to refused | 26.0 to 5.0 | no |  |
| S178-C11-G16 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 0.1% | 99.9% | 0.0% | 0.0% (100.0%) | 255.65 | 1.99 to refused | 26.0 to 5.0 | no |  |
| S178-C11-G349 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 0.1% | 42.4% | 0.0% | 0.0% (100.0%) | 182.23 | 1.99 to 2.40 | 26.0 to 10.5 | no |  |
| S178-C11-G4 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 0.1% | 99.8% | 0.0% | 0.0% (100.0%) | 255.64 | 1.99 to refused | 26.0 to 5.0 | no |  |
| S178-C15-G1009 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 0.0% | 0.1% | 0.0% | 0.0% (100.0%) | 128.18 | 1.99 to refused | 26.0 to 0.0 | no |  |
| S178-C15-G1045 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 46.9% | 53.4% | 0.0% | 4.2% (100.0%) | 136.26 | 1.99 to 3.57 | 26.0 to 5.7 | no |  |
| S178-C15-G1117 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% (100.0%) | 128.00 | 1.99 to refused | 26.0 to 0.0 | no |  |
| S178-C15-G1216 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 21.9% | 78.4% | 0.0% | 2.1% (100.0%) | 200.38 | 1.99 to 3.61 | 26.0 to 5.4 | no |  |
| S178-C15-G1237 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 11.8% | 88.4% | 2.1% | 0.0% (100.0%) | 226.02 | 1.99 to 4.21 | 26.0 to 5.2 | no |  |
| S178-C15-G1288 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 0.0% | 0.2% | 0.0% | 0.0% (100.0%) | 128.23 | 1.99 to refused | 26.0 to 0.0 | no |  |
| S178-C15-G1309 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 0.1% | 99.9% | 0.0% | 0.0% (100.0%) | 255.74 | 1.99 to refused | 26.0 to 5.0 | no |  |
| S178-C15-G1354 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 18.8% | 81.4% | 0.0% | 2.1% (100.0%) | 208.08 | 1.99 to 5.02 | 26.0 to 5.1 | no |  |
| S178-C15-G1381 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 12.2% | 88.1% | 0.0% | 0.0% (100.0%) | 225.04 | 1.99 to refused | 26.0 to 5.0 | no |  |
| S178-C15-G1552 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 0.1% | 69.5% | 0.0% | 0.0% (100.0%) | 216.88 | 1.99 to refused | 26.0 to 7.0 | no |  |
| S178-C15-G1609 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 46.0% | 54.3% | 0.0% | 4.2% (100.0%) | 138.61 | 1.99 to 3.55 | 26.0 to 5.7 | no |  |
| S178-C15-G1657 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 35.3% | 65.0% | 0.0% | 4.2% (100.0%) | 165.99 | 1.99 to 3.54 | 26.0 to 5.5 | no |  |
| S178-C15-G1717 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 14.3% | 86.0% | 0.0% | 4.2% (100.0%) | 219.65 | 1.99 to 4.30 | 26.0 to 5.2 | no |  |
| S178-C15-G1723 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 20.6% | 79.6% | 0.0% | 2.1% (100.0%) | 203.46 | 1.99 to refused | 26.0 to 5.1 | no |  |
| S178-C15-G1774 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 0.1% | 99.9% | 0.0% | 0.0% (100.0%) | 255.78 | 1.99 to refused | 26.0 to 5.0 | no |  |
| S178-C15-G1783 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 42.5% | 37.2% | 39.6% | 16.7% (100.0%) | 121.27 | 1.99 to 4.65 | 26.0 to 7.8 | no |  |
| S178-C15-G1816 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 0.1% | 100.0% | 0.0% | 0.0% (100.0%) | 255.81 | 1.99 to refused | 26.0 to 5.0 | no |  |
| S178-C15-G1846 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 20.5% | 79.8% | 0.0% | 4.2% (100.0%) | 203.83 | 1.99 to refused | 26.0 to 5.1 | no |  |
| S178-C15-G1855 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 21.6% | 78.6% | 0.0% | 2.1% (100.0%) | 200.92 | 1.99 to 4.65 | 26.0 to 5.2 | no |  |
| S178-C15-G1897 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 32.6% | 67.7% | 0.0% | 8.3% (100.0%) | 172.93 | 1.99 to 3.92 | 26.0 to 5.2 | no |  |
| S178-C15-G1978 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 27.6% | 72.4% | 0.0% | 2.1% (100.0%) | 185.32 | 1.99 to 5.53 | 26.0 to 5.0 | no |  |
| S178-C15-G2005 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 33.0% | 67.2% | 0.0% | 4.2% (100.0%) | 171.80 | 1.99 to 3.34 | 26.0 to 5.8 | no |  |
| S178-C15-G2077 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 19.8% | 80.5% | 0.0% | 4.2% (100.0%) | 205.67 | 1.99 to 5.19 | 26.0 to 5.2 | no |  |
| S178-C15-G2116 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 31.0% | 69.4% | 0.0% | 6.2% (100.0%) | 177.19 | 1.99 to 3.69 | 26.0 to 5.3 | no |  |
| S178-C15-G2173 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 43.6% | 56.7% | 0.0% | 0.0% (100.0%) | 144.72 | 1.99 to 3.66 | 26.0 to 5.7 | no |  |
| S178-C15-G2224 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% (100.0%) | 128.00 | 1.99 to refused | 26.0 to 0.0 | no |  |
| S178-C15-G2281 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 45.4% | 54.9% | 0.0% | 2.1% (100.0%) | 140.10 | 1.99 to refused | 26.0 to 5.0 | no |  |
| S178-C15-G2341 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 1.5% | 98.7% | 0.0% | 0.0% (100.0%) | 252.38 | 1.99 to refused | 26.0 to 5.0 | no |  |
| S178-C15-G2356 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 0.2% | 99.9% | 0.0% | 0.0% (100.0%) | 255.60 | 1.99 to refused | 26.0 to 5.0 | no |  |
| S178-C15-G2389 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 44.6% | 55.7% | 0.0% | 4.2% (100.0%) | 142.25 | 1.99 to 3.33 | 26.0 to 5.8 | no |  |
| S178-C15-G2413 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% (100.0%) | 128.00 | 1.99 to refused | 26.0 to 0.0 | no |  |
| S178-C15-G2458 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 8.8% | 91.3% | 2.1% | 0.0% (100.0%) | 233.60 | 1.99 to refused | 26.0 to 5.0 | no |  |
| S178-C15-G2464 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 33.3% | 67.1% | 0.0% | 2.1% (100.0%) | 171.25 | 1.99 to 4.65 | 26.0 to 5.1 | no |  |
| S178-C15-G2542 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 8.8% | 91.4% | 0.0% | 0.0% (100.0%) | 233.77 | 1.99 to 4.01 | 26.0 to 5.4 | no |  |
| S178-C15-G2590 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 37.7% | 62.5% | 0.0% | 4.2% (100.0%) | 159.72 | 1.99 to 3.92 | 26.0 to 5.3 | no |  |
| S178-C15-G2638 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 17.5% | 82.8% | 0.0% | 2.1% (100.0%) | 211.57 | 1.99 to 5.10 | 26.0 to 5.0 | no |  |
| S178-C15-G2659 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 26.3% | 74.0% | 0.0% | 6.2% (100.0%) | 188.99 | 1.99 to refused | 26.0 to 5.0 | no |  |
| S178-C15-G2695 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 30.8% | 69.5% | 0.0% | 2.1% (100.0%) | 177.59 | 1.99 to 5.53 | 26.0 to 5.1 | no |  |
| S178-C15-G2740 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 36.0% | 64.4% | 0.0% | 2.1% (100.0%) | 164.31 | 1.99 to 3.44 | 26.0 to 5.7 | no |  |
| S178-C15-G2869 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 43.5% | 56.8% | 0.0% | 6.2% (100.0%) | 145.01 | 1.99 to 3.19 | 26.0 to 7.0 | no |  |
| S178-C15-G2917 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 40.8% | 59.5% | 0.0% | 6.2% (100.0%) | 151.92 | 1.99 to 4.12 | 26.0 to 5.1 | no |  |
| S178-C15-G874 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 0.0% | 0.3% | 0.0% | 0.0% (100.0%) | 128.36 | 1.99 to 0.98 | 26.0 to 9.0 | no |  |
| S178-C15-G886 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 25.4% | 74.9% | 0.0% | 4.2% (100.0%) | 191.31 | 1.99 to 5.36 | 26.0 to 5.1 | no |  |
| S178-C15-G892 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 0.1% | 99.8% | 0.0% | 0.0% (100.0%) | 255.54 | 1.99 to refused | 26.0 to 5.0 | no |  |
| S178-C15-G925 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 37.9% | 62.5% | 0.0% | 6.2% (100.0%) | 159.44 | 1.99 to 3.46 | 26.0 to 5.8 | no |  |
| S181-C5-a5863603 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 0.2% | 99.8% | 0.0% | 0.0% (100.0%) | 255.53 | 1.99 to refused | 26.0 to 5.0 | no |  |
| S181-C5-e3a44abc | keeps triangular | triangular | collapses | 100.0% | 0.0% | 33.3% | 67.0% | 0.0% | 2.1% (100.0%) | 171.06 | 1.99 to 3.42 | 26.0 to 6.1 | no |  |
| S181-C6-G37 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 31.4% | 68.9% | 0.0% | 2.1% (100.0%) | 176.00 | 1.99 to refused | 26.0 to 5.0 | no |  |
| S181-C6-G67 | keeps triangular | triangular | collapses | 100.0% | 0.0% | 0.1% | 99.8% | 0.0% | 0.0% (100.0%) | 255.53 | 1.99 to refused | 26.0 to 5.0 | no |  |

The shares of edges are of the lattice's own edges. A law that keeps its lattice by the probes may still move its edges, so the damaged start is held against the whole start's end under the same law and seed, not against the lattice alone.

What follows, as the criterion committed it: M4 holding: the keepers stay parked, each with the word of what it does to its lattice damaged, and the ten that end nearest are named for the operator. M4 failing: a law that mends is the first found; it is run again at ten times the sweeps and at 16,384 before anything more is said of it, and its zone is put to the operator for a search. M1 to M3 failing: each is named with its numbers and no band is moved.
