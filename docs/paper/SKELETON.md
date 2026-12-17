# The paper's skeleton, drawn from the dex

Made at 1089 (`docs/agent/past/PLAN_1081.md`, row 1089, decision 6: the skeleton now, the prose after 194's first bundle).
Each claim names the reader that prints its numbers, the committed reading they come from, its table and its figure.
No sentence here is prose for the paper; each is a claim and where it stands. A number below is copied from its
reading; the reading, not this page, is the source.

## The question

Can simple local energy rules on sparse graphs, run under Metropolis moves from eight starts (empty, random and six
lattices), grow a dimension, keep one they are given, and can that be told at a small size? (The operator,
2026-10-13.)

## The instrument (stands, made before 1081)

| claim | reader | reading | table | figure |
|---|---|---|---|---|
| The four probes read the dimension of known graphs inside their bands, and refuse every graph without one from 4,096 nodes | `tools/table_known_answers.py` | `table_known_answers_criterion.json` and the host's calibration table (801) | the bands by family | probes against the known dimension, by family and size |
| The three readings together refuse look-alikes the structure rule alone lets through | `tools/dimension_test.py` | the dimension test of 729, read again at 808 and 818 | the look-alikes, refused | none yet |

## Claim 1: no law of 10,000 drawn blind grows more than a line from empty or random

- **Reader**: `tools/blind_census.py`. **Reading**: `study_193_blind_census.json` (193's bundle of 2026-12-15 09:26Z).
- **Numbers**: 10,000 laws, 5,095 at zero temperature; 85 score; 17 on a twin, d 1.00 to 1.21; 68 on a lattice they
  were given.
- **Table**: the census by regime and reach. **Figure**: to be drawn: each scorer's d against its score, twins and
  lattices apart.
- **Stands on**: three blind draws (189, 192, 193) of one pool of terms. **Lacks**: a pool of other terms; directed
  graphs (decision 5: not before 1090).

## Claim 2: what a law keeps is frozen in, not restored

- **Reader**: `tools/healing_scaling.py`. **Reading**: `study_193_healing_scaling.json` (dex 193 of 09:20Z).
- **Numbers**: of cells where a start's class word is kept, 3 of 40, 1 of 40 and 1 of 40 restore at 1,024, 4,096 and
  16,384 (2,500 sweeps); the restoring share of all damaged starts falls with N: 56.0%, 44.2%, 30.7%.
- **Table**: words by size and length; restoring by the start's word. **Figure**: drawn at 1081 from the same dex
  (`healing_by_size.png`, sent to the operator, not in the tree): the share of each word by size, and the restoring
  share by the start's word.
- **Ten times longer** (193's dex of 2026-12-16 09:14Z): 24 classes slower, 15 stopped, 11 open; a kept start restores in
  9 of 92 cells. **Lacks**: nothing more is planned; 194 runs no healing (1092).

## Claim 3: what N=1,024 says of the sizes above it, with its exceptions counted

- **Reader**: `tools/low_n_reading.py`. **Reading**: `low_n_criterion_1.json` (grown on studies 190 to 192) judged on
  193's own readings, `study_193_low_n_reading.json`.
- **Numbers**: a start no probe reads at 16,384 reads none at 65,536 (0 of 143 twins, 0 of 259 lattices); from 1,024
  and 4,096 not always (lattices 23 of 837 and 10 of 782; twins 4 of 432 and 1 of 368, each named); no probe holds
  within 0.1 from N to 4N on every law, d_V least (57 of 700 from 1,024).
- **Table**: the rules with their counts where grown and where judged. **Figure**: to be drawn: each probe's move
  from N to 4N against N.
- **The word, not the number** (`tools/behaviour_reading.py`, 193's bundle of 2026-12-16 09:26Z): a start's word at 1,024
  and 4,096 is its word at 65,536 but on 24 of 1,171 starts, and on 4 of 1,118 where a line's reach must double and a
  dark start's degree must hold.
- **Lacks**: that rule judged on laws it was not found on (194, S1).

## Claim 4: the list of what a start becomes is short (open)

- **Reader**: `tools/study_194_reading.py` (S3, S4). **Reading**: 193's own so far: six words and no other; at 1,024, 125
  classes of eight words over 6,553 blind laws, ten holding 97.2% of them, 85 seen once.
- **Lacks**: 194's bundle: whether the classes seen once are read again on new seeds, and what stands at 65,536.

## What is not claimed

That any law makes a space: none does. That the four probes agree with a continuum dimension past the sizes read:
the d_V moves of Claim 3 say the opposite at the smallest sizes. That anything holds for directed graphs.
