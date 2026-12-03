# Build 949: the class reader on reading B's answer

**Type: the reading layer, on the operator's word** of 2026-12-03 18:30 (every recommendation of
`docs/agent/OVERHAUL.md`). No frozen source, no schema, no engine changes (`tools/science_freeze.py`, 0 drifted
past 948's anchor); nothing acts differently: parking, the zones' order and the push still read scheme 916.

## What changed

- **`graph_scale_dynamics/classes/`**: `reader.py` reads a law's class as its eight settled words (unsettled where
  the size above differs), scheme 916 its projection, each start's sub-word beside; `outcomes.py` names each start
  that reads a dimension by the calibration lattice it cannot be told from (d1 to d4) and groups the rest by complete
  linkage, order-free (moved here from 945's `research/class_audit.py`, which now imports it).
- **On dex 185**: 315 laws in 117 classes, none holding two of scheme 916's (so 185's classes are read exactly as
  they were), 2,298 settled readings in 33 outcomes, 490 anchored; reading B measured this grouping order-free and
  moving 0.39% of law pairs under one standard error of noise.
- **The anchors' known answers** (`tools/class_anchors.py`; criterion `class_anchors_criterion_1.json`, committed
  before any cell was read): A2 and A3 hold, no Erdos-Renyi, random regular, hyperbolic graph, tree or fractal
  anchors at any dimension; A1 fails on 14 of 720 lattice cells from 4,096, each left unanchored and none at another
  dimension: 12 of D4 (at 10,368, 80,000 and 307,328), one of A4 (614,656), one honeycomb (16,384). No margin moved.
- **A dex is classed when it is written** (`dex.classes_now`): `classes.found` and the new `classes.read` are
  recomputed from the register's zones and the folder's table at every write, where 185's block was carried from an
  older step (98 zones in a dex of 128). One name for one outcome: a name already given in a pass is never given to a
  second outcome (`names.outcome_name`, `taken_now`), where 185's dex named O44db71 twice.
- `docs/ARCHITECTURE.md`, "The class reader"; `docs/TOOLS.md`, `tools/class_anchors.py`.

## Tests

`tests/unit/test_a_law_s_class_is_its_eight_settled_words.py`: two laws whose settled words agree are one class and
916 its projection, an unsettled word named; the anchors judged again on the seed table give the committed reading;
one name for one outcome in a pass.

## For the operator

- Nothing to apply that changes a decision. A folder on 949 writes its dex with the classes read at that moment;
  `tests/fixtures/committed_readings.json` moves (the anchors' criterion and judged reading are pinned).

## Verification

GATE_RESULT
