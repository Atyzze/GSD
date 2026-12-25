# The same seed on two engines

The law `a283415b`, from the empty graph. "Vector" is the study's vector engine, "drawn" is `research/babe_draws.py`, "sheet" is `research/sheet_moves.py`. Made 2026-12-25 on build 1152 with `two_engines_a_seed.py`; Intel Xeon at 2.1 GHz, two shared cores, both in use.

**One seed gives another run on each engine, and the same results over many seeds.**

## Against the exact answer

7 nodes: all 2,097,152 graphs counted, 4,000 seeds on each engine, read after 20,000 sweeps (`exact 7 20000 4000`).

| energy | links | the law asks | vector | drawn |
|---|---|---|---|---|
| 10 | 12 | 0.9161 | 0.9103 (-1.34 sigma) | 0.9197 (+0.83) |
| 11 | 12 | 0.0671 | 0.0730 (+1.49) | 0.0650 (-0.53) |
| 11 | 11 | 0.0168 | 0.0168 (-0.01) | 0.0152 (-0.75) |

## A seed on two engines, and two seeds on one

`pairs`: how far apart two runs end in energy, on average.

| nodes | sweeps | seeds | vector, mean energy | drawn, mean energy | one seed, two engines | two seeds, vector |
|---|---|---|---|---|---|---|
| 64 | 16,000 | 300 | -233.58 | -233.53 | 5.57 | 5.58 |
| 64 | 256,000 | 60 | -245.65 | -245.03 | 4.18 | 4.97 |
| 256 | 16,000 | 120 | -877.90 | -878.03 | 9.98 | 9.20 |
| 1,024 | 4,000 | 80 | -3208.95 | -3208.36 | 22.61 | 25.84 |

Links, squares, triangles, nodes with four links and pieces were compared too, 20 numbers with a spread in all. One stood out: squares at 64 nodes and 256,000 sweeps, 61.50 and 60.85, 3.0 sigma. So it was made again on fresh seeds, and was not there: 61.36 and 61.21 (100 vector, 1,000 drawn, 1.0 sigma), and 61.21 and 61.20 (1,200 sheet, 2,400 drawn, 0.2 sigma).

## At the end

64 nodes to 16 million sweeps, 500 runs each of the sheet engine and the drawn one: 88.8% and 86.6% end as the closed sheet (1.1 sigma), mean energy -255.18 and -254.99 (1.2 sigma).

## Not shown

The end at 256 nodes and more: no run here came to the sheet there on either engine. Any other temperature than beta 4.
