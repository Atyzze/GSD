# The central laws, ranked by what they heal

Read by `tools/healing_screen.py judge` from `healing_screen_1_runs.json` against `graph_scale_dynamics/resources/readings/healing_screen_criterion.json` (committed 2026-12-03T01:42:20Z, before any run of its seeds), on the 45 central laws of `dex_185_2026-12-02T17-40-40Z`.

**Failing: H3, H6.** 8 of 45 central laws heal (mend or clear) a lattice at either damage; 41 keep at least one lattice whole.

| | prediction | |
|---|---|---|
| H1 | no central law mends a lattice damaged 1 in 256 | **holds** |
| H2 | no central law mends a lattice damaged 1 in 16 | **holds** |
| H3 | no central law heals (mends or clears) more than one of the six lattices, at either damage | **fails** |
| H4 | an edge taken out comes back only by lottery where the lattice has no triangle: over the pairs where anything moved on the square, cubic, bcc and tesseract lattices, the median share of the edges taken out that are back is at most 0.2, at each damage | **holds** |
| H5 | the control does not heal: P1 from the square lattice neither mends nor clears at either damage | **holds** |
| H6 | no central law keeps all six lattices whole: each loses or fills at least one | **fails** |

## The board

Each central law started at the six lattices, whole and with 1 in 256 and 1 in 16 of their edges rewired, at N=4,096, 250 sweeps, 3 seeds; the word is given on the medians. Ranked by points (mends 4, clears 3, eases 2, frozen 1, the rest 0, summed over the lattices and both damages), then by the lattices it heals, then those it keeps whole, then by how near the nearest of its damaged ends comes back: how far it lies from the whole start's end, of the damage put (1 as far as the damage put it, 0.5 where the edges put in are gone, 0 mended; below 0 where a law that churns its lattice leaves the damaged end nearer the lattice than the whole start's own, by chance). Beside it, from the dex, what its start from empty and its random start end as at N=4,096.

Marks, a lattice each (sq, tri, cub, bcc, fcc, tes): **M** mends, **C** clears, **e** eases, **f** frozen, **s** spreads, **x** collapses, **F** fills, **-** loses.

| rank | zone | law | class | points | heals | keeps whole | 1 in 256 | 1 in 16 | nearest | from empty | from random |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 8 | S183-Z8-G0 | K04e314 keeps square, cubic, bcc and tesseract; the rest another dimension | 18 | none | square, triangular, cubic, bcc, tesseract | `e e e e - e` | `e e e e - s` | -1.24 | empty | dark |
| 2 | 40 | S182-C5-G616 | K326e44 keeps bcc | 17 | square, triangular, cubic | square, triangular, cubic, bcc | `C s C e - -` | `C C C s - -` | 0.76 | empty | dark |
| 3 | 22 | S184-Z21-G0 | K923426 keeps square and bcc; the rest a line | 15 | square, cubic, bcc | square, cubic, bcc | `C F C C - -` | `s F C C - -` | 0.18 | not in the dex | not in the dex |
| 4 | 68 | S182-C5-G571 | K088aad keeps square and bcc | 12 | square, bcc | square, cubic, bcc | `C F s C - -` | `C F x C - -` | 0.19 | empty | dark |
| 5 | 16 | S178-C11-G820 | K2e7fd4 keeps bcc; the rest another dimension | 11 | square, cubic | square, cubic, bcc | `s F C e - -` | `C F C s - -` | 0.72 | empty | dark |
| 6 | 46 | S182-C5-G526 | K326e44 keeps bcc | 10 | square | square, cubic, bcc | `C - s e - -` | `C - s e - -` | -0.01 | empty | empty |
| 7 | 17 | S182-C5-G517 | K2c36d8 keeps fcc; the rest another dimension | 8 | none | square, cubic, bcc, fcc, tesseract | `e F e e s s` | `s F s e x x` | 0.56 | dark | dark |
| 8 | 85 | S178-C11-G1072 | Kf2c73f keeps square, cubic, bcc and tesseract | 8 | none | square, cubic, bcc | `e - e e - -` | `s - s e - -` | 0.54 | empty | dark |
| 9 | 96 | S182-C5-G214 | Kbc801d keeps bcc and fcc | 6 | none | square, triangular, cubic, bcc, fcc, tesseract | `s s e e s e` | `x s s s s s` | 0.73 | dark | full |
| 10 | 55 | S181-C5-G265 | K2480e5 keeps bcc | 6 | none | cubic, bcc, tesseract | `- - e s F s` | `- - e s F e` | 0.37 | dark | dark |
| 11 | 61 | S182-C5-G361 | Kfdfb36 keeps bcc and tesseract | 4 | none | square, cubic, bcc, fcc, tesseract | `s - s s e s` | `s - s s e s` | 0.01 | dark | dark |
| 12 | 13 | S182-C5-G358 | Kd23abd keeps bcc; the rest another dimension | 4 | none | cubic, bcc, tesseract | `F F s e - s` | `F F x e - s` | 0.63 | dark | dark |
| 13 | 43 | S181-C5-G229 | Kbc801d keeps bcc | 3 | tesseract | triangular, cubic, bcc, tesseract | `F s s s - C` | `F s s s - s` | 1.19 | dark | dark |
| 14 | 7 | S182-C5-G229 | K2c36d8 keeps bcc; the rest another dimension | 3 | bcc | cubic, bcc, tesseract | `F F s C - s` | `F F x s - x` | 0.95 | dark | dark |
| 15 | 37 | S178-C11-G520 | K326e44 keeps bcc | 3 | bcc | bcc | `- - - C - -` | `- - - x - -` | 0.56 | empty | empty |
| 16 | 10 | S182-C5-G640 | Kfe0e50 keeps bcc and tesseract; the rest another dimension | 2 | none | triangular, cubic, bcc, fcc, tesseract | `F e s s s s` | `F s s s s s` | 1.00 | a line (1.39) | dark |
| 17 | 3 | S182-C5-6827253f | K8c19c7 the rest another dimension | 2 | none | square, cubic, bcc, tesseract | `e F s s F s` | `s F s s F s` | 0.50 | empty | full |
| 18 | 48 | S182-C5-92f3648d | K2480e5 keeps bcc | 2 | none | square, cubic, bcc, tesseract | `s F s e F s` | `s F s s F s` | 0.86 | dark | dark |
| 19 | 56 | S181-C5-b0cd2b8b | Ka1a08d keeps square, cubic and tesseract | 2 | none | square, cubic, bcc, tesseract | `e F s s F s` | `s F s s F s` | 0.92 | empty | full |
| 20 | 92 | S182-C5-G427 | Kbc801d keeps fcc | 2 | none | bcc, fcc, tesseract | `- F F s x e` | `- F F s x s` | 0.77 | dark | dark |
| 21 | 14 | S182-C5-G463 | K2c36d8 keeps bcc; the rest another dimension | 2 | none | cubic, bcc, tesseract | `F F s s - e` | `F F s s - s` | 0.86 | dark | dark |
| 22 | 93 | S182-C5-G607 | K8c24e0 keeps bcc | 2 | none | cubic, bcc, tesseract | `- F s e F s` | `- F s s F s` | 0.97 | empty | full |
| 23 | 54 | S181-C5-G211 | K2e7f88 keeps square, triangular, cubic, bcc, fcc and tesseract | 0 | none | square, triangular, cubic, bcc, fcc, tesseract | `s s s s s s` | `s s s s s s` | 2.51 | dark | dark |
| 24 | 64 | S182-C5-G145 | Kfdfb36 keeps cubic, bcc and tesseract | 0 | none | square, cubic, bcc, fcc, tesseract | `s - s s s s` | `s - s s s s` | 1.05 | dark | dark |
| 25 | 34 | S182-C5-G274 | Kbc801d keeps bcc | 0 | none | triangular, cubic, bcc, fcc, tesseract | `F s s s s s` | `F s s s s s` | 1.26 | dark | dark |
| 26 | 83 | S182-C5-G409 | K4d8a33 keeps bcc and tesseract | 0 | none | square, cubic, bcc, fcc, tesseract | `s - s s s s` | `x - s s s s` | 1.80 | empty | dark |
| 27 | 98 | S182-C5-G439 | Kfdfb36 keeps bcc and tesseract | 0 | none | triangular, cubic, bcc, tesseract | `F s s s - s` | `F s s s - s` | 1.51 | dark | dark |
| 28 | 44 | S181-C5-G247 | Kfdfb36 keeps bcc and tesseract | 0 | none | cubic, bcc, tesseract | `F - s s - s` | `F - s s - s` | 1.05 | dark | dark |
| 29 | 11 | S182-C5-G343 | K0da98f the rest another dimension | 0 | none | bcc, fcc, tesseract | `F F F s s s` | `F F F s s s` | 1.06 | dark | dark |
| 30 | 35 | S182-C5-G79 | K326e44 keeps bcc | 0 | none | cubic, bcc, tesseract | `F - s s - s` | `F - s s - s` | 1.13 | empty | dark |
| 31 | 87 | S182-C5-2ebea953 | K326e44 keeps fcc | 0 | none | triangular, fcc | `- x - - s -` | `- x - - s -` | 2.50 | empty | dark |
| 32 | 53 | S181-C5-0f6fa892 | K9e8ccc keeps bcc | 0 | none | bcc, tesseract | `- - - s F s` | `- - - s F s` | 3.43 | empty | empty |
| 33 | 6 | S182-C5-G166 | K1f35cb keeps triangular; the rest another dimension | 0 | none | triangular, fcc | `- x - - s -` | `- x - - x -` | 5.62 | dark | dark |
| 34 | 86 | S182-C5-7ed4110d | K100b51 nothing holds at both sizes | 0 | none | bcc, tesseract | `F F F s F s` | `F F F s F s` | 8.89 | empty | empty |
| 35 | 42 | S178-C11-G667 | K060332 keeps bcc and fcc | 0 | none | bcc | `- - - s F -` | `- - - x F -` | 1.22 | empty | empty |
| 36 | 36 | S178-C11-e3d10515 | K021096 keeps square | 0 | none | square | `s - - - - -` | `s - - - - -` | 1.59 | dark | dark |
| 37 | 49 | S181-C5-G178 | K021096 keeps triangular | 0 | none | triangular | `F s - - - -` | `F s - - - -` | 4.20 | dark | dark |
| 38 | 25 | S182-C5-G673 | K478430 makes a line from empty or random; keeps triangular; the rest a line | 0 | none | triangular | `- x - - - -` | `- x - - - -` | 8.36 | a line (0.97) | a line (0.98) |
| 39 | 32 | S182-C5-G646 | Kd9496c makes a line from empty or random; keeps triangular; the rest a line | 0 | none | triangular | `- x - - - -` | `- x - - - -` | 8.42 | empty | a line (1.00) |
| 40 | 39 | S178-C11-G379 | Kc36859 keeps triangular | 0 | none | triangular | `- x - - - -` | `- x - - - -` | 15.97 | empty | dark |
| 41 | 33 | S178-C11-G97 | K021096 keeps triangular | 0 | none | triangular | `- x - - - -` | `- x - - - -` | 16.88 | dark | dark |
| 42 | 9 | S181-C5-02c582c1 | Kb72de9 the rest another dimension | 0 | none | none | `- F - - F -` | `- F - - F -` |  | empty | dark |
| 43 | 24 | S181-C5-429aae60 | K841336 makes a line from empty or random; the rest a line | 0 | none | none | `- - - - - -` | `- - - - - -` |  | a line (1.03) | a line (1.01) |
| 44 | 29 | S181-C5-88457254 | K841336 makes a line from empty or random; the rest a line | 0 | none | none | `- - - - - -` | `- - - - - -` |  | a line (1.01) | a line (1.01) |
| 45 | 30 | S181-C5-95a442a1 | Kb815c2 makes a line from empty or random; the rest a line | 0 | none | none | `- F - - F -` | `- F - - F -` |  | a line (1.02) | a line (1.02) |

## The pairs that heal, read closer

Read after the runs and not committed: a reading of the pairs the words call healed, beside the predictions, which stand as judged above. 926's word *clears* holds the edges put in and the others made; of the lattice's own edges it asks only that more than half are left, short of a collapse. So a pair is also read by how far its damaged end lies from the whole start's end, of the damage put: at most 1, it ends nearer the lattice than the damage put it.

Of 22 pairs that heal, 22 clear and 0 mend; 7 end nearer the lattice than the damage put them; the other 15 cleared the edges put in and lost more of the lattice's own edges than the damage took, keeping 51.6% to 99.0% of what the whole start kept. Read so, 1 law heals more than one: S184-Z21-G0 (square, bcc).

The probes read the first seed's whole and damaged ends: d_s and the half-volume radius, whole then damaged.

| law | zone | lattice | damage | word | lattice edges kept, of the whole start's | apart, of the damage put | nearer than put | d_s | radius | the probes read it whole |
|---|---|---|---|---|---|---|---|---|---|---|
| S178-C11-G520 | 37 | bcc | 1 in 256 | clears | 99.6% | 0.56 | yes | 3.11 / 3.13 | 10.00 / 10.00 | yes |
| S178-C11-G820 | 16 | square | 1 in 16 | clears | 84.6% | 1.22 | no | 2.02 / 1.97 | 26.96 / 31.12 | no |
| S178-C11-G820 | 16 | cubic | 1 in 256 | clears | 96.3% | 4.28 | no | 3.03 / 3.10 | 11.00 / 11.12 | yes |
| S178-C11-G820 | 16 | cubic | 1 in 16 | clears | 53.2% | 3.53 | no | 3.03 / 1.26 | 11.00 / 29.75 | no |
| S181-C5-G229 | 43 | tesseract | 1 in 256 | clears | 99.0% | 1.19 | no | 4.21 / 4.14 | 7.71 / 7.67 | yes |
| S182-C5-G229 | 7 | bcc | 1 in 256 | clears | 99.3% | 0.95 | yes | 3.11 / 3.09 | 10.00 / 10.00 | yes |
| S182-C5-G526 | 46 | square | 1 in 256 | clears | 99.6% | -0.01 | yes | 1.98 / 2.08 | 27.62 / 27.42 | no |
| S182-C5-G526 | 46 | square | 1 in 16 | clears | 85.1% | 1.14 | no | 1.98 / 1.98 | 27.62 / 31.88 | no |
| S182-C5-G571 | 68 | square | 1 in 256 | clears | 99.7% | 0.19 | yes | 2.10 / 2.09 | 29.12 / 29.17 | yes |
| S182-C5-G571 | 68 | square | 1 in 16 | clears | 82.6% | 1.39 | no | 2.10 / 2.02 | 29.12 / 32.46 | no |
| S182-C5-G571 | 68 | bcc | 1 in 256 | clears | 98.8% | 1.52 | no | 3.11 / 3.07 | 10.00 / 9.92 | yes |
| S182-C5-G571 | 68 | bcc | 1 in 16 | clears | 51.6% | 3.90 | no | 3.11 / 2.72 | 10.00 / 15.42 | no |
| S182-C5-G616 | 40 | square | 1 in 256 | clears | 98.8% | 1.46 | no | 2.11 / 2.06 | 26.54 / 27.29 | no |
| S182-C5-G616 | 40 | square | 1 in 16 | clears | 80.8% | 1.43 | no | 2.11 / 1.81 | 26.54 / 35.62 | no |
| S182-C5-G616 | 40 | triangular | 1 in 16 | clears | 68.7% | 0.87 | yes | 1.08 / 1.04 | 23.12 / 7.08 | no |
| S182-C5-G616 | 40 | cubic | 1 in 256 | clears | 95.2% | 4.77 | no | 2.73 / 2.62 | 13.04 / 13.96 | no |
| S182-C5-G616 | 40 | cubic | 1 in 16 | clears | 59.5% | 2.46 | no | 2.73 / 1.01 | 13.04 / 17.33 | no |
| S184-Z21-G0 | 22 | square | 1 in 256 | clears | 99.6% | 0.18 | yes | 2.01 / 2.04 | 28.96 / 29.17 | yes |
| S184-Z21-G0 | 22 | cubic | 1 in 256 | clears | 89.2% | 10.38 | no | 2.54 / 1.92 | 14.88 / 21.25 | no |
| S184-Z21-G0 | 22 | cubic | 1 in 16 | clears | 54.3% | 2.76 | no | 2.54 / 1.10 | 14.88 / 32.38 | no |
| S184-Z21-G0 | 22 | bcc | 1 in 256 | clears | 99.6% | 0.56 | yes | 3.11 / 3.02 | 10.00 / 10.00 | yes |
| S184-Z21-G0 | 22 | bcc | 1 in 16 | clears | 66.7% | 2.71 | no | 3.11 / 2.98 | 10.00 / 11.58 | no |

## Each lattice, each damage

| damage | lattice | mends | clears | eases | frozen | spreads | collapses | fills | loses |
|---|---|---|---|---|---|---|---|---|---|
| 1 in 256 | square | 0 | 4 | 5 | 0 | 8 | 0 | 12 | 16 |
| 1 in 256 | triangular | 0 | 0 | 2 | 0 | 7 | 6 | 16 | 14 |
| 1 in 256 | cubic | 0 | 3 | 5 | 0 | 19 | 0 | 3 | 15 |
| 1 in 256 | bcc | 0 | 4 | 10 | 0 | 19 | 0 | 0 | 12 |
| 1 in 256 | fcc | 0 | 0 | 1 | 0 | 10 | 1 | 10 | 23 |
| 1 in 256 | tesseract | 0 | 1 | 4 | 0 | 20 | 0 | 0 | 20 |
| 1 in 16 | square | 0 | 4 | 1 | 0 | 10 | 2 | 12 | 16 |
| 1 in 16 | triangular | 0 | 1 | 1 | 0 | 7 | 6 | 16 | 14 |
| 1 in 16 | cubic | 0 | 3 | 2 | 0 | 19 | 3 | 3 | 15 |
| 1 in 16 | bcc | 0 | 2 | 5 | 0 | 24 | 2 | 0 | 12 |
| 1 in 16 | fcc | 0 | 0 | 1 | 0 | 8 | 3 | 10 | 23 |
| 1 in 16 | tesseract | 0 | 0 | 1 | 0 | 22 | 2 | 0 | 20 |

* **mends**: the edges put in are gone, the edges taken out are back, and it made no others.
* **clears**: the edges put in are gone and it made no others; the edges taken out are not back.
* **eases**: it ends nearer the lattice than the damage put it, and not clear of it.
* **frozen**: nothing moved: the whole lattice untouched, the damage as it was put.
* **spreads**: it ends farther from the lattice than the damage put it.
* **collapses**: the damage took more than half of the lattice with it.
* **fills**: the whole lattice is filled: its start ends at the cap of mean degree, or holds more other edges than half the lattice's own.
* **loses**: the whole lattice is not kept edge for edge at this length, damaged or not.

Of the edges taken out, the median share back at the end, over the pairs where anything moved: 1 in 256: 0.0% on the lattices without triangles, 10.4% on those with; 1 in 16: 1.2% on the lattices without triangles, 7.0% on those with.

Every run is called as a survey's job is, under its cap of mean degree and its budget of work for a seed. Of 813 runs, the whole start ended at the cap in 84, the damaged starts in 122 (1 in 256), 131 (1 in 16); the budget stopped 0; 0 never reached the lattice, and 0 damaged starts at 1 in 256, 0 damaged starts at 1 in 16 never began, which are not read.

## Every pair

| law | zone | lattice | damage | word | whole: lattice edges kept | whole: others | damaged: lattice edges kept | damaged: others | put in, still there | taken out, back (in the whole start's end) | apart, of the damage put | seeds whose whole start ended at the cap |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| P1 (the control) |  | square | 1 in 16 | spreads | 100.0% | 0.0% | 80.1% | 21.1% | 0.6% | 0.6% (100.0%) | 3.28 |  |
| P1 (the control) |  | square | 1 in 256 | spreads | 100.0% | 0.0% | 99.6% | 0.8% | 12.5% | 0.0% (100.0%) | 1.57 |  |
| S182-C5-G571 | 68 | bcc | 1 in 16 | clears | 100.0% | 0.0% | 51.6% | 0.4% | 0.7% | 0.0% (100.0%) | 3.90 |  |
| S184-Z21-G0 | 22 | bcc | 1 in 16 | clears | 100.0% | 0.0% | 66.7% | 0.5% | 1.1% | 0.2% (100.0%) | 2.71 |  |
| S178-C11-G520 | 37 | bcc | 1 in 256 | clears | 100.0% | 0.0% | 99.6% | 0.0% | 0.0% | 1.6% (100.0%) | 0.56 |  |
| S182-C5-G229 | 7 | bcc | 1 in 256 | clears | 100.0% | 0.0% | 99.3% | 0.0% | 0.0% | 3.1% (100.0%) | 0.95 |  |
| S182-C5-G571 | 68 | bcc | 1 in 256 | clears | 100.0% | 0.0% | 98.8% | 0.0% | 3.1% | 0.0% (100.0%) | 1.52 |  |
| S184-Z21-G0 | 22 | bcc | 1 in 256 | clears | 100.0% | 0.0% | 99.6% | 0.0% | 1.6% | 1.6% (100.0%) | 0.56 |  |
| S178-C11-G820 | 16 | cubic | 1 in 16 | clears | 95.2% | 3.8% | 50.6% | 3.3% | 0.4% | 0.3% (95.2%) | 3.53 |  |
| S182-C5-G616 | 40 | cubic | 1 in 16 | clears | 77.1% | 5.8% | 45.9% | 5.3% | 0.5% | 0.4% (77.5%) | 2.46 |  |
| S184-Z21-G0 | 22 | cubic | 1 in 16 | clears | 75.1% | 0.8% | 40.8% | 1.0% | 0.7% | 0.0% (75.4%) | 2.76 |  |
| S178-C11-G820 | 16 | cubic | 1 in 256 | clears | 95.2% | 3.8% | 91.7% | 3.6% | 0.0% | 2.1% (97.9%) | 4.28 |  |
| S182-C5-G616 | 40 | cubic | 1 in 256 | clears | 77.1% | 5.8% | 73.4% | 5.8% | 0.0% | 0.0% (70.8%) | 4.77 |  |
| S184-Z21-G0 | 22 | cubic | 1 in 256 | clears | 75.1% | 0.8% | 67.0% | 0.9% | 2.1% | 0.0% (77.1%) | 10.38 |  |
| S178-C11-G820 | 16 | square | 1 in 16 | clears | 98.1% | 5.2% | 83.0% | 5.3% | 0.6% | 0.6% (98.4%) | 1.22 |  |
| S182-C5-G526 | 46 | square | 1 in 16 | clears | 98.4% | 4.2% | 83.7% | 3.8% | 0.6% | 0.6% (98.4%) | 1.14 |  |
| S182-C5-G571 | 68 | square | 1 in 16 | clears | 99.7% | 1.7% | 82.4% | 1.8% | 0.6% | 0.6% (99.6%) | 1.39 |  |
| S182-C5-G616 | 40 | square | 1 in 16 | clears | 93.8% | 8.0% | 75.8% | 8.0% | 0.4% | 1.2% (94.7%) | 1.43 |  |
| S182-C5-G526 | 46 | square | 1 in 256 | clears | 98.4% | 4.2% | 98.0% | 3.8% | 0.0% | 0.0% (96.9%) | -0.01 |  |
| S182-C5-G571 | 68 | square | 1 in 256 | clears | 99.7% | 1.7% | 99.4% | 1.6% | 0.0% | 0.0% (100.0%) | 0.19 |  |
| S182-C5-G616 | 40 | square | 1 in 256 | clears | 93.8% | 8.0% | 92.7% | 8.0% | 0.0% | 3.1% (93.8%) | 1.46 |  |
| S184-Z21-G0 | 22 | square | 1 in 256 | clears | 99.8% | 1.8% | 99.4% | 1.5% | 0.0% | 0.0% (100.0%) | 0.18 |  |
| S181-C5-G229 | 43 | tesseract | 1 in 256 | clears | 98.6% | 1.4% | 97.6% | 1.4% | 4.7% | 3.1% (100.0%) | 1.19 |  |
| S182-C5-G616 | 40 | triangular | 1 in 16 | clears | 64.5% | 21.1% | 44.4% | 11.8% | 0.9% | 1.3% (63.8%) | 0.87 |  |
| S178-C11-G1072 | 85 | bcc | 1 in 16 | eases | 100.0% | 0.0% | 91.3% | 2.6% | 35.6% | 0.2% (100.0%) | 0.90 |  |
| S182-C5-G358 | 13 | bcc | 1 in 16 | eases | 100.0% | 0.0% | 90.3% | 2.3% | 1.0% | 2.2% (100.0%) | 0.96 |  |
| S182-C5-G517 | 17 | bcc | 1 in 16 | eases | 100.0% | 0.7% | 93.1% | 2.0% | 20.3% | 0.4% (100.0%) | 0.66 |  |
| S182-C5-G526 | 46 | bcc | 1 in 16 | eases | 100.0% | 0.0% | 89.8% | 1.7% | 0.3% | 1.9% (100.0%) | 0.95 |  |
| S183-Z8-G0 | 8 | bcc | 1 in 16 | eases | 100.0% | 0.1% | 93.7% | 5.1% | 75.6% | 0.1% (100.0%) | 0.90 |  |
| S178-C11-G1072 | 85 | bcc | 1 in 256 | eases | 100.0% | 0.0% | 99.6% | 0.2% | 40.6% | 0.0% (100.0%) | 0.72 |  |
| S178-C11-G820 | 16 | bcc | 1 in 256 | eases | 100.0% | 0.0% | 99.6% | 0.2% | 0.0% | 1.6% (100.0%) | 0.72 |  |
| S182-C5-92f3648d | 48 | bcc | 1 in 256 | eases | 100.0% | 0.4% | 99.6% | 0.7% | 45.3% | 0.0% (100.0%) | 0.86 |  |
| S182-C5-G214 | 96 | bcc | 1 in 256 | eases | 100.0% | 0.0% | 99.6% | 0.3% | 4.7% | 10.9% (100.0%) | 0.97 |  |
| S182-C5-G358 | 13 | bcc | 1 in 256 | eases | 100.0% | 0.0% | 99.6% | 0.1% | 1.6% | 0.0% (100.0%) | 0.63 |  |
| S182-C5-G517 | 17 | bcc | 1 in 256 | eases | 100.0% | 0.7% | 99.6% | 0.9% | 35.9% | 0.0% (100.0%) | 0.73 |  |
| S182-C5-G526 | 46 | bcc | 1 in 256 | eases | 100.0% | 0.0% | 99.6% | 0.2% | 0.0% | 1.6% (100.0%) | 0.72 |  |
| S182-C5-G607 | 93 | bcc | 1 in 256 | eases | 100.0% | 0.0% | 99.6% | 0.3% | 73.4% | 0.0% (100.0%) | 0.97 |  |
| S182-C5-G616 | 40 | bcc | 1 in 256 | eases | 100.0% | 0.0% | 99.6% | 0.2% | 0.0% | 4.7% (100.0%) | 0.76 |  |
| S183-Z8-G0 | 8 | bcc | 1 in 256 | eases | 100.0% | 0.1% | 99.6% | 0.4% | 76.6% | 0.0% (100.0%) | 0.92 |  |
| S181-C5-G265 | 55 | cubic | 1 in 16 | eases | 60.4% | 0.6% | 56.1% | 5.2% | 57.0% | 0.0% (62.4%) | 0.72 |  |
| S183-Z8-G0 | 8 | cubic | 1 in 16 | eases | 100.0% | 0.2% | 93.1% | 4.9% | 71.5% | 0.3% (100.0%) | 0.92 |  |
| S178-C11-G1072 | 85 | cubic | 1 in 256 | eases | 99.9% | 0.3% | 99.3% | 0.5% | 35.4% | 0.0% (100.0%) | 0.93 |  |
| S181-C5-G265 | 55 | cubic | 1 in 256 | eases | 60.4% | 0.6% | 60.5% | 0.9% | 52.1% | 0.0% (47.9%) | 0.37 |  |
| S182-C5-G214 | 96 | cubic | 1 in 256 | eases | 97.7% | 2.3% | 97.3% | 2.5% | 6.2% | 2.1% (97.9%) | 0.73 |  |
| S182-C5-G517 | 17 | cubic | 1 in 256 | eases | 99.7% | 0.7% | 99.3% | 0.7% | 18.8% | 0.0% (100.0%) | 0.56 |  |
| S183-Z8-G0 | 8 | cubic | 1 in 256 | eases | 100.0% | 0.2% | 99.6% | 0.5% | 66.7% | 0.0% (100.0%) | 0.86 |  |
| S182-C5-G361 | 61 | fcc | 1 in 16 | eases | 61.5% | 38.5% | 57.4% | 42.6% | 22.4% | 4.5% (60.1%) | 0.66 |  |
| S182-C5-G361 | 61 | fcc | 1 in 256 | eases | 61.5% | 38.5% | 61.5% | 38.5% | 18.8% | 12.5% (61.5%) | 0.01 |  |
| S183-Z8-G0 | 8 | square | 1 in 16 | eases | 100.0% | 0.2% | 92.4% | 4.6% | 57.8% | 0.0% (100.0%) | 0.96 |  |
| S178-C11-G1072 | 85 | square | 1 in 256 | eases | 99.8% | 0.5% | 99.5% | 0.6% | 28.1% | 0.0% (100.0%) | 0.54 |  |
| S181-C5-b0cd2b8b | 56 | square | 1 in 256 | eases | 99.8% | 0.4% | 99.3% | 0.7% | 53.1% | 0.0% (100.0%) | 0.92 |  |
| S182-C5-6827253f | 3 | square | 1 in 256 | eases | 96.3% | 3.5% | 96.3% | 3.9% | 56.2% | 0.0% (93.8%) | 0.50 |  |
| S182-C5-G517 | 17 | square | 1 in 256 | eases | 99.7% | 1.1% | 99.1% | 1.2% | 12.5% | 0.0% (100.0%) | 0.74 |  |
| S183-Z8-G0 | 8 | square | 1 in 256 | eases | 100.0% | 0.2% | 99.5% | 0.4% | 65.6% | 0.0% (100.0%) | 0.91 |  |
| S181-C5-G265 | 55 | tesseract | 1 in 16 | eases | 71.2% | 0.1% | 66.2% | 4.5% | 69.2% | 0.0% (71.0%) | 0.76 |  |
| S182-C5-G214 | 96 | tesseract | 1 in 256 | eases | 98.9% | 1.1% | 98.5% | 1.4% | 10.9% | 9.4% (100.0%) | 0.97 |  |
| S182-C5-G427 | 92 | tesseract | 1 in 256 | eases | 97.2% | 20.3% | 96.8% | 20.5% | 12.5% | 3.1% (95.3%) | 0.77 |  |
| S182-C5-G463 | 14 | tesseract | 1 in 256 | eases | 74.7% | 5.6% | 74.2% | 5.8% | 20.3% | 4.7% (75.0%) | 0.86 |  |
| S183-Z8-G0 | 8 | tesseract | 1 in 256 | eases | 100.0% | 0.2% | 99.6% | 0.5% | 76.6% | 0.0% (100.0%) | 0.86 |  |
| S183-Z8-G0 | 8 | triangular | 1 in 16 | eases | 54.7% | 15.4% | 52.1% | 12.7% | 56.5% | 7.9% (54.9%) | -0.01 |  |
| S182-C5-G640 | 10 | triangular | 1 in 256 | eases | 95.6% | 37.0% | 95.2% | 37.4% | 95.8% | 31.2% (95.8%) | 1.00 |  |
| S183-Z8-G0 | 8 | triangular | 1 in 256 | eases | 54.7% | 15.4% | 55.1% | 14.9% | 62.5% | 8.3% (54.2%) | -1.24 |  |
| S178-C11-G820 | 16 | bcc | 1 in 16 | spreads | 100.0% | 0.0% | 87.3% | 1.8% | 0.1% | 1.9% (100.0%) | 1.16 |  |
| S181-C5-0f6fa892 | 53 | bcc | 1 in 16 | spreads | 100.0% | 0.4% | 94.1% | 105.9% | 90.6% | 6.0% (100.0%) | 8.91 |  |
| S181-C5-G211 | 54 | bcc | 1 in 16 | spreads | 100.0% | 0.0% | 87.2% | 25.2% | 62.6% | 1.5% (100.0%) | 3.04 |  |
| S181-C5-G229 | 43 | bcc | 1 in 16 | spreads | 100.0% | 0.0% | 86.7% | 7.1% | 1.6% | 3.8% (100.0%) | 1.64 |  |
| S181-C5-G247 | 44 | bcc | 1 in 16 | spreads | 100.0% | 0.0% | 81.1% | 6.5% | 17.9% | 1.9% (100.0%) | 2.03 |  |
| S181-C5-G265 | 55 | bcc | 1 in 16 | spreads | 100.0% | 0.0% | 66.7% | 4.4% | 69.8% | 0.0% (100.0%) | 3.02 |  |
| S181-C5-b0cd2b8b | 56 | bcc | 1 in 16 | spreads | 100.0% | 0.4% | 93.6% | 106.4% | 93.4% | 8.7% (100.0%) | 8.99 |  |
| S182-C5-6827253f | 3 | bcc | 1 in 16 | spreads | 100.0% | 0.3% | 94.1% | 105.9% | 97.9% | 5.7% (100.0%) | 8.93 |  |
| S182-C5-7ed4110d | 86 | bcc | 1 in 16 | spreads | 100.0% | 0.2% | 94.1% | 105.9% | 96.1% | 6.5% (100.0%) | 8.93 |  |
| S182-C5-92f3648d | 48 | bcc | 1 in 16 | spreads | 100.0% | 0.4% | 93.1% | 106.9% | 17.7% | 6.8% (100.0%) | 9.07 |  |
| S182-C5-G145 | 64 | bcc | 1 in 16 | spreads | 100.0% | 0.0% | 84.8% | 27.7% | 20.7% | 1.7% (100.0%) | 3.43 |  |
| S182-C5-G214 | 96 | bcc | 1 in 16 | spreads | 100.0% | 0.0% | 91.8% | 108.2% | 16.7% | 19.2% (100.0%) | 9.31 |  |
| S182-C5-G229 | 7 | bcc | 1 in 16 | spreads | 100.0% | 0.0% | 81.5% | 6.2% | 9.8% | 3.6% (100.0%) | 1.98 |  |
| S182-C5-G274 | 34 | bcc | 1 in 16 | spreads | 89.5% | 0.0% | 79.5% | 10.1% | 15.7% | 1.5% (89.5%) | 1.60 |  |
| S182-C5-G343 | 11 | bcc | 1 in 16 | spreads | 95.7% | 29.8% | 87.9% | 37.4% | 25.8% | 5.1% (95.4%) | 1.23 |  |
| S182-C5-G361 | 61 | bcc | 1 in 16 | spreads | 100.0% | 0.0% | 83.0% | 29.5% | 14.0% | 1.7% (100.0%) | 3.72 |  |
| S182-C5-G409 | 83 | bcc | 1 in 16 | spreads | 100.0% | 0.0% | 72.5% | 27.5% | 4.0% | 1.6% (100.0%) | 4.40 |  |
| S182-C5-G427 | 92 | bcc | 1 in 16 | spreads | 99.5% | 20.9% | 88.3% | 33.2% | 2.5% | 8.5% (99.6%) | 1.87 |  |
| S182-C5-G439 | 98 | bcc | 1 in 16 | spreads | 100.0% | 0.0% | 87.7% | 6.7% | 11.6% | 3.1% (100.0%) | 1.52 |  |
| S182-C5-G463 | 14 | bcc | 1 in 16 | spreads | 100.0% | 0.0% | 78.3% | 6.0% | 6.6% | 3.2% (100.0%) | 2.22 |  |
| S182-C5-G607 | 93 | bcc | 1 in 16 | spreads | 100.0% | 0.0% | 88.7% | 5.6% | 10.7% | 0.5% (100.0%) | 1.35 |  |
| S182-C5-G616 | 40 | bcc | 1 in 16 | spreads | 100.0% | 0.0% | 76.7% | 2.5% | 0.1% | 1.3% (100.0%) | 2.06 |  |
| S182-C5-G640 | 10 | bcc | 1 in 16 | spreads | 100.0% | 0.0% | 89.7% | 12.2% | 93.8% | 1.8% (100.0%) | 1.80 |  |
| S182-C5-G79 | 35 | bcc | 1 in 16 | spreads | 88.3% | 0.0% | 78.6% | 9.8% | 17.2% | 0.7% (88.5%) | 1.56 |  |
| S178-C11-G667 | 42 | bcc | 1 in 256 | spreads | 100.0% | 0.0% | 99.4% | 0.4% | 0.0% | 1.6% (100.0%) | 1.22 |  |
| S181-C5-0f6fa892 | 53 | bcc | 1 in 256 | spreads | 100.0% | 0.4% | 99.6% | 100.4% | 89.1% | 10.9% (100.0%) | 128.44 |  |
| S181-C5-G211 | 54 | bcc | 1 in 256 | spreads | 100.0% | 0.0% | 98.7% | 1.1% | 78.1% | 0.0% (100.0%) | 3.08 |  |
| S181-C5-G229 | 43 | bcc | 1 in 256 | spreads | 100.0% | 0.0% | 99.0% | 0.1% | 1.6% | 3.1% (100.0%) | 1.42 |  |
| S181-C5-G247 | 44 | bcc | 1 in 256 | spreads | 100.0% | 0.0% | 99.5% | 0.3% | 3.1% | 3.1% (100.0%) | 1.05 |  |
| S181-C5-G265 | 55 | bcc | 1 in 256 | spreads | 100.0% | 0.0% | 87.2% | 0.3% | 81.2% | 0.0% (100.0%) | 16.75 |  |
| S181-C5-b0cd2b8b | 56 | bcc | 1 in 256 | spreads | 100.0% | 0.4% | 99.0% | 101.0% | 92.2% | 7.8% (100.0%) | 130.10 |  |
| S182-C5-6827253f | 3 | bcc | 1 in 256 | spreads | 100.0% | 0.3% | 99.6% | 100.4% | 100.0% | 3.1% (100.0%) | 128.63 |  |
| S182-C5-7ed4110d | 86 | bcc | 1 in 256 | spreads | 100.0% | 0.2% | 99.6% | 100.4% | 98.4% | 7.8% (100.0%) | 128.75 |  |
| S182-C5-G145 | 64 | bcc | 1 in 256 | spreads | 100.0% | 0.0% | 98.6% | 1.4% | 50.0% | 0.0% (100.0%) | 3.62 |  |
| S182-C5-G274 | 34 | bcc | 1 in 256 | spreads | 89.5% | 0.0% | 88.9% | 0.6% | 57.8% | 0.0% (90.6%) | 1.51 |  |
| S182-C5-G343 | 11 | bcc | 1 in 256 | spreads | 95.7% | 29.8% | 95.2% | 30.2% | 45.3% | 3.1% (95.3%) | 1.19 |  |
| S182-C5-G361 | 61 | bcc | 1 in 256 | spreads | 100.0% | 0.0% | 98.4% | 1.5% | 70.3% | 1.6% (100.0%) | 3.90 |  |
| S182-C5-G409 | 83 | bcc | 1 in 256 | spreads | 100.0% | 0.0% | 98.0% | 1.9% | 51.6% | 3.1% (100.0%) | 4.94 |  |
| S182-C5-G427 | 92 | bcc | 1 in 256 | spreads | 99.5% | 20.9% | 98.5% | 21.9% | 6.2% | 10.9% (98.4%) | 2.55 |  |
| S182-C5-G439 | 98 | bcc | 1 in 256 | spreads | 100.0% | 0.0% | 98.9% | 0.1% | 4.7% | 6.2% (100.0%) | 1.51 |  |
| S182-C5-G463 | 14 | bcc | 1 in 256 | spreads | 100.0% | 0.0% | 92.2% | 0.2% | 51.6% | 0.0% (100.0%) | 10.36 |  |
| S182-C5-G640 | 10 | bcc | 1 in 256 | spreads | 100.0% | 0.0% | 99.4% | 0.6% | 95.3% | 0.0% (100.0%) | 1.51 |  |
| S182-C5-G79 | 35 | bcc | 1 in 256 | spreads | 88.3% | 0.0% | 87.8% | 0.6% | 68.8% | 0.0% (89.1%) | 1.42 |  |
| S178-C11-G1072 | 85 | cubic | 1 in 16 | spreads | 99.9% | 0.3% | 79.3% | 2.4% | 22.1% | 0.4% (100.0%) | 1.81 |  |
| S181-C5-G211 | 54 | cubic | 1 in 16 | spreads | 99.8% | 0.2% | 86.6% | 29.9% | 45.6% | 2.1% (100.0%) | 3.43 |  |
| S181-C5-G229 | 43 | cubic | 1 in 16 | spreads | 91.8% | 31.5% | 68.9% | 54.0% | 1.8% | 3.1% (91.4%) | 3.64 |  |
| S181-C5-G247 | 44 | cubic | 1 in 16 | spreads | 99.4% | 0.6% | 81.6% | 18.4% | 8.1% | 1.2% (99.4%) | 2.84 |  |
| S181-C5-b0cd2b8b | 56 | cubic | 1 in 16 | spreads | 99.8% | 0.7% | 90.3% | 176.4% | 89.6% | 10.5% (99.6%) | 14.81 |  |
| S182-C5-6827253f | 3 | cubic | 1 in 16 | spreads | 97.9% | 2.2% | 94.1% | 172.6% | 97.5% | 7.0% (98.2%) | 13.93 |  |
| S182-C5-92f3648d | 48 | cubic | 1 in 16 | spreads | 98.0% | 2.2% | 73.2% | 9.9% | 1.3% | 0.8% (97.7%) | 2.59 |  |
| S182-C5-G145 | 64 | cubic | 1 in 16 | spreads | 99.7% | 0.3% | 78.4% | 38.2% | 11.7% | 1.3% (99.7%) | 4.73 |  |
| S182-C5-G214 | 96 | cubic | 1 in 16 | spreads | 97.7% | 2.3% | 79.2% | 37.4% | 3.6% | 4.2% (97.7%) | 4.29 |  |
| S182-C5-G274 | 34 | cubic | 1 in 16 | spreads | 94.2% | 23.8% | 83.7% | 34.4% | 19.5% | 2.9% (93.0%) | 1.69 |  |
| S182-C5-G361 | 61 | cubic | 1 in 16 | spreads | 99.6% | 0.4% | 64.1% | 35.7% | 5.3% | 0.8% (99.7%) | 5.65 |  |
| S182-C5-G409 | 83 | cubic | 1 in 16 | spreads | 99.0% | 1.0% | 54.1% | 45.8% | 3.0% | 1.0% (98.8%) | 7.17 |  |
| S182-C5-G439 | 98 | cubic | 1 in 16 | spreads | 97.3% | 23.4% | 80.0% | 39.5% | 3.5% | 1.6% (96.9%) | 2.67 |  |
| S182-C5-G463 | 14 | cubic | 1 in 16 | spreads | 98.5% | 1.6% | 83.7% | 23.1% | 4.3% | 7.5% (98.6%) | 2.90 |  |
| S182-C5-G517 | 17 | cubic | 1 in 16 | spreads | 99.7% | 0.7% | 88.1% | 2.3% | 11.6% | 0.3% (99.6%) | 1.06 |  |
| S182-C5-G526 | 46 | cubic | 1 in 16 | spreads | 98.5% | 2.5% | 62.8% | 3.3% | 0.7% | 0.5% (98.8%) | 2.92 |  |
| S182-C5-G607 | 93 | cubic | 1 in 16 | spreads | 73.1% | 6.5% | 58.9% | 20.4% | 1.8% | 0.8% (72.3%) | 2.24 |  |
| S182-C5-G640 | 10 | cubic | 1 in 16 | spreads | 96.8% | 36.1% | 88.4% | 44.5% | 91.9% | 4.0% (96.5%) | 1.34 |  |
| S182-C5-G79 | 35 | cubic | 1 in 16 | spreads | 93.1% | 24.3% | 80.7% | 36.7% | 7.7% | 1.0% (93.0%) | 1.98 |  |
| S181-C5-G211 | 54 | cubic | 1 in 256 | spreads | 99.8% | 0.2% | 98.4% | 1.4% | 72.9% | 0.0% (100.0%) | 3.35 |  |
| S181-C5-G229 | 43 | cubic | 1 in 256 | spreads | 91.8% | 31.5% | 90.7% | 32.9% | 0.0% | 6.2% (89.6%) | 3.25 |  |
| S181-C5-G247 | 44 | cubic | 1 in 256 | spreads | 99.4% | 0.6% | 98.8% | 1.2% | 8.3% | 4.2% (97.9%) | 1.43 |  |
| S181-C5-b0cd2b8b | 56 | cubic | 1 in 256 | spreads | 99.8% | 0.7% | 95.9% | 170.8% | 91.7% | 6.2% (100.0%) | 222.73 |  |
| S182-C5-6827253f | 3 | cubic | 1 in 256 | spreads | 97.9% | 2.2% | 99.5% | 167.2% | 100.0% | 4.2% (100.0%) | 208.97 |  |
| S182-C5-92f3648d | 48 | cubic | 1 in 256 | spreads | 98.0% | 2.2% | 96.9% | 2.9% | 22.9% | 0.0% (100.0%) | 2.32 |  |
| S182-C5-G145 | 64 | cubic | 1 in 256 | spreads | 99.7% | 0.3% | 98.2% | 1.7% | 45.8% | 2.1% (100.0%) | 3.76 |  |
| S182-C5-G229 | 7 | cubic | 1 in 256 | spreads | 99.0% | 8.0% | 96.3% | 12.7% | 8.3% | 6.2% (100.0%) | 9.45 |  |
| S182-C5-G274 | 34 | cubic | 1 in 256 | spreads | 94.2% | 23.8% | 93.5% | 24.5% | 33.3% | 2.1% (95.8%) | 1.74 |  |
| S182-C5-G358 | 13 | cubic | 1 in 256 | spreads | 97.1% | 9.0% | 52.4% | 159.6% | 2.1% | 16.7% (97.9%) | 249.89 |  |
| S182-C5-G361 | 61 | cubic | 1 in 256 | spreads | 99.6% | 0.4% | 97.8% | 2.0% | 68.8% | 0.0% (100.0%) | 4.28 |  |
| S182-C5-G409 | 83 | cubic | 1 in 256 | spreads | 99.0% | 1.0% | 96.7% | 3.2% | 37.5% | 2.1% (100.0%) | 5.70 |  |
| S182-C5-G439 | 98 | cubic | 1 in 256 | spreads | 97.3% | 23.4% | 96.4% | 24.1% | 8.3% | 2.1% (97.9%) | 2.12 |  |
| S182-C5-G463 | 14 | cubic | 1 in 256 | spreads | 98.5% | 1.6% | 98.0% | 2.7% | 27.1% | 14.6% (97.9%) | 2.05 |  |
| S182-C5-G526 | 46 | cubic | 1 in 256 | spreads | 98.5% | 2.5% | 97.3% | 2.6% | 0.0% | 0.0% (100.0%) | 1.69 |  |
| S182-C5-G571 | 68 | cubic | 1 in 256 | spreads | 90.9% | 0.2% | 65.2% | 0.7% | 0.0% | 0.0% (87.5%) | 33.45 |  |
| S182-C5-G607 | 93 | cubic | 1 in 256 | spreads | 73.1% | 6.5% | 71.9% | 7.4% | 12.5% | 0.0% (70.8%) | 2.74 |  |
| S182-C5-G640 | 10 | cubic | 1 in 256 | spreads | 96.8% | 36.1% | 96.0% | 36.9% | 97.9% | 6.2% (100.0%) | 1.97 |  |
| S182-C5-G79 | 35 | cubic | 1 in 256 | spreads | 93.1% | 24.3% | 92.5% | 25.0% | 12.5% | 0.0% (91.7%) | 1.57 |  |
| S181-C5-G211 | 54 | fcc | 1 in 16 | spreads | 100.0% | 0.0% | 76.2% | 15.4% | 72.2% | 6.1% (100.0%) | 3.13 |  |
| S182-C5-2ebea953 | 87 | fcc | 1 in 16 | spreads | 99.9% | 0.1% | 84.0% | 15.9% | 43.8% | 7.4% (99.9%) | 2.54 |  |
| S182-C5-G145 | 64 | fcc | 1 in 16 | spreads | 62.5% | 37.5% | 60.1% | 48.2% | 29.7% | 6.1% (63.0%) | 1.05 |  |
| S182-C5-G214 | 96 | fcc | 1 in 16 | spreads | 100.0% | 0.0% | 93.1% | 40.2% | 85.5% | 23.8% (100.0%) | 3.77 |  |
| S182-C5-G274 | 34 | fcc | 1 in 16 | spreads | 53.5% | 5.5% | 42.1% | 17.1% | 9.7% | 2.9% (52.6%) | 1.84 |  |
| S182-C5-G343 | 11 | fcc | 1 in 16 | spreads | 81.3% | 2.5% | 73.1% | 10.5% | 20.2% | 7.0% (80.7%) | 1.29 |  |
| S182-C5-G409 | 83 | fcc | 1 in 16 | spreads | 58.5% | 41.5% | 43.0% | 48.6% | 8.3% | 3.0% (58.5%) | 1.80 |  |
| S182-C5-G640 | 10 | fcc | 1 in 16 | spreads | 62.2% | 4.2% | 55.0% | 11.5% | 94.6% | 3.8% (60.2%) | 1.16 |  |
| S181-C5-G211 | 54 | fcc | 1 in 256 | spreads | 100.0% | 0.0% | 99.0% | 0.9% | 96.9% | 30.2% (100.0%) | 2.51 |  |
| S182-C5-2ebea953 | 87 | fcc | 1 in 256 | spreads | 99.9% | 0.1% | 98.9% | 1.0% | 94.8% | 29.2% (100.0%) | 2.50 |  |
| S182-C5-G145 | 64 | fcc | 1 in 256 | spreads | 62.5% | 37.5% | 61.9% | 38.1% | 24.0% | 5.2% (61.5%) | 1.47 |  |
| S182-C5-G166 | 6 | fcc | 1 in 256 | spreads | 98.7% | 27.7% | 95.4% | 28.8% | 8.3% | 15.6% (97.9%) | 5.62 |  |
| S182-C5-G214 | 96 | fcc | 1 in 256 | spreads | 100.0% | 0.0% | 99.4% | 34.0% | 95.8% | 24.0% (100.0%) | 44.26 |  |
| S182-C5-G274 | 34 | fcc | 1 in 256 | spreads | 53.5% | 5.5% | 53.0% | 6.0% | 38.5% | 3.1% (50.0%) | 1.41 |  |
| S182-C5-G343 | 11 | fcc | 1 in 256 | spreads | 81.3% | 2.5% | 80.8% | 3.0% | 62.5% | 3.1% (79.2%) | 1.23 |  |
| S182-C5-G409 | 83 | fcc | 1 in 256 | spreads | 58.5% | 41.5% | 57.6% | 42.4% | 10.4% | 10.4% (55.2%) | 2.32 |  |
| S182-C5-G517 | 17 | fcc | 1 in 256 | spreads | 100.0% | 0.0% | 72.0% | 61.3% | 84.4% | 19.8% (100.0%) | 114.27 |  |
| S182-C5-G640 | 10 | fcc | 1 in 256 | spreads | 62.2% | 4.2% | 61.7% | 4.8% | 97.9% | 6.2% (55.2%) | 1.46 |  |
| S178-C11-G1072 | 85 | square | 1 in 16 | spreads | 99.8% | 0.5% | 88.0% | 1.8% | 13.3% | 0.2% (100.0%) | 1.05 |  |
| S178-C11-e3d10515 | 36 | square | 1 in 16 | spreads | 100.0% | 0.0% | 79.7% | 21.4% | 0.8% | 0.8% (100.0%) | 3.33 |  |
| S181-C5-G211 | 54 | square | 1 in 16 | spreads | 99.8% | 0.2% | 64.3% | 35.1% | 6.0% | 0.6% (100.0%) | 5.63 |  |
| S181-C5-b0cd2b8b | 56 | square | 1 in 16 | spreads | 99.8% | 0.4% | 84.7% | 315.3% | 60.9% | 5.7% (99.8%) | 26.39 |  |
| S182-C5-6827253f | 3 | square | 1 in 16 | spreads | 96.3% | 3.5% | 94.1% | 305.9% | 89.5% | 14.3% (96.5%) | 24.38 |  |
| S182-C5-92f3648d | 48 | square | 1 in 16 | spreads | 95.3% | 3.9% | 56.8% | 32.2% | 0.8% | 0.4% (95.7%) | 5.35 |  |
| S182-C5-G145 | 64 | square | 1 in 16 | spreads | 99.6% | 0.4% | 55.8% | 68.9% | 3.3% | 1.9% (99.4%) | 8.98 |  |
| S182-C5-G361 | 61 | square | 1 in 16 | spreads | 99.5% | 0.5% | 54.0% | 45.5% | 1.9% | 0.8% (99.8%) | 7.24 |  |
| S182-C5-G517 | 17 | square | 1 in 16 | spreads | 99.7% | 1.1% | 81.4% | 318.6% | 19.9% | 13.7% (99.2%) | 26.85 |  |
| S184-Z21-G0 | 22 | square | 1 in 16 | spreads | 99.8% | 1.8% | 83.7% | 3.3% | 0.6% | 0.4% (99.8%) | 1.41 |  |
| S178-C11-G820 | 16 | square | 1 in 256 | spreads | 98.1% | 5.2% | 97.0% | 5.3% | 0.0% | 0.0% (96.9%) | 1.47 |  |
| S178-C11-e3d10515 | 36 | square | 1 in 256 | spreads | 100.0% | 0.0% | 99.5% | 0.8% | 3.1% | 0.0% (100.0%) | 1.59 |  |
| S181-C5-G211 | 54 | square | 1 in 256 | spreads | 99.8% | 0.2% | 98.4% | 1.2% | 65.6% | 3.1% (100.0%) | 3.05 |  |
| S182-C5-92f3648d | 48 | square | 1 in 256 | spreads | 95.3% | 3.9% | 93.5% | 4.4% | 12.5% | 0.0% (96.9%) | 3.05 |  |
| S182-C5-G145 | 64 | square | 1 in 256 | spreads | 99.6% | 0.4% | 98.5% | 1.3% | 9.4% | 0.0% (100.0%) | 2.51 |  |
| S182-C5-G214 | 96 | square | 1 in 256 | spreads | 97.3% | 2.7% | 95.9% | 3.8% | 6.2% | 0.0% (100.0%) | 3.23 |  |
| S182-C5-G361 | 61 | square | 1 in 256 | spreads | 99.5% | 0.5% | 97.5% | 2.2% | 50.0% | 0.0% (100.0%) | 4.84 |  |
| S182-C5-G409 | 83 | square | 1 in 256 | spreads | 98.7% | 1.3% | 95.8% | 4.0% | 21.9% | 6.2% (100.0%) | 7.22 |  |
| S181-C5-0f6fa892 | 53 | tesseract | 1 in 16 | spreads | 62.5% | 0.9% | 31.6% | 12.8% | 20.3% | 0.0% (61.9%) | 3.43 |  |
| S181-C5-G211 | 54 | tesseract | 1 in 16 | spreads | 99.9% | 0.1% | 87.6% | 24.8% | 59.0% | 1.1% (99.7%) | 2.95 |  |
| S181-C5-G229 | 43 | tesseract | 1 in 16 | spreads | 98.6% | 1.4% | 75.2% | 17.1% | 1.8% | 3.3% (98.4%) | 3.13 |  |
| S181-C5-G247 | 44 | tesseract | 1 in 16 | spreads | 99.6% | 0.4% | 71.4% | 16.0% | 12.5% | 0.3% (99.7%) | 3.51 |  |
| S181-C5-b0cd2b8b | 56 | tesseract | 1 in 16 | spreads | 99.9% | 0.8% | 92.9% | 107.1% | 92.9% | 6.7% (100.0%) | 9.06 |  |
| S182-C5-6827253f | 3 | tesseract | 1 in 16 | spreads | 99.6% | 0.7% | 93.9% | 106.1% | 97.6% | 2.8% (99.7%) | 8.89 |  |
| S182-C5-7ed4110d | 86 | tesseract | 1 in 16 | spreads | 99.2% | 1.0% | 93.5% | 106.5% | 92.1% | 2.6% (99.3%) | 8.89 |  |
| S182-C5-92f3648d | 48 | tesseract | 1 in 16 | spreads | 99.0% | 1.5% | 76.6% | 7.5% | 3.7% | 0.5% (99.2%) | 2.28 |  |
| S182-C5-G145 | 64 | tesseract | 1 in 16 | spreads | 99.7% | 0.3% | 82.7% | 29.8% | 22.9% | 0.9% (99.9%) | 3.72 |  |
| S182-C5-G214 | 96 | tesseract | 1 in 16 | spreads | 98.9% | 1.1% | 84.7% | 27.7% | 6.5% | 3.0% (98.9%) | 3.26 |  |
| S182-C5-G274 | 34 | tesseract | 1 in 16 | spreads | 88.8% | 0.7% | 76.2% | 13.3% | 12.7% | 0.9% (89.5%) | 2.02 |  |
| S182-C5-G343 | 11 | tesseract | 1 in 16 | spreads | 95.3% | 30.0% | 83.8% | 41.3% | 20.7% | 3.5% (96.0%) | 1.83 |  |
| S182-C5-G358 | 13 | tesseract | 1 in 16 | spreads | 84.3% | 3.2% | 64.2% | 26.5% | 2.1% | 2.1% (84.0%) | 3.48 |  |
| S182-C5-G361 | 61 | tesseract | 1 in 16 | spreads | 99.7% | 0.3% | 80.5% | 32.0% | 18.6% | 1.2% (99.7%) | 4.08 |  |
| S182-C5-G409 | 83 | tesseract | 1 in 16 | spreads | 99.4% | 0.6% | 61.8% | 38.1% | 5.9% | 1.5% (99.6%) | 6.01 |  |
| S182-C5-G427 | 92 | tesseract | 1 in 16 | spreads | 97.2% | 20.3% | 82.1% | 34.0% | 4.6% | 3.1% (96.8%) | 2.31 |  |
| S182-C5-G439 | 98 | tesseract | 1 in 16 | spreads | 99.6% | 0.4% | 78.3% | 12.9% | 10.2% | 2.1% (99.6%) | 2.70 |  |
| S182-C5-G463 | 14 | tesseract | 1 in 16 | spreads | 74.7% | 5.6% | 59.0% | 20.5% | 2.5% | 1.5% (74.9%) | 2.45 |  |
| S182-C5-G607 | 93 | tesseract | 1 in 16 | spreads | 83.5% | 1.3% | 73.7% | 10.6% | 7.2% | 0.8% (81.9%) | 1.53 |  |
| S182-C5-G640 | 10 | tesseract | 1 in 16 | spreads | 100.0% | 0.0% | 90.4% | 11.8% | 93.0% | 0.7% (99.9%) | 1.72 |  |
| S182-C5-G79 | 35 | tesseract | 1 in 16 | spreads | 87.6% | 0.8% | 75.0% | 13.3% | 16.0% | 0.5% (86.7%) | 2.01 |  |
| S183-Z8-G0 | 8 | tesseract | 1 in 16 | spreads | 100.0% | 0.2% | 90.7% | 5.0% | 76.0% | 0.1% (100.0%) | 1.13 |  |
| S181-C5-0f6fa892 | 53 | tesseract | 1 in 256 | spreads | 62.5% | 0.9% | 40.0% | 6.6% | 32.8% | 0.0% (60.9%) | 36.11 |  |
| S181-C5-G211 | 54 | tesseract | 1 in 256 | spreads | 99.9% | 0.1% | 98.5% | 1.3% | 81.2% | 0.0% (100.0%) | 3.30 |  |
| S181-C5-G247 | 44 | tesseract | 1 in 256 | spreads | 99.6% | 0.4% | 98.6% | 1.3% | 57.8% | 0.0% (100.0%) | 2.48 |  |
| S181-C5-G265 | 55 | tesseract | 1 in 256 | spreads | 71.2% | 0.1% | 70.6% | 0.4% | 67.2% | 0.0% (65.6%) | 1.13 |  |
| S181-C5-b0cd2b8b | 56 | tesseract | 1 in 256 | spreads | 99.9% | 0.8% | 98.3% | 101.7% | 92.2% | 7.8% (100.0%) | 131.23 |  |
| S182-C5-6827253f | 3 | tesseract | 1 in 256 | spreads | 99.6% | 0.7% | 99.6% | 100.4% | 98.4% | 6.2% (100.0%) | 127.74 |  |
| S182-C5-7ed4110d | 86 | tesseract | 1 in 256 | spreads | 99.2% | 1.0% | 99.4% | 100.6% | 96.9% | 4.7% (98.4%) | 127.17 |  |
| S182-C5-92f3648d | 48 | tesseract | 1 in 256 | spreads | 99.0% | 1.5% | 98.4% | 1.8% | 34.4% | 0.0% (100.0%) | 1.25 |  |
| S182-C5-G145 | 64 | tesseract | 1 in 256 | spreads | 99.7% | 0.3% | 98.2% | 1.8% | 53.1% | 0.0% (100.0%) | 3.81 |  |
| S182-C5-G229 | 7 | tesseract | 1 in 256 | spreads | 79.4% | 3.6% | 78.2% | 4.6% | 28.1% | 0.0% (79.7%) | 2.89 |  |
| S182-C5-G274 | 34 | tesseract | 1 in 256 | spreads | 88.8% | 0.7% | 88.1% | 1.3% | 56.2% | 0.0% (87.5%) | 1.66 |  |
| S182-C5-G343 | 11 | tesseract | 1 in 256 | spreads | 95.3% | 30.0% | 94.9% | 30.4% | 39.1% | 1.6% (98.4%) | 1.06 |  |
| S182-C5-G358 | 13 | tesseract | 1 in 256 | spreads | 84.3% | 3.2% | 83.8% | 3.5% | 7.8% | 0.0% (90.6%) | 1.18 |  |
| S182-C5-G361 | 61 | tesseract | 1 in 256 | spreads | 99.7% | 0.3% | 98.0% | 1.9% | 76.6% | 0.0% (100.0%) | 4.28 |  |
| S182-C5-G409 | 83 | tesseract | 1 in 256 | spreads | 99.4% | 0.6% | 97.3% | 2.6% | 46.9% | 0.0% (100.0%) | 5.17 |  |
| S182-C5-G439 | 98 | tesseract | 1 in 256 | spreads | 99.6% | 0.4% | 98.5% | 0.6% | 9.4% | 3.1% (100.0%) | 1.56 |  |
| S182-C5-G517 | 17 | tesseract | 1 in 256 | spreads | 96.1% | 0.2% | 78.4% | 0.4% | 18.8% | 0.0% (98.4%) | 22.94 |  |
| S182-C5-G607 | 93 | tesseract | 1 in 256 | spreads | 83.5% | 1.3% | 82.6% | 1.9% | 57.8% | 0.0% (84.4%) | 1.95 |  |
| S182-C5-G640 | 10 | tesseract | 1 in 256 | spreads | 100.0% | 0.0% | 99.4% | 0.6% | 92.2% | 0.0% (100.0%) | 1.54 |  |
| S182-C5-G79 | 35 | tesseract | 1 in 256 | spreads | 87.6% | 0.8% | 87.2% | 1.2% | 54.7% | 0.0% (89.1%) | 1.13 |  |
| S181-C5-G178 | 49 | triangular | 1 in 16 | spreads | 100.0% | 0.0% | 65.8% | 18.4% | 22.9% | 23.6% (100.0%) | 4.20 |  |
| S181-C5-G211 | 54 | triangular | 1 in 16 | spreads | 99.6% | 0.4% | 80.7% | 19.1% | 53.0% | 16.2% (99.5%) | 3.00 |  |
| S181-C5-G229 | 43 | triangular | 1 in 16 | spreads | 95.4% | 36.4% | 83.2% | 47.7% | 3.5% | 28.9% (94.9%) | 1.87 |  |
| S182-C5-G214 | 96 | triangular | 1 in 16 | spreads | 95.0% | 5.0% | 90.4% | 176.2% | 49.7% | 48.4% (94.9%) | 14.07 |  |
| S182-C5-G274 | 34 | triangular | 1 in 16 | spreads | 94.5% | 23.3% | 86.6% | 31.1% | 50.8% | 23.6% (94.5%) | 1.26 |  |
| S182-C5-G439 | 98 | triangular | 1 in 16 | spreads | 98.5% | 32.2% | 81.7% | 46.2% | 3.5% | 16.2% (98.7%) | 2.46 |  |
| S182-C5-G640 | 10 | triangular | 1 in 16 | spreads | 95.6% | 37.0% | 88.5% | 44.2% | 95.8% | 24.1% (95.3%) | 1.14 |  |
| S181-C5-G178 | 49 | triangular | 1 in 256 | spreads | 100.0% | 0.0% | 86.4% | 5.1% | 25.0% | 37.5% (100.0%) | 24.00 |  |
| S181-C5-G211 | 54 | triangular | 1 in 256 | spreads | 99.6% | 0.4% | 98.4% | 1.4% | 87.5% | 68.8% (100.0%) | 2.75 |  |
| S181-C5-G229 | 43 | triangular | 1 in 256 | spreads | 95.4% | 36.4% | 94.6% | 37.1% | 6.2% | 31.2% (95.8%) | 1.83 |  |
| S182-C5-G214 | 96 | triangular | 1 in 256 | spreads | 95.0% | 5.0% | 97.6% | 169.1% | 37.5% | 58.3% (97.9%) | 206.84 |  |
| S182-C5-G274 | 34 | triangular | 1 in 256 | spreads | 94.5% | 23.3% | 93.9% | 23.9% | 89.6% | 31.2% (93.8%) | 1.54 |  |
| S182-C5-G439 | 98 | triangular | 1 in 256 | spreads | 98.5% | 32.2% | 97.7% | 32.9% | 2.1% | 29.2% (97.9%) | 1.84 |  |
| S182-C5-G616 | 40 | triangular | 1 in 256 | spreads | 64.5% | 21.1% | 63.9% | 21.2% | 0.0% | 0.0% (66.7%) | 1.05 |  |
| S178-C11-G520 | 37 | bcc | 1 in 16 | collapses | 100.0% | 0.0% | 38.3% | 0.9% | 0.2% | 0.1% (100.0%) | 5.01 |  |
| S178-C11-G667 | 42 | bcc | 1 in 16 | collapses | 100.0% | 0.0% | 0.3% | 0.1% | 0.0% | 0.0% (100.0%) | 7.98 |  |
| S182-C5-G229 | 7 | cubic | 1 in 16 | collapses | 99.0% | 8.0% | 42.6% | 135.7% | 3.6% | 10.9% (99.4%) | 14.73 |  |
| S182-C5-G358 | 13 | cubic | 1 in 16 | collapses | 97.1% | 9.0% | 47.4% | 172.5% | 2.1% | 11.8% (97.1%) | 17.06 |  |
| S182-C5-G571 | 68 | cubic | 1 in 16 | collapses | 90.9% | 0.2% | 36.1% | 0.6% | 0.5% | 0.0% (90.6%) | 4.42 |  |
| S182-C5-G166 | 6 | fcc | 1 in 16 | collapses | 98.7% | 27.7% | 31.0% | 74.8% | 1.1% | 7.5% (98.3%) | 9.18 |  |
| S182-C5-G427 | 92 | fcc | 1 in 16 | collapses | 100.0% | 0.0% | 47.8% | 85.6% | 0.9% | 21.7% (100.0%) | 11.02 |  |
| S182-C5-G517 | 17 | fcc | 1 in 16 | collapses | 100.0% | 0.0% | 47.4% | 82.7% | 38.6% | 18.4% (100.0%) | 10.82 |  |
| S182-C5-G427 | 92 | fcc | 1 in 256 | collapses | 100.0% | 0.0% | 50.0% | 83.4% | 1.0% | 9.4% (100.0%) | 170.73 |  |
| S182-C5-G214 | 96 | square | 1 in 16 | collapses | 97.3% | 2.7% | 46.3% | 54.0% | 1.6% | 0.8% (98.0%) | 8.19 |  |
| S182-C5-G409 | 83 | square | 1 in 16 | collapses | 98.7% | 1.3% | 43.8% | 54.4% | 1.2% | 0.2% (98.8%) | 8.64 |  |
| S182-C5-G229 | 7 | tesseract | 1 in 16 | collapses | 79.4% | 3.6% | 33.4% | 84.6% | 4.6% | 3.7% (78.5%) | 10.16 |  |
| S182-C5-G517 | 17 | tesseract | 1 in 16 | collapses | 96.1% | 0.2% | 47.9% | 7.0% | 6.8% | 0.3% (96.3%) | 4.40 |  |
| S178-C11-G379 | 39 | triangular | 1 in 16 | collapses | 100.0% | 0.0% | 0.1% | 99.8% | 0.3% | 0.0% (100.0%) | 15.97 |  |
| S178-C11-G97 | 33 | triangular | 1 in 16 | collapses | 100.0% | 0.0% | 0.2% | 111.2% | 0.1% | 0.0% (100.0%) | 16.88 |  |
| S182-C5-2ebea953 | 87 | triangular | 1 in 16 | collapses | 99.9% | 0.1% | 1.8% | 64.7% | 0.3% | 0.4% (99.9%) | 13.02 |  |
| S182-C5-G166 | 6 | triangular | 1 in 16 | collapses | 100.0% | 0.1% | 0.1% | 35.2% | 0.0% | 0.0% (100.0%) | 10.80 |  |
| S182-C5-G646 | 32 | triangular | 1 in 16 | collapses | 100.0% | 0.0% | 0.0% | 5.2% | 0.0% | 0.0% (100.0%) | 8.42 |  |
| S182-C5-G673 | 25 | triangular | 1 in 16 | collapses | 100.0% | 0.0% | 13.6% | 18.1% | 23.4% | 3.1% (100.0%) | 8.36 |  |
| S178-C11-G379 | 39 | triangular | 1 in 256 | collapses | 100.0% | 0.0% | 0.1% | 99.8% | 0.0% | 0.0% (100.0%) | 255.51 |  |
| S178-C11-G97 | 33 | triangular | 1 in 256 | collapses | 100.0% | 0.0% | 0.2% | 100.0% | 0.0% | 0.0% (100.0%) | 255.72 |  |
| S182-C5-2ebea953 | 87 | triangular | 1 in 256 | collapses | 99.9% | 0.1% | 5.8% | 60.7% | 0.0% | 2.1% (100.0%) | 197.86 |  |
| S182-C5-G166 | 6 | triangular | 1 in 256 | collapses | 100.0% | 0.1% | 0.0% | 35.2% | 0.0% | 0.0% (100.0%) | 172.83 |  |
| S182-C5-G646 | 32 | triangular | 1 in 256 | collapses | 100.0% | 0.0% | 0.0% | 4.6% | 0.0% | 0.0% (100.0%) | 133.84 |  |
| S182-C5-G673 | 25 | triangular | 1 in 256 | collapses | 100.0% | 0.0% | 19.2% | 11.4% | 10.4% | 8.3% (100.0%) | 117.97 |  |
| S182-C5-7ed4110d | 86 | cubic | 1 in 16 | fills | 96.6% | 169.4% | 93.5% | 173.1% | 85.4% | 6.6% (96.5%) | 0.55 | 2 |
| S182-C5-G343 | 11 | cubic | 1 in 16 | fills | 88.9% | 78.2% | 78.8% | 88.2% | 35.0% | 6.8% (89.8%) | 1.60 |  |
| S182-C5-G427 | 92 | cubic | 1 in 16 | fills | 59.3% | 108.3% | 53.4% | 104.5% | 4.8% | 1.7% (60.7%) | 0.17 |  |
| S182-C5-7ed4110d | 86 | cubic | 1 in 256 | fills | 96.6% | 169.4% | 99.2% | 167.5% | 93.8% | 6.2% (95.8%) | -5.62 | 2 |
| S182-C5-G343 | 11 | cubic | 1 in 256 | fills | 88.9% | 78.2% | 88.1% | 79.1% | 33.3% | 4.2% (85.4%) | 2.06 |  |
| S182-C5-G427 | 92 | cubic | 1 in 256 | fills | 59.3% | 108.3% | 58.4% | 108.9% | 2.1% | 0.0% (62.5%) | 1.88 |  |
| S178-C11-G667 | 42 | fcc | 1 in 16 | fills | 100.0% | 33.4% | 70.7% | 62.6% | 29.7% | 18.1% (100.0%) | 4.69 | 3 |
| S181-C5-02c582c1 | 9 | fcc | 1 in 16 | fills | 100.0% | 33.3% | 94.8% | 38.6% | 41.3% | 19.9% (100.0%) | 0.84 | 3 |
| S181-C5-0f6fa892 | 53 | fcc | 1 in 16 | fills | 100.0% | 33.3% | 94.6% | 38.8% | 99.7% | 13.0% (100.0%) | 0.87 | 3 |
| S181-C5-95a442a1 | 30 | fcc | 1 in 16 | fills | 72.2% | 61.1% | 52.0% | 81.3% | 4.6% | 15.2% (71.8%) | 3.23 | 3 |
| S181-C5-G265 | 55 | fcc | 1 in 16 | fills | 100.0% | 33.3% | 94.7% | 38.7% | 99.7% | 15.6% (100.0%) | 0.85 | 3 |
| S181-C5-b0cd2b8b | 56 | fcc | 1 in 16 | fills | 85.5% | 47.8% | 83.0% | 50.3% | 96.8% | 7.4% (85.2%) | 0.40 | 3 |
| S182-C5-6827253f | 3 | fcc | 1 in 16 | fills | 100.0% | 33.3% | 94.5% | 38.9% | 99.7% | 11.8% (100.0%) | 0.88 | 3 |
| S182-C5-7ed4110d | 86 | fcc | 1 in 16 | fills | 100.0% | 33.3% | 94.4% | 38.9% | 98.5% | 11.2% (100.0%) | 0.89 | 3 |
| S182-C5-92f3648d | 48 | fcc | 1 in 16 | fills | 100.0% | 33.3% | 94.7% | 38.7% | 96.0% | 14.8% (100.0%) | 0.85 | 3 |
| S182-C5-G607 | 93 | fcc | 1 in 16 | fills | 100.0% | 33.3% | 94.7% | 38.6% | 97.8% | 15.6% (100.0%) | 0.85 | 3 |
| S178-C11-G667 | 42 | fcc | 1 in 256 | fills | 100.0% | 33.4% | 99.7% | 33.7% | 70.8% | 15.6% (100.0%) | 0.86 | 3 |
| S181-C5-02c582c1 | 9 | fcc | 1 in 256 | fills | 100.0% | 33.3% | 99.7% | 33.7% | 45.8% | 15.6% (100.0%) | 0.84 | 3 |
| S181-C5-0f6fa892 | 53 | fcc | 1 in 256 | fills | 100.0% | 33.3% | 99.7% | 33.7% | 99.0% | 12.5% (100.0%) | 0.87 | 3 |
| S181-C5-95a442a1 | 30 | fcc | 1 in 256 | fills | 72.2% | 61.1% | 70.8% | 62.6% | 14.6% | 18.8% (69.8%) | 3.69 | 3 |
| S181-C5-G265 | 55 | fcc | 1 in 256 | fills | 100.0% | 33.3% | 99.7% | 33.7% | 100.0% | 14.6% (100.0%) | 0.84 | 3 |
| S181-C5-b0cd2b8b | 56 | fcc | 1 in 256 | fills | 85.5% | 47.8% | 85.7% | 47.6% | 96.9% | 5.2% (86.5%) | -0.47 | 3 |
| S182-C5-6827253f | 3 | fcc | 1 in 256 | fills | 100.0% | 33.3% | 99.7% | 33.7% | 100.0% | 12.5% (100.0%) | 0.87 | 3 |
| S182-C5-7ed4110d | 86 | fcc | 1 in 256 | fills | 100.0% | 33.3% | 99.7% | 33.7% | 99.0% | 17.7% (100.0%) | 0.84 | 3 |
| S182-C5-92f3648d | 48 | fcc | 1 in 256 | fills | 100.0% | 33.3% | 99.7% | 33.7% | 99.0% | 16.7% (100.0%) | 0.84 | 3 |
| S182-C5-G607 | 93 | fcc | 1 in 256 | fills | 100.0% | 33.3% | 99.7% | 33.7% | 100.0% | 10.4% (100.0%) | 0.90 | 3 |
| S181-C5-G178 | 49 | square | 1 in 16 | fills | 56.9% | 70.1% | 50.3% | 76.4% | 31.8% | 5.1% (57.4%) | 1.04 |  |
| S181-C5-G229 | 43 | square | 1 in 16 | fills | 58.9% | 132.1% | 36.6% | 150.4% | 6.0% | 2.3% (56.0%) | 3.24 |  |
| S181-C5-G247 | 44 | square | 1 in 16 | fills | 71.8% | 78.0% | 54.8% | 95.0% | 5.9% | 2.1% (72.3%) | 2.72 |  |
| S182-C5-7ed4110d | 86 | square | 1 in 16 | fills | 50.6% | 321.5% | 87.4% | 312.6% | 46.3% | 6.6% (49.8%) | -3.65 | 2 |
| S182-C5-G229 | 7 | square | 1 in 16 | fills | 59.0% | 216.5% | 53.0% | 206.6% | 14.6% | 14.6% (57.2%) | -0.32 |  |
| S182-C5-G274 | 34 | square | 1 in 16 | fills | 90.2% | 86.5% | 82.3% | 94.5% | 63.3% | 14.3% (90.8%) | 1.27 |  |
| S182-C5-G343 | 11 | square | 1 in 16 | fills | 86.7% | 164.0% | 78.8% | 171.8% | 55.5% | 12.5% (86.9%) | 1.26 |  |
| S182-C5-G358 | 13 | square | 1 in 16 | fills | 66.9% | 333.1% | 57.7% | 302.3% | 11.3% | 15.6% (68.2%) | -1.73 | 3 |
| S182-C5-G439 | 98 | square | 1 in 16 | fills | 51.6% | 125.5% | 36.3% | 140.4% | 4.5% | 0.6% (53.3%) | 2.41 |  |
| S182-C5-G463 | 14 | square | 1 in 16 | fills | 70.3% | 186.9% | 64.7% | 182.2% | 27.2% | 19.1% (70.5%) | 0.07 |  |
| S182-C5-G640 | 10 | square | 1 in 16 | fills | 91.8% | 107.2% | 84.6% | 114.5% | 87.1% | 15.0% (90.4%) | 1.15 |  |
| S182-C5-G79 | 35 | square | 1 in 16 | fills | 61.6% | 114.3% | 44.6% | 131.3% | 7.0% | 0.8% (60.0%) | 2.71 |  |
| S181-C5-G178 | 49 | square | 1 in 256 | fills | 56.9% | 70.1% | 55.2% | 71.0% | 34.4% | 9.4% (56.2%) | 3.38 |  |
| S181-C5-G229 | 43 | square | 1 in 256 | fills | 58.9% | 132.1% | 56.7% | 134.1% | 6.2% | 3.1% (53.1%) | 5.31 |  |
| S181-C5-G247 | 44 | square | 1 in 256 | fills | 71.8% | 78.0% | 70.5% | 79.4% | 3.1% | 3.1% (78.1%) | 3.44 |  |
| S182-C5-7ed4110d | 86 | square | 1 in 256 | fills | 50.6% | 321.5% | 76.3% | 323.7% | 3.1% | 3.1% (56.2%) | -30.04 | 2 |
| S182-C5-G229 | 7 | square | 1 in 256 | fills | 59.0% | 216.5% | 58.7% | 215.4% | 12.5% | 18.8% (56.2%) | -1.15 |  |
| S182-C5-G274 | 34 | square | 1 in 256 | fills | 90.2% | 86.5% | 89.2% | 87.5% | 65.6% | 18.8% (93.8%) | 2.48 |  |
| S182-C5-G343 | 11 | square | 1 in 256 | fills | 86.7% | 164.0% | 86.3% | 164.4% | 53.1% | 15.6% (90.6%) | 1.17 |  |
| S182-C5-G358 | 13 | square | 1 in 256 | fills | 66.9% | 333.1% | 66.6% | 333.4% | 6.2% | 28.1% (59.4%) | 0.82 | 3 |
| S182-C5-G439 | 98 | square | 1 in 256 | fills | 51.6% | 125.5% | 50.3% | 126.6% | 6.2% | 0.0% (53.1%) | 3.06 |  |
| S182-C5-G463 | 14 | square | 1 in 256 | fills | 70.3% | 186.9% | 70.5% | 190.1% | 34.4% | 21.9% (71.9%) | 3.84 |  |
| S182-C5-G640 | 10 | square | 1 in 256 | fills | 91.8% | 107.2% | 91.6% | 107.5% | 87.5% | 15.6% (96.9%) | 0.50 |  |
| S182-C5-G79 | 35 | square | 1 in 256 | fills | 61.6% | 114.3% | 61.0% | 115.0% | 9.4% | 0.0% (50.0%) | 1.54 |  |
| S178-C11-G820 | 16 | triangular | 1 in 16 | fills | 78.5% | 188.2% | 65.8% | 200.9% | 9.2% | 32.7% (78.6%) | 2.02 | 3 |
| S181-C5-02c582c1 | 9 | triangular | 1 in 16 | fills | 99.9% | 166.8% | 95.6% | 171.1% | 47.8% | 44.3% (100.0%) | 0.69 | 3 |
| S181-C5-95a442a1 | 30 | triangular | 1 in 16 | fills | 92.8% | 173.8% | 81.0% | 185.7% | 9.6% | 34.0% (92.3%) | 1.89 | 3 |
| S181-C5-b0cd2b8b | 56 | triangular | 1 in 16 | fills | 71.5% | 195.2% | 70.1% | 196.6% | 91.3% | 25.1% (70.6%) | 0.22 | 3 |
| S182-C5-6827253f | 3 | triangular | 1 in 16 | fills | 100.0% | 166.7% | 95.9% | 170.8% | 99.7% | 34.5% (100.0%) | 0.66 | 3 |
| S182-C5-7ed4110d | 86 | triangular | 1 in 16 | fills | 100.0% | 166.7% | 95.7% | 170.9% | 97.9% | 34.2% (100.0%) | 0.68 | 3 |
| S182-C5-92f3648d | 48 | triangular | 1 in 16 | fills | 97.9% | 168.8% | 88.3% | 178.4% | 82.2% | 34.4% (97.3%) | 1.54 | 3 |
| S182-C5-G229 | 7 | triangular | 1 in 16 | fills | 62.8% | 145.9% | 60.2% | 135.4% | 2.7% | 30.6% (62.1%) | -0.64 |  |
| S182-C5-G343 | 11 | triangular | 1 in 16 | fills | 89.8% | 77.4% | 83.6% | 83.5% | 49.4% | 30.3% (88.4%) | 0.97 |  |
| S182-C5-G358 | 13 | triangular | 1 in 16 | fills | 78.5% | 188.1% | 71.6% | 195.1% | 10.3% | 40.1% (78.9%) | 1.11 | 3 |
| S182-C5-G427 | 92 | triangular | 1 in 16 | fills | 67.9% | 197.7% | 59.1% | 176.8% | 2.7% | 22.5% (67.3%) | -0.96 | 1 |
| S182-C5-G463 | 14 | triangular | 1 in 16 | fills | 67.6% | 104.8% | 63.6% | 102.2% | 16.3% | 31.4% (66.8%) | 0.11 |  |
| S182-C5-G517 | 17 | triangular | 1 in 16 | fills | 95.7% | 171.0% | 87.9% | 178.8% | 89.1% | 46.5% (96.0%) | 1.24 | 3 |
| S182-C5-G571 | 68 | triangular | 1 in 16 | fills | 64.5% | 148.4% | 54.2% | 106.5% | 10.4% | 24.3% (65.0%) | -2.53 |  |
| S182-C5-G607 | 93 | triangular | 1 in 16 | fills | 93.6% | 173.1% | 81.8% | 184.9% | 79.2% | 28.8% (94.0%) | 1.90 | 3 |
| S184-Z21-G0 | 22 | triangular | 1 in 16 | fills | 72.9% | 192.9% | 59.3% | 149.4% | 13.9% | 26.4% (74.2%) | -2.39 | 2 |
| S178-C11-G820 | 16 | triangular | 1 in 256 | fills | 78.5% | 188.2% | 77.9% | 188.8% | 22.9% | 41.7% (79.2%) | 1.50 | 3 |
| S181-C5-02c582c1 | 9 | triangular | 1 in 256 | fills | 99.9% | 166.8% | 99.7% | 167.0% | 47.9% | 56.2% (100.0%) | 0.58 | 3 |
| S181-C5-95a442a1 | 30 | triangular | 1 in 256 | fills | 92.8% | 173.8% | 92.4% | 174.2% | 12.5% | 45.8% (89.6%) | 1.05 | 3 |
| S181-C5-b0cd2b8b | 56 | triangular | 1 in 256 | fills | 71.5% | 195.2% | 70.9% | 195.7% | 93.8% | 31.2% (72.9%) | 1.36 | 3 |
| S182-C5-6827253f | 3 | triangular | 1 in 256 | fills | 100.0% | 166.7% | 99.8% | 166.9% | 100.0% | 43.8% (100.0%) | 0.63 | 3 |
| S182-C5-7ed4110d | 86 | triangular | 1 in 256 | fills | 100.0% | 166.7% | 99.7% | 166.9% | 100.0% | 37.5% (100.0%) | 0.60 | 3 |
| S182-C5-92f3648d | 48 | triangular | 1 in 256 | fills | 97.9% | 168.8% | 97.2% | 169.4% | 95.8% | 41.7% (95.8%) | 1.74 | 3 |
| S182-C5-G229 | 7 | triangular | 1 in 256 | fills | 62.8% | 145.9% | 62.4% | 143.4% | 6.2% | 33.3% (64.6%) | -2.65 |  |
| S182-C5-G343 | 11 | triangular | 1 in 256 | fills | 89.8% | 77.4% | 89.4% | 77.9% | 50.0% | 35.4% (87.5%) | 1.02 |  |
| S182-C5-G358 | 13 | triangular | 1 in 256 | fills | 78.5% | 188.1% | 77.3% | 189.3% | 22.9% | 39.6% (77.1%) | 3.02 | 3 |
| S182-C5-G427 | 92 | triangular | 1 in 256 | fills | 67.9% | 197.7% | 67.4% | 194.5% | 4.2% | 31.2% (68.8%) | -3.44 | 1 |
| S182-C5-G463 | 14 | triangular | 1 in 256 | fills | 67.6% | 104.8% | 67.7% | 105.8% | 43.8% | 31.2% (64.6%) | 1.22 |  |
| S182-C5-G517 | 17 | triangular | 1 in 256 | fills | 95.7% | 171.0% | 95.3% | 171.3% | 95.8% | 45.8% (97.9%) | 0.95 | 3 |
| S182-C5-G571 | 68 | triangular | 1 in 256 | fills | 64.5% | 148.4% | 63.0% | 146.8% | 10.4% | 22.9% (64.6%) | -0.12 |  |
| S182-C5-G607 | 93 | triangular | 1 in 256 | fills | 93.6% | 173.1% | 92.6% | 174.1% | 100.0% | 35.4% (91.7%) | 2.70 | 3 |
| S184-Z21-G0 | 22 | triangular | 1 in 256 | fills | 72.9% | 192.9% | 66.5% | 186.5% | 18.8% | 22.9% (81.2%) | 0.08 | 2 |
| S178-C11-G379 | 39 | bcc | 1 in 16 | loses | 0.2% | 99.8% | 0.3% | 99.7% | 0.2% | 0.2% (0.2%) | -0.01 |  |
| S178-C11-G97 | 33 | bcc | 1 in 16 | loses | 0.2% | 87.2% | 0.2% | 87.3% | 0.3% | 0.2% (0.1%) | 0.01 |  |
| S178-C11-e3d10515 | 36 | bcc | 1 in 16 | loses | 6.3% | 43.9% | 5.3% | 45.0% | 0.5% | 0.2% (6.0%) | 0.16 |  |
| S181-C5-02c582c1 | 9 | bcc | 1 in 16 | loses | 43.8% | 156.2% | 39.0% | 161.0% | 30.8% | 3.0% (42.9%) | 0.78 | 3 |
| S181-C5-429aae60 | 24 | bcc | 1 in 16 | loses | 0.0% | 25.0% | 0.0% | 25.0% | 0.0% | 0.0% (0.1%) | 0.00 |  |
| S181-C5-88457254 | 29 | bcc | 1 in 16 | loses | 0.0% | 25.1% | 0.0% | 25.1% | 0.1% | 0.1% (0.0%) | -0.00 |  |
| S181-C5-95a442a1 | 30 | bcc | 1 in 16 | loses | 1.1% | 41.6% | 1.0% | 42.0% | 0.2% | 0.0% (1.0%) | 0.04 |  |
| S181-C5-G178 | 49 | bcc | 1 in 16 | loses | 5.8% | 58.9% | 6.1% | 58.6% | 3.2% | 0.0% (6.0%) | -0.05 |  |
| S182-C5-2ebea953 | 87 | bcc | 1 in 16 | loses | 0.7% | 99.3% | 10.0% | 89.9% | 1.0% | 0.5% (1.0%) | -1.49 |  |
| S182-C5-G166 | 6 | bcc | 1 in 16 | loses | 0.1% | 26.3% | 0.1% | 26.3% | 0.1% | 0.1% (0.0%) | -0.00 |  |
| S182-C5-G646 | 32 | bcc | 1 in 16 | loses | 0.0% | 2.5% | 0.0% | 2.1% | 0.0% | 0.0% (0.0%) | -0.04 |  |
| S182-C5-G673 | 25 | bcc | 1 in 16 | loses | 7.7% | 15.8% | 7.1% | 16.5% | 15.6% | 0.3% (7.0%) | 0.10 |  |
| S178-C11-G379 | 39 | bcc | 1 in 256 | loses | 0.2% | 99.8% | 0.2% | 99.8% | 0.0% | 0.0% (0.0%) | -0.10 |  |
| S178-C11-G97 | 33 | bcc | 1 in 256 | loses | 0.2% | 87.2% | 0.2% | 87.2% | 0.0% | 0.0% (0.0%) | -0.06 |  |
| S178-C11-e3d10515 | 36 | bcc | 1 in 256 | loses | 6.3% | 43.9% | 6.7% | 43.6% | 0.0% | 0.0% (6.2%) | -0.95 |  |
| S181-C5-02c582c1 | 9 | bcc | 1 in 256 | loses | 43.8% | 156.2% | 43.9% | 156.1% | 31.2% | 1.6% (35.9%) | -0.18 | 3 |
| S181-C5-429aae60 | 24 | bcc | 1 in 256 | loses | 0.0% | 25.0% | 0.0% | 25.0% | 0.0% | 0.0% (0.0%) | 0.01 |  |
| S181-C5-88457254 | 29 | bcc | 1 in 256 | loses | 0.0% | 25.1% | 0.0% | 25.1% | 0.0% | 0.0% (0.0%) | -0.01 |  |
| S181-C5-95a442a1 | 30 | bcc | 1 in 256 | loses | 1.1% | 41.6% | 1.2% | 41.2% | 0.0% | 0.0% (1.6%) | -0.54 |  |
| S181-C5-G178 | 49 | bcc | 1 in 256 | loses | 5.8% | 58.9% | 6.6% | 58.4% | 1.6% | 0.0% (4.7%) | -1.73 |  |
| S182-C5-2ebea953 | 87 | bcc | 1 in 256 | loses | 0.7% | 99.3% | 1.0% | 98.9% | 0.0% | 0.0% (0.0%) | -0.76 |  |
| S182-C5-G166 | 6 | bcc | 1 in 256 | loses | 0.1% | 26.3% | 0.0% | 26.4% | 0.0% | 0.0% (0.0%) | 0.12 |  |
| S182-C5-G646 | 32 | bcc | 1 in 256 | loses | 0.0% | 2.5% | 0.0% | 2.4% | 0.0% | 0.0% (0.0%) | -0.17 |  |
| S182-C5-G673 | 25 | bcc | 1 in 256 | loses | 7.7% | 15.8% | 7.6% | 16.1% | 17.2% | 0.0% (7.8%) | 0.53 |  |
| S178-C11-G379 | 39 | cubic | 1 in 16 | loses | 0.2% | 99.8% | 0.2% | 99.8% | 0.3% | 0.1% (0.1%) | -0.01 |  |
| S178-C11-G520 | 37 | cubic | 1 in 16 | loses | 6.1% | 1.5% | 3.0% | 1.5% | 0.1% | 0.0% (5.9%) | 0.25 |  |
| S178-C11-G667 | 42 | cubic | 1 in 16 | loses | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% (0.0%) | 0.00 |  |
| S178-C11-G97 | 33 | cubic | 1 in 16 | loses | 0.1% | 99.9% | 0.1% | 116.4% | 0.3% | 0.3% (0.0%) | 1.32 |  |
| S178-C11-e3d10515 | 36 | cubic | 1 in 16 | loses | 28.3% | 39.1% | 22.3% | 44.9% | 1.0% | 0.0% (25.1%) | 0.94 |  |
| S181-C5-02c582c1 | 9 | cubic | 1 in 16 | loses | 40.0% | 226.7% | 36.6% | 230.1% | 31.6% | 2.5% (41.9%) | 0.55 | 3 |
| S181-C5-0f6fa892 | 53 | cubic | 1 in 16 | loses | 6.8% | 19.5% | 5.4% | 20.5% | 1.9% | 0.0% (6.6%) | 0.18 |  |
| S181-C5-429aae60 | 24 | cubic | 1 in 16 | loses | 0.1% | 33.4% | 0.0% | 33.4% | 0.0% | 0.0% (0.0%) | 0.00 |  |
| S181-C5-88457254 | 29 | cubic | 1 in 16 | loses | 0.1% | 33.4% | 0.1% | 33.4% | 0.1% | 0.0% (0.1%) | -0.00 |  |
| S181-C5-95a442a1 | 30 | cubic | 1 in 16 | loses | 0.7% | 48.1% | 0.7% | 46.1% | 0.5% | 0.0% (0.7%) | -0.16 |  |
| S181-C5-G178 | 49 | cubic | 1 in 16 | loses | 26.1% | 60.1% | 22.5% | 63.6% | 10.8% | 0.9% (25.4%) | 0.57 |  |
| S182-C5-2ebea953 | 87 | cubic | 1 in 16 | loses | 0.2% | 99.8% | 3.3% | 96.6% | 0.4% | 0.1% (0.1%) | -0.51 |  |
| S182-C5-G166 | 6 | cubic | 1 in 16 | loses | 0.1% | 35.3% | 0.1% | 35.0% | 0.1% | 0.1% (0.0%) | -0.03 |  |
| S182-C5-G646 | 32 | cubic | 1 in 16 | loses | 0.0% | 4.2% | 0.0% | 2.9% | 0.0% | 0.0% (0.0%) | -0.10 |  |
| S182-C5-G673 | 25 | cubic | 1 in 16 | loses | 10.0% | 21.6% | 9.8% | 21.8% | 17.2% | 0.0% (9.6%) | 0.04 |  |
| S178-C11-G379 | 39 | cubic | 1 in 256 | loses | 0.2% | 99.8% | 0.1% | 99.8% | 0.0% | 0.0% (0.0%) | -0.01 |  |
| S178-C11-G520 | 37 | cubic | 1 in 256 | loses | 6.1% | 1.5% | 5.0% | 1.5% | 0.0% | 0.0% (8.3%) | 1.55 |  |
| S178-C11-G667 | 42 | cubic | 1 in 256 | loses | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% (0.0%) | 0.00 |  |
| S178-C11-G97 | 33 | cubic | 1 in 256 | loses | 0.1% | 99.9% | 0.1% | 100.0% | 0.0% | 0.0% (0.0%) | 0.08 |  |
| S178-C11-e3d10515 | 36 | cubic | 1 in 256 | loses | 28.3% | 39.1% | 28.4% | 39.0% | 0.0% | 0.0% (27.1%) | -0.22 |  |
| S181-C5-02c582c1 | 9 | cubic | 1 in 256 | loses | 40.0% | 226.7% | 39.8% | 226.8% | 25.0% | 4.2% (35.4%) | 0.47 | 3 |
| S181-C5-0f6fa892 | 53 | cubic | 1 in 256 | loses | 6.8% | 19.5% | 6.2% | 19.6% | 2.1% | 0.0% (6.2%) | 0.88 |  |
| S181-C5-429aae60 | 24 | cubic | 1 in 256 | loses | 0.1% | 33.4% | 0.1% | 33.4% | 0.0% | 0.0% (0.0%) | 0.04 |  |
| S181-C5-88457254 | 29 | cubic | 1 in 256 | loses | 0.1% | 33.4% | 0.1% | 33.4% | 0.0% | 0.0% (0.0%) | -0.06 |  |
| S181-C5-95a442a1 | 30 | cubic | 1 in 256 | loses | 0.7% | 48.1% | 0.8% | 50.4% | 0.0% | 0.0% (0.0%) | 2.84 |  |
| S181-C5-G178 | 49 | cubic | 1 in 256 | loses | 26.1% | 60.1% | 25.9% | 60.4% | 14.6% | 0.0% (27.1%) | 0.72 |  |
| S182-C5-2ebea953 | 87 | cubic | 1 in 256 | loses | 0.2% | 99.8% | 0.3% | 99.6% | 0.0% | 0.0% (0.0%) | -0.37 |  |
| S182-C5-G166 | 6 | cubic | 1 in 256 | loses | 0.1% | 35.3% | 0.1% | 35.0% | 0.0% | 0.0% (0.0%) | -0.40 |  |
| S182-C5-G646 | 32 | cubic | 1 in 256 | loses | 0.0% | 4.2% | 0.0% | 5.8% | 0.0% | 0.0% (0.0%) | 2.15 |  |
| S182-C5-G673 | 25 | cubic | 1 in 256 | loses | 10.0% | 21.6% | 10.1% | 21.6% | 18.8% | 0.0% (12.5%) | -0.22 |  |
| S178-C11-G1072 | 85 | fcc | 1 in 16 | loses | 23.6% | 4.5% | 14.5% | 6.8% | 3.2% | 0.7% (23.3%) | 0.91 |  |
| S178-C11-G379 | 39 | fcc | 1 in 16 | loses | 0.3% | 99.7% | 0.3% | 91.4% | 0.1% | 0.3% (0.4%) | -0.67 |  |
| S178-C11-G520 | 37 | fcc | 1 in 16 | loses | 0.3% | 0.2% | 0.4% | 0.3% | 0.0% | 0.1% (0.5%) | 0.01 |  |
| S178-C11-G820 | 16 | fcc | 1 in 16 | loses | 36.7% | 73.9% | 23.6% | 39.1% | 1.4% | 10.0% (37.3%) | -1.73 |  |
| S178-C11-G97 | 33 | fcc | 1 in 16 | loses | 0.3% | 73.6% | 0.2% | 66.4% | 0.1% | 0.2% (0.3%) | -0.57 |  |
| S178-C11-e3d10515 | 36 | fcc | 1 in 16 | loses | 0.9% | 32.6% | 0.8% | 32.7% | 0.2% | 0.1% (0.9%) | 0.03 |  |
| S181-C5-429aae60 | 24 | fcc | 1 in 16 | loses | 0.1% | 16.7% | 0.1% | 16.7% | 0.0% | 0.1% (0.0%) | -0.00 |  |
| S181-C5-88457254 | 29 | fcc | 1 in 16 | loses | 0.0% | 16.7% | 0.1% | 16.7% | 0.0% | 0.0% (0.0%) | -0.00 |  |
| S181-C5-G178 | 49 | fcc | 1 in 16 | loses | 13.5% | 29.5% | 12.3% | 30.8% | 4.0% | 2.1% (13.8%) | 0.21 |  |
| S181-C5-G229 | 43 | fcc | 1 in 16 | loses | 47.3% | 17.4% | 38.4% | 25.6% | 1.4% | 8.3% (47.1%) | 1.37 |  |
| S181-C5-G247 | 44 | fcc | 1 in 16 | loses | 34.9% | 23.3% | 28.3% | 30.0% | 3.8% | 1.3% (35.5%) | 1.06 |  |
| S182-C5-G229 | 7 | fcc | 1 in 16 | loses | 35.6% | 51.9% | 32.5% | 53.0% | 4.2% | 18.9% (35.0%) | 0.33 |  |
| S182-C5-G358 | 13 | fcc | 1 in 16 | loses | 40.9% | 75.9% | 38.1% | 74.1% | 1.5% | 22.0% (41.9%) | 0.07 |  |
| S182-C5-G439 | 98 | fcc | 1 in 16 | loses | 49.5% | 14.3% | 42.4% | 20.2% | 3.3% | 6.5% (48.5%) | 1.04 |  |
| S182-C5-G463 | 14 | fcc | 1 in 16 | loses | 42.6% | 14.1% | 30.0% | 23.9% | 3.1% | 4.2% (41.9%) | 1.78 |  |
| S182-C5-G526 | 46 | fcc | 1 in 16 | loses | 9.3% | 1.0% | 6.9% | 0.9% | 0.6% | 0.4% (10.0%) | 0.19 |  |
| S182-C5-G571 | 68 | fcc | 1 in 16 | loses | 18.3% | 8.7% | 9.9% | 3.0% | 0.5% | 1.4% (18.4%) | 0.22 |  |
| S182-C5-G616 | 40 | fcc | 1 in 16 | loses | 20.3% | 2.5% | 13.2% | 1.8% | 0.5% | 0.3% (20.5%) | 0.51 |  |
| S182-C5-G646 | 32 | fcc | 1 in 16 | loses | 0.0% | 2.3% | 0.0% | 1.9% | 0.0% | 0.0% (0.0%) | -0.04 |  |
| S182-C5-G673 | 25 | fcc | 1 in 16 | loses | 6.9% | 8.8% | 6.1% | 9.6% | 14.9% | 1.4% (6.0%) | 0.12 |  |
| S182-C5-G79 | 35 | fcc | 1 in 16 | loses | 28.8% | 29.8% | 24.1% | 34.5% | 3.8% | 0.3% (29.0%) | 0.75 |  |
| S183-Z8-G0 | 8 | fcc | 1 in 16 | loses | 45.4% | 18.8% | 42.6% | 12.4% | 70.2% | 9.4% (45.4%) | -0.28 |  |
| S184-Z21-G0 | 22 | fcc | 1 in 16 | loses | 23.8% | 18.7% | 12.4% | 6.0% | 1.0% | 2.4% (23.9%) | -0.10 |  |
| S178-C11-G1072 | 85 | fcc | 1 in 256 | loses | 23.6% | 4.5% | 23.0% | 4.3% | 8.3% | 1.0% (21.9%) | 0.50 |  |
| S178-C11-G379 | 39 | fcc | 1 in 256 | loses | 0.3% | 99.7% | 0.3% | 99.7% | 0.0% | 0.0% (0.0%) | -0.10 |  |
| S178-C11-G520 | 37 | fcc | 1 in 256 | loses | 0.3% | 0.2% | 0.4% | 0.2% | 0.0% | 0.0% (1.0%) | 0.01 |  |
| S178-C11-G820 | 16 | fcc | 1 in 256 | loses | 36.7% | 73.9% | 36.0% | 71.4% | 3.1% | 12.5% (35.4%) | -2.27 |  |
| S178-C11-G97 | 33 | fcc | 1 in 256 | loses | 0.3% | 73.6% | 0.3% | 73.8% | 0.0% | 0.0% (1.0%) | 0.36 |  |
| S178-C11-e3d10515 | 36 | fcc | 1 in 256 | loses | 0.9% | 32.6% | 1.0% | 32.6% | 0.0% | 0.0% (0.0%) | -0.00 |  |
| S181-C5-429aae60 | 24 | fcc | 1 in 256 | loses | 0.1% | 16.7% | 0.1% | 16.7% | 0.0% | 0.0% (0.0%) | -0.03 |  |
| S181-C5-88457254 | 29 | fcc | 1 in 256 | loses | 0.0% | 16.7% | 0.1% | 16.7% | 0.0% | 0.0% (0.0%) | -0.04 |  |
| S181-C5-G178 | 49 | fcc | 1 in 256 | loses | 13.5% | 29.5% | 13.4% | 29.6% | 7.3% | 5.2% (13.5%) | 0.45 |  |
| S181-C5-G229 | 43 | fcc | 1 in 256 | loses | 47.3% | 17.4% | 47.2% | 17.7% | 2.1% | 9.4% (46.9%) | 0.50 |  |
| S181-C5-G247 | 44 | fcc | 1 in 256 | loses | 34.9% | 23.3% | 34.2% | 24.1% | 4.2% | 2.1% (33.3%) | 1.92 |  |
| S182-C5-G229 | 7 | fcc | 1 in 256 | loses | 35.6% | 51.9% | 35.6% | 52.0% | 3.1% | 24.0% (33.3%) | 0.10 |  |
| S182-C5-G358 | 13 | fcc | 1 in 256 | loses | 40.9% | 75.9% | 41.4% | 78.5% | 3.1% | 18.8% (39.6%) | 2.67 |  |
| S182-C5-G439 | 98 | fcc | 1 in 256 | loses | 49.5% | 14.3% | 49.0% | 14.9% | 5.2% | 7.3% (43.8%) | 1.60 |  |
| S182-C5-G463 | 14 | fcc | 1 in 256 | loses | 42.6% | 14.1% | 41.7% | 14.4% | 9.4% | 10.4% (43.8%) | 1.49 |  |
| S182-C5-G526 | 46 | fcc | 1 in 256 | loses | 9.3% | 1.0% | 9.4% | 0.9% | 0.0% | 0.0% (8.3%) | -0.24 |  |
| S182-C5-G571 | 68 | fcc | 1 in 256 | loses | 18.3% | 8.7% | 18.1% | 8.2% | 2.1% | 7.3% (17.7%) | -0.38 |  |
| S182-C5-G616 | 40 | fcc | 1 in 256 | loses | 20.3% | 2.5% | 19.8% | 2.5% | 0.0% | 1.0% (19.8%) | 0.63 |  |
| S182-C5-G646 | 32 | fcc | 1 in 256 | loses | 0.0% | 2.3% | 0.0% | 3.1% | 0.0% | 0.0% (0.0%) | 0.93 |  |
| S182-C5-G673 | 25 | fcc | 1 in 256 | loses | 6.9% | 8.8% | 7.0% | 8.9% | 14.6% | 1.0% (8.3%) | 0.00 |  |
| S182-C5-G79 | 35 | fcc | 1 in 256 | loses | 28.8% | 29.8% | 27.5% | 31.1% | 3.1% | 1.0% (32.3%) | 3.34 |  |
| S183-Z8-G0 | 8 | fcc | 1 in 256 | loses | 45.4% | 18.8% | 45.4% | 18.2% | 75.0% | 14.6% (52.1%) | -0.68 |  |
| S184-Z21-G0 | 22 | fcc | 1 in 256 | loses | 23.8% | 18.7% | 22.4% | 16.5% | 1.0% | 7.3% (24.0%) | -1.13 |  |
| S178-C11-G379 | 39 | square | 1 in 16 | loses | 0.1% | 99.9% | 0.1% | 98.0% | 0.0% | 0.0% (0.0%) | -0.15 |  |
| S178-C11-G520 | 37 | square | 1 in 16 | loses | 33.9% | 1.7% | 22.5% | 1.9% | 0.0% | 0.0% (34.2%) | 0.93 |  |
| S178-C11-G667 | 42 | square | 1 in 16 | loses | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% (0.0%) | 0.00 |  |
| S178-C11-G97 | 33 | square | 1 in 16 | loses | 0.2% | 149.9% | 0.2% | 149.8% | 0.2% | 0.2% (0.0%) | -0.01 |  |
| S181-C5-02c582c1 | 9 | square | 1 in 16 | loses | 40.8% | 359.2% | 37.5% | 362.5% | 31.2% | 4.3% (41.6%) | 0.52 | 3 |
| S181-C5-0f6fa892 | 53 | square | 1 in 16 | loses | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% (0.0%) | 0.00 |  |
| S181-C5-429aae60 | 24 | square | 1 in 16 | loses | 0.0% | 50.1% | 0.1% | 50.1% | 0.0% | 0.0% (0.0%) | 0.00 |  |
| S181-C5-88457254 | 29 | square | 1 in 16 | loses | 0.1% | 50.1% | 0.1% | 50.2% | 0.0% | 0.2% (0.0%) | 0.01 |  |
| S181-C5-95a442a1 | 30 | square | 1 in 16 | loses | 18.1% | 235.0% | 17.4% | 238.3% | 5.3% | 1.4% (17.8%) | 0.32 |  |
| S181-C5-G265 | 55 | square | 1 in 16 | loses | 32.5% | 9.7% | 29.4% | 13.7% | 28.3% | 0.0% (31.8%) | 0.56 |  |
| S182-C5-2ebea953 | 87 | square | 1 in 16 | loses | 0.1% | 99.9% | 1.3% | 98.1% | 0.4% | 0.2% (0.0%) | -0.24 |  |
| S182-C5-G166 | 6 | square | 1 in 16 | loses | 0.1% | 52.8% | 0.0% | 52.4% | 0.0% | 0.0% (0.0%) | -0.02 |  |
| S182-C5-G427 | 92 | square | 1 in 16 | loses | 38.7% | 196.8% | 28.9% | 204.0% | 5.3% | 0.6% (39.1%) | 1.36 |  |
| S182-C5-G607 | 93 | square | 1 in 16 | loses | 34.4% | 34.7% | 25.3% | 43.6% | 0.6% | 0.0% (34.4%) | 1.44 |  |
| S182-C5-G646 | 32 | square | 1 in 16 | loses | 0.0% | 5.4% | 0.0% | 3.2% | 0.0% | 0.0% (0.0%) | -0.17 |  |
| S182-C5-G673 | 25 | square | 1 in 16 | loses | 17.0% | 30.7% | 16.2% | 31.5% | 22.7% | 0.0% (16.8%) | 0.13 |  |
| S178-C11-G379 | 39 | square | 1 in 256 | loses | 0.1% | 99.9% | 0.1% | 99.8% | 0.0% | 0.0% (0.0%) | -0.04 |  |
| S178-C11-G520 | 37 | square | 1 in 256 | loses | 33.9% | 1.7% | 32.6% | 1.5% | 0.0% | 0.0% (31.2%) | 1.33 |  |
| S178-C11-G667 | 42 | square | 1 in 256 | loses | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% (0.0%) | 0.00 |  |
| S178-C11-G97 | 33 | square | 1 in 256 | loses | 0.2% | 149.9% | 0.2% | 149.9% | 0.0% | 0.0% (0.0%) | -0.05 |  |
| S181-C5-02c582c1 | 9 | square | 1 in 256 | loses | 40.8% | 359.2% | 40.9% | 359.1% | 34.4% | 9.4% (34.4%) | -0.32 | 3 |
| S181-C5-0f6fa892 | 53 | square | 1 in 256 | loses | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% (0.0%) | 0.00 |  |
| S181-C5-429aae60 | 24 | square | 1 in 256 | loses | 0.0% | 50.1% | 0.0% | 50.1% | 0.0% | 0.0% (0.0%) | 0.09 |  |
| S181-C5-88457254 | 29 | square | 1 in 256 | loses | 0.1% | 50.1% | 0.1% | 50.1% | 0.0% | 0.0% (0.0%) | 0.06 |  |
| S181-C5-95a442a1 | 30 | square | 1 in 256 | loses | 18.1% | 235.0% | 19.1% | 255.0% | 6.2% | 0.0% (21.9%) | 24.22 |  |
| S181-C5-G265 | 55 | square | 1 in 256 | loses | 32.5% | 9.7% | 31.8% | 10.7% | 31.2% | 0.0% (34.4%) | 2.10 |  |
| S182-C5-2ebea953 | 87 | square | 1 in 256 | loses | 0.1% | 99.9% | 0.1% | 99.8% | 0.0% | 0.0% (0.0%) | -0.04 |  |
| S182-C5-G166 | 6 | square | 1 in 256 | loses | 0.1% | 52.8% | 0.1% | 52.7% | 0.0% | 0.0% (0.0%) | -0.10 |  |
| S182-C5-G427 | 92 | square | 1 in 256 | loses | 38.7% | 196.8% | 37.3% | 199.3% | 6.2% | 0.0% (28.1%) | 5.02 |  |
| S182-C5-G607 | 93 | square | 1 in 256 | loses | 34.4% | 34.7% | 34.2% | 35.3% | 0.0% | 0.0% (40.6%) | 1.00 |  |
| S182-C5-G646 | 32 | square | 1 in 256 | loses | 0.0% | 5.4% | 0.0% | 3.8% | 0.0% | 0.0% (0.0%) | -2.05 |  |
| S182-C5-G673 | 25 | square | 1 in 256 | loses | 17.0% | 30.7% | 17.1% | 30.8% | 34.4% | 0.0% (25.0%) | 0.05 |  |
| S178-C11-G1072 | 85 | tesseract | 1 in 16 | loses | 48.3% | 2.0% | 31.5% | 8.0% | 10.7% | 0.0% (48.8%) | 1.82 |  |
| S178-C11-G379 | 39 | tesseract | 1 in 16 | loses | 0.2% | 99.8% | 0.2% | 99.8% | 0.1% | 0.2% (0.2%) | 0.00 |  |
| S178-C11-G520 | 37 | tesseract | 1 in 16 | loses | 1.4% | 0.9% | 1.0% | 0.6% | 0.0% | 0.0% (1.9%) | 0.01 |  |
| S178-C11-G667 | 42 | tesseract | 1 in 16 | loses | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% (0.0%) | 0.00 |  |
| S178-C11-G820 | 16 | tesseract | 1 in 16 | loses | 26.2% | 1.8% | 17.5% | 1.8% | 0.8% | 0.0% (27.3%) | 0.70 |  |
| S178-C11-G97 | 33 | tesseract | 1 in 16 | loses | 0.2% | 87.3% | 0.2% | 87.3% | 0.1% | 0.2% (0.1%) | -0.00 |  |
| S178-C11-e3d10515 | 36 | tesseract | 1 in 16 | loses | 6.0% | 44.3% | 5.0% | 45.2% | 0.4% | 0.1% (6.0%) | 0.16 |  |
| S181-C5-02c582c1 | 9 | tesseract | 1 in 16 | loses | 37.6% | 162.4% | 33.6% | 166.4% | 28.4% | 1.8% (37.6%) | 0.65 | 3 |
| S181-C5-429aae60 | 24 | tesseract | 1 in 16 | loses | 0.0% | 25.0% | 0.0% | 25.1% | 0.0% | 0.0% (0.0%) | 0.00 |  |
| S181-C5-88457254 | 29 | tesseract | 1 in 16 | loses | 0.0% | 25.1% | 0.1% | 25.1% | 0.0% | 0.0% (0.0%) | 0.00 |  |
| S181-C5-95a442a1 | 30 | tesseract | 1 in 16 | loses | 0.2% | 35.4% | 0.2% | 36.0% | 0.3% | 0.2% (0.2%) | 0.05 |  |
| S181-C5-G178 | 49 | tesseract | 1 in 16 | loses | 4.3% | 60.6% | 4.4% | 60.4% | 2.9% | 0.2% (4.6%) | -0.03 |  |
| S182-C5-2ebea953 | 87 | tesseract | 1 in 16 | loses | 0.7% | 99.3% | 5.8% | 94.2% | 1.0% | 0.3% (0.4%) | -0.81 |  |
| S182-C5-G166 | 6 | tesseract | 1 in 16 | loses | 0.1% | 26.3% | 0.0% | 26.3% | 0.0% | 0.0% (0.1%) | 0.00 |  |
| S182-C5-G526 | 46 | tesseract | 1 in 16 | loses | 29.6% | 1.6% | 20.7% | 1.5% | 0.8% | 0.0% (29.3%) | 0.71 |  |
| S182-C5-G571 | 68 | tesseract | 1 in 16 | loses | 14.2% | 0.3% | 10.0% | 0.5% | 0.8% | 0.0% (13.9%) | 0.35 |  |
| S182-C5-G616 | 40 | tesseract | 1 in 16 | loses | 20.9% | 2.6% | 14.4% | 2.7% | 0.7% | 0.1% (20.0%) | 0.53 |  |
| S182-C5-G646 | 32 | tesseract | 1 in 16 | loses | 0.0% | 2.7% | 0.0% | 2.8% | 0.0% | 0.0% (0.0%) | 0.01 |  |
| S182-C5-G673 | 25 | tesseract | 1 in 16 | loses | 8.6% | 14.8% | 8.2% | 15.2% | 11.0% | 0.0% (8.0%) | 0.08 |  |
| S184-Z21-G0 | 22 | tesseract | 1 in 16 | loses | 16.7% | 0.7% | 12.4% | 0.6% | 0.4% | 0.0% (16.0%) | 0.34 |  |
| S178-C11-G1072 | 85 | tesseract | 1 in 256 | loses | 48.3% | 2.0% | 47.3% | 2.2% | 20.3% | 0.0% (50.0%) | 1.38 |  |
| S178-C11-G379 | 39 | tesseract | 1 in 256 | loses | 0.2% | 99.8% | 0.2% | 99.7% | 0.0% | 0.0% (0.0%) | -0.03 |  |
| S178-C11-G520 | 37 | tesseract | 1 in 256 | loses | 1.4% | 0.9% | 1.2% | 0.8% | 0.0% | 0.0% (0.0%) | 0.15 |  |
| S178-C11-G667 | 42 | tesseract | 1 in 256 | loses | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% (0.0%) | 0.00 |  |
| S178-C11-G820 | 16 | tesseract | 1 in 256 | loses | 26.2% | 1.8% | 25.0% | 1.7% | 1.6% | 0.0% (28.1%) | 1.43 |  |
| S178-C11-G97 | 33 | tesseract | 1 in 256 | loses | 0.2% | 87.3% | 0.1% | 87.3% | 0.0% | 0.0% (0.0%) | 0.06 |  |
| S178-C11-e3d10515 | 36 | tesseract | 1 in 256 | loses | 6.0% | 44.3% | 6.3% | 44.0% | 1.6% | 0.0% (6.2%) | -0.81 |  |
| S181-C5-02c582c1 | 9 | tesseract | 1 in 256 | loses | 37.6% | 162.4% | 36.4% | 163.6% | 29.7% | 1.6% (35.9%) | 3.16 | 3 |
| S181-C5-429aae60 | 24 | tesseract | 1 in 256 | loses | 0.0% | 25.0% | 0.0% | 25.0% | 0.0% | 0.0% (0.0%) | -0.01 |  |
| S181-C5-88457254 | 29 | tesseract | 1 in 256 | loses | 0.0% | 25.1% | 0.1% | 25.0% | 0.0% | 0.0% (0.0%) | -0.13 |  |
| S181-C5-95a442a1 | 30 | tesseract | 1 in 256 | loses | 0.2% | 35.4% | 0.2% | 36.2% | 0.0% | 0.0% (0.0%) | 1.04 |  |
| S181-C5-G178 | 49 | tesseract | 1 in 256 | loses | 4.3% | 60.6% | 4.5% | 60.4% | 1.6% | 0.0% (7.8%) | -0.49 |  |
| S182-C5-2ebea953 | 87 | tesseract | 1 in 256 | loses | 0.7% | 99.3% | 0.8% | 99.2% | 0.0% | 0.0% (0.0%) | -0.15 |  |
| S182-C5-G166 | 6 | tesseract | 1 in 256 | loses | 0.1% | 26.3% | 0.0% | 26.4% | 0.0% | 0.0% (0.0%) | 0.13 |  |
| S182-C5-G526 | 46 | tesseract | 1 in 256 | loses | 29.6% | 1.6% | 29.3% | 1.6% | 1.6% | 0.0% (26.6%) | 0.37 |  |
| S182-C5-G571 | 68 | tesseract | 1 in 256 | loses | 14.2% | 0.3% | 13.8% | 0.3% | 0.0% | 0.0% (14.1%) | 0.40 |  |
| S182-C5-G616 | 40 | tesseract | 1 in 256 | loses | 20.9% | 2.6% | 20.7% | 2.8% | 1.6% | 0.0% (14.1%) | 0.49 |  |
| S182-C5-G646 | 32 | tesseract | 1 in 256 | loses | 0.0% | 2.7% | 0.0% | 2.7% | 0.0% | 0.0% (0.0%) | 0.03 |  |
| S182-C5-G673 | 25 | tesseract | 1 in 256 | loses | 8.6% | 14.8% | 8.5% | 14.9% | 10.9% | 0.0% (6.2%) | 0.28 |  |
| S184-Z21-G0 | 22 | tesseract | 1 in 256 | loses | 16.7% | 0.7% | 16.9% | 1.1% | 0.0% | 0.0% (15.6%) | 0.29 |  |
| S178-C11-G1072 | 85 | triangular | 1 in 16 | loses | 32.4% | 2.1% | 27.1% | 2.7% | 2.6% | 0.1% (32.4%) | 0.48 |  |
| S178-C11-G520 | 37 | triangular | 1 in 16 | loses | 1.4% | 0.7% | 1.4% | 0.6% | 0.1% | 0.9% (1.2%) | -0.00 |  |
| S178-C11-G667 | 42 | triangular | 1 in 16 | loses | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% (0.0%) | 0.00 |  |
| S178-C11-e3d10515 | 36 | triangular | 1 in 16 | loses | 12.3% | 54.7% | 10.3% | 56.8% | 0.7% | 0.0% (12.1%) | 0.33 |  |
| S181-C5-0f6fa892 | 53 | triangular | 1 in 16 | loses | 32.1% | 221.4% | 49.9% | 214.2% | 69.3% | 16.8% (32.9%) | -1.99 | 2 |
| S181-C5-429aae60 | 24 | triangular | 1 in 16 | loses | 0.0% | 33.4% | 0.1% | 33.4% | 0.1% | 0.0% (0.0%) | -0.00 |  |
| S181-C5-88457254 | 29 | triangular | 1 in 16 | loses | 0.1% | 33.4% | 0.0% | 33.5% | 0.1% | 0.0% (0.1%) | 0.01 |  |
| S181-C5-G247 | 44 | triangular | 1 in 16 | loses | 35.7% | 64.3% | 33.9% | 66.0% | 4.7% | 3.4% (35.0%) | 0.29 |  |
| S181-C5-G265 | 55 | triangular | 1 in 16 | loses | 10.3% | 9.8% | 14.6% | 11.6% | 23.3% | 0.0% (10.7%) | -0.20 |  |
| S182-C5-G145 | 64 | triangular | 1 in 16 | loses | 39.0% | 61.0% | 34.4% | 82.2% | 9.1% | 7.3% (38.5%) | 2.05 |  |
| S182-C5-G361 | 61 | triangular | 1 in 16 | loses | 37.3% | 62.7% | 32.0% | 67.9% | 4.8% | 4.7% (36.6%) | 0.84 |  |
| S182-C5-G409 | 83 | triangular | 1 in 16 | loses | 28.7% | 71.3% | 18.0% | 81.9% | 2.7% | 1.6% (26.8%) | 1.70 |  |
| S182-C5-G526 | 46 | triangular | 1 in 16 | loses | 22.0% | 2.1% | 18.3% | 1.7% | 1.2% | 1.2% (22.7%) | 0.27 |  |
| S182-C5-G79 | 35 | triangular | 1 in 16 | loses | 32.5% | 84.7% | 29.4% | 87.8% | 6.5% | 1.0% (32.4%) | 0.50 |  |
| S178-C11-G1072 | 85 | triangular | 1 in 256 | loses | 32.4% | 2.1% | 32.7% | 2.1% | 4.2% | 0.0% (35.4%) | -0.32 |  |
| S178-C11-G520 | 37 | triangular | 1 in 256 | loses | 1.4% | 0.7% | 1.4% | 0.5% | 0.0% | 0.0% (2.1%) | -0.12 |  |
| S178-C11-G667 | 42 | triangular | 1 in 256 | loses | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% (0.0%) | 0.00 |  |
| S178-C11-e3d10515 | 36 | triangular | 1 in 256 | loses | 12.3% | 54.7% | 12.0% | 55.1% | 0.0% | 0.0% (8.3%) | 0.90 |  |
| S181-C5-0f6fa892 | 53 | triangular | 1 in 256 | loses | 32.1% | 221.4% | 0.0% | 0.0% | 0.0% | 0.0% (41.7%) | -242.25 | 2 |
| S181-C5-429aae60 | 24 | triangular | 1 in 256 | loses | 0.0% | 33.4% | 0.1% | 33.4% | 0.0% | 0.0% (0.0%) | -0.03 |  |
| S181-C5-88457254 | 29 | triangular | 1 in 256 | loses | 0.1% | 33.4% | 0.0% | 33.4% | 0.0% | 0.0% (0.0%) | 0.05 |  |
| S181-C5-G247 | 44 | triangular | 1 in 256 | loses | 35.7% | 64.3% | 36.1% | 63.8% | 4.2% | 10.4% (33.3%) | -1.17 |  |
| S181-C5-G265 | 55 | triangular | 1 in 256 | loses | 10.3% | 9.8% | 10.9% | 10.2% | 20.8% | 0.0% (4.2%) | -0.32 |  |
| S182-C5-G145 | 64 | triangular | 1 in 256 | loses | 39.0% | 61.0% | 37.8% | 62.1% | 6.2% | 12.5% (35.4%) | 2.91 |  |
| S182-C5-G361 | 61 | triangular | 1 in 256 | loses | 37.3% | 62.7% | 37.6% | 62.3% | 6.2% | 18.8% (35.4%) | -0.76 |  |
| S182-C5-G409 | 83 | triangular | 1 in 256 | loses | 28.7% | 71.3% | 27.1% | 72.9% | 4.2% | 8.3% (35.4%) | 4.20 |  |
| S182-C5-G526 | 46 | triangular | 1 in 256 | loses | 22.0% | 2.1% | 22.2% | 1.9% | 0.0% | 0.0% (22.9%) | -0.55 |  |
| S182-C5-G79 | 35 | triangular | 1 in 256 | loses | 32.5% | 84.7% | 31.8% | 85.4% | 10.4% | 0.0% (25.0%) | 1.98 |  |

What follows, as the criterion committed it: H1 and H2 holding: no zone's central law is a mender, and the board ranks them by what they keep and clear; its first ten are named for the operator as the zones to read first. H1 or H2 failing: a law that mends is the first found; it is run again at ten times the sweeps and at 16,384 before anything more is said of it, and its zone is put to the operator. H3 or H6 failing: a law that heals or keeps several lattices is named with its numbers for the operator. H4 or H5 failing: each is named with its numbers and no band is moved.
