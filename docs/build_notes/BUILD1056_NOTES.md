# Build 1056: the class reader in shadow

**Type: a second reading beside the class reader, no class moves** (`docs/agent/PLAN_1049.md`, its 1055: "the class
reader meets the score's tests, in shadow: 'another dimension' only where d_V settled and the reach grows as it says").
Made on 1055. No class, zone, score or decision moves: the shadow is read from a dex and said beside the reading.

## What changed

- **The shadow** (`graph_scale_dynamics/research/class_shadow.py`, `gsd-class-shadow-1`; `tools/class_shadow.py
  <dex>`). A start the class reader calls "another dimension" at 4,096 keeps that word in the shadow only where two of
  the score's tests hold between 1,024 and 4,096: its d_V settled (moved by a quarter or less, the band every lattice
  the calibration table reads keeps, the tesseract's 0.19 the widest) and its reach grew as its d says
  (`law_score.scale_at`, the score's own reach rule, gsd-score-reach-1). A start that fails is "unsettled", and the
  law's class key (its role and starts, `conditions.class_of`) is read again with it.

## Read on the dex of 2026-12-11T14:56:19Z

`python3 tools/class_shadow.py <dex>`: 331 laws classed from their readings, 65 of them reading another dimension on
142 starts. **15 of the 142 starts settle; 126 do not, all on d_V, which rises** (91 of the 106 with both sizes read by
more than a quarter, none falls; the median rise 0.51 from 1,024 to 4,096); one has no 1,024. Their reach grows as
their d says, so the probes see a space at each size that is not yet the space of the next: a lattice the law is
wiring shortcuts into, as 1049's reading found on 45 laws. 59 of the 65 laws change class key: the largest moves are 14
laws from "changes square and triangular, keeps fcc" to "keeps fcc; unsettled on square and triangular" and 14 from
"changes square, cubic and bcc" to "no start reads; unsettled on square, cubic and bcc". 36 class keys as read, 44 in
the shadow; their behaviours (the keys whose starts agree) 36 and 28. The 15 that settle: six cubic starts read near
d 3.8 (d_V 3.9 to 4.1), four fcc near 3.4 to 3.5 and one near 1.9, three triangular near 1.8 to 2.4, and the random
start of ce3b04d0d9 at 1.7, the law 1049 read as a small world at larger sizes (two sizes do not tell it). The cubic
and fcc ones read above the lattice they started from, worth a push to see whether they hold.

These are the class keys the conditions give (role and starts), not the dex's numbered classes of eight words; the
shadow of the eight words, and whether the class reader takes the shadow's tests, are the operator's to decide.

## The tests

- `tests/unit/test_the_class_reader_in_shadow_reads_another_dimension_only_where_it_settled.py`: a start settles where
  its d_V holds and its reach grows as its d says, and the three ways it does not, and no 1,024; every lattice the
  calibration table reads settles by the band; the shadow turns an unsettled start and says it in the class, the
  reading as read untouched; a start's side found where the readings keep it.

## Verification

293 passed in 197.05s (fast lane, 51 test files); the capacity lane, alone after it: 6 passed in 184.80s (0:03:04)
