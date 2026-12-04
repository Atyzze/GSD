# What a class is: reading B, judged

Read by `tools/class_reading.py` from `study_185_2026-12-03T14-43-59Z` and `dex.json` against `graph_scale_dynamics/resources/readings/class_reading_criterion_1.json` (committed 2026-12-03T17:46:00Z, after the sandbox preview it names).

**Failing: B5.** The class 949 reads: **settled words**, its outcomes grouped **anchored**.

| | expected | |
|---|---|---|
| B1 | nearest neighbours right for at least 0.75 of laws on every start (preview 0.79 to 0.83; a random forest outside the tree, which the project does not depend on, 0.86 to 0.88) | **holds** |
| B2 | all eight worth running (preview: the two starts most alike give the same word in 0.907 of laws) | **holds** |
| B4 | anchored (preview: order-free, 0.0036 of law pairs, 381 of 117,107 pairs) | **holds** |
| B5 | the settled words and outcomes | **fails** |

## B1 and B2: what the paper predicts and what each start adds (2,275 laws, N=4,096)

| start | most common word | the paper's categories | nearest neighbours, paper and terms | from the other seven and the law |
|---|---|---|---|---|
| empty | 0.567 | 0.828 | 0.825 | 0.914 |
| given | 0.639 | 0.710 | 0.788 | 0.931 |
| square | 0.670 | 0.769 | 0.833 | 0.938 |
| triangular | 0.646 | 0.736 | 0.824 | 0.904 |
| cubic | 0.647 | 0.750 | 0.815 | 0.924 |
| bcc | 0.594 | 0.716 | 0.804 | 0.920 |
| fcc | 0.624 | 0.739 | 0.818 | 0.917 |
| tesseract | 0.664 | 0.754 | 0.819 | 0.934 |

The role: 0.829 by nearest neighbours against 0.662 for the most common; all eight words at once 0.596 against 0.424, over 287 distinct sets of eight.

## B3: the probes

| probe taken out | words changed | anchors changed | worth reading |
|---|---|---|---|
| d_s | 9 of 2,520 (0.4%) | 62 of 588 (10.5%) | yes |
| d_V | 113 of 2,520 (4.5%) | 29 of 588 (4.9%) | yes |
| d_B | 2 of 2,520 (0.1%) | 0 of 588 (0.0%) | no |
| d_w | 0 of 2,520 (0.0%) | 14 of 588 (2.4%) | yes |

## B4: outcomes (2,298 settled readings; anchored by dimension d1 106, d2 110, d3 237, d4 37, unanchored 98)

| grouping | outcomes | law classes | pairs in one outcome further than the rule | law pairs moved by noise | laws moved by order |
|---|---|---|---|---|---|
| anchored | 33 | 78 | 381 of 117,062 (0.3%) | 0.39% | 0 to 0 |
| complete linkage | 37 | 83 | 259 of 113,325 (0.2%) | 4.48% | 0 to 0 |
| fixed grid | 18 | 51 | 10,696 of 128,702 (8.3%) | 0.01% | 0 to 0 |
| first example, lowest first | 31 | 72 | 1,399 of 119,135 (1.2%) | 2.62% | 24 to 46 |

## B5: the class of a law (315 laws of the dex, 20 draws of noise)

| class | classes | holding nine tenths | law pairs moved by noise | laws moved in a draw | inside scheme 916 |
|---|---|---|---|---|---|
| role | 6 | 3 | 0.58% | 10 | no |
| scheme 916 | 37 | 16 | 0.51% | 28 | yes |
| settled words | 117 | 86 | 0.03% | 30 | yes |
| settled words and outcomes | 126 | 95 | 0.24% | 125 | yes |

## The audit beside it (dex 185)

* Words back from the stored numbers: 313 of 315 laws; 916 keys back: 313.
* Under one standard error of noise (200 draws), a word flips on 25 laws in at least 1 draw in 20 and on 10 in at least 1 in 4.
* At 16,384 (295 laws on 1 seed), 129 of 295 laws change a word.
* Zones whose laws differ in anchored class: 24 of 52.
* The dex's class block: made 2026-12-03T00:03:15Z for 98 zones, the dex 2026-12-03T14:46:24Z with 128; outcome names used twice: O44db71.

What follows, as the criterion committed it: 949 builds the class reader on B4's grouping and B5's class, scheme 916 its projection so 185's classes are read as they were; a start B2 finds redundant on today's terms is named for the operator and stays on in 186, which is 185's control; a probe B3 finds no use for is named and stays (the instrument does not move in builds 945 to 953). Anything failing is named with its numbers and no rule is moved.
