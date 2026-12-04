# Build 949: the class reader on reading B's answer

**Type: the reading layer, on the operator's word** of 2026-12-03 18:30 (every recommendation of
`docs/agent/OVERHAUL.md`). No frozen source, no schema, no engine changes (`tools/science_freeze.py`, 0 drifted
past 948's anchor); nothing acts differently: parking, the zones' order and the push still read scheme 916.

## What changed

- **`graph_scale_dynamics/classes/`**: `reader.py` reads a law's class as its eight settled words (unsettled where
  the size above differs), scheme 916 its projection, each start's sub-word beside; `outcomes.py` names each start
  that reads a dimension by the calibration lattice it cannot be told from (d1 to d4) and groups the rest by complete
  linkage, order-free (moved here from 945's `research/class_audit.py`, which now imports it).
- **On dex 185** (`tools/class_reader.py`, `class_reader_185.json`, 949's acceptance in `docs/agent/OVERHAUL.md`):
  315 laws in 117 classes; 315 of 315 keep their 916 class and no class holds two of 916's; no law moves under 30
  random orders of the zones and laws; the outcomes move 0.39% of law pairs under one standard error of noise
  (at most 0.5% asked); 2,298 settled readings in 33 outcomes, 490 anchored. 279 of the 295 laws in a zone that names
  a class have that class; the other 16 are laws a zone holds beside its central law's class.
- **The anchors' known answers** (`tools/class_anchors.py`; criterion `class_anchors_criterion_1.json`, committed
  before any cell was read): A2 and A3 hold, no Erdos-Renyi, random regular, hyperbolic graph, tree or fractal
  anchors at any dimension; A1 fails on 14 of 720 lattice cells from 4,096, each left unanchored and none at another
  dimension: 12 of D4 (at 10,368, 80,000 and 307,328), one of A4 (614,656), one honeycomb (16,384). No margin moved.
- **A dex is classed when it is written** (`dex.classes_now`): `classes.found` and the new `classes.read` are
  recomputed from the register's zones and the folder's table at every write, where 185's block was carried from an
  older step (98 zones in a dex of 128). One name for one outcome: a name already given in a pass is never given to a
  second outcome (`names.outcome_name`, `taken_now`), where 185's dex named O44db71 twice.
- `docs/ARCHITECTURE.md`, "The class reader"; `docs/TOOLS.md`, `tools/class_anchors.py` and
  `tools/class_reader.py`.

## Tests

`tests/unit/test_a_law_s_class_is_its_eight_settled_words.py`: two laws whose settled words agree are one class and
916 its projection, an unsettled word named; the anchors judged again on the seed table give the committed reading;
one name for one outcome in a pass; the reader the same under any order of the laws; a dex classed from the zones it
holds; the check on a dex as the acceptance asks, and the committed check on dex 185 meeting it.

## For the operator

- **One part of 949's acceptance is not met**: the known answers. A1 fails on 14 of 720 lattice cells from 4,096,
  12 of them D4's: the D4 lattice at 80,000 (10 cells), 10,368 and 307,328 reads apart from the 4D lattice by more
  than the instrument's margin on a probe, so it is left unanchored; no lattice anchors at a wrong dimension, and A2
  and A3 hold. The criterion's rule holds it: no margin moved; the outcomes stay a reading beside the class, which does
  not rest on them. Whether an outcome should be anchored to the nearest lattice by dimension alone, not to the 4D
  lattice's own numbers, is a question for after 953.
- Nothing to apply that changes a decision. A folder on 949 writes its dex with the classes read at that moment;
  `tests/fixtures/committed_readings.json` moves (the anchors' criterion and judged reading are pinned).

## Verification

4629 passed, 41 skipped in 1847.53s (3 lanes at once)
