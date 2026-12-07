# Build 989: a reading exists only where its seeds are certified

**Type: science, deliberately** (the operator, 2026-12-06 19:14: "Handover: refuse uncertified readings (P0 before
all other work)"; its content and what is left: `docs/agent/CERTIFIED_READINGS.md`). Made on 988. The science
freeze is re-anchored for `scaleflow/certified.py` (new), `scaleflow/equilibration.py`, `scaleflow/one_shot.py` and
`observability/two_chains.py`; the Rust half is not touched; the schema is 966's. **Outputs of laws move**: every
reading whose seeds did not all certify is now refused, so scores, classes, zones and dex rows change wherever a run
stopped at its budget, at the ceiling or at the cap. That is the build's purpose.

## What it changes on a host

- **One definition of certified** (`scaleflow/certified.py`, gsd-certified-1): a seed is certified when its run ended
  `completed` or `frozen`. A budget, ceiling or mean-degree-cap stop never counts, even after a passing check. A refused
  seed says why: `BUDGET`, `AT_CEILING`, `NOT_AT_REST`, `DEGREE_CAP` or `NOT_RECORDED`. One pass at the ×64 cap stays
  `completed`, as 807 decided on its evidence (a confirming chunk at the cap runs no move) and as the operator's
  document defines it. One start's chain on a refused seed is read where that chain was frozen at the seed's last two
  checks.
- **Refused at the rung.** A start's reading at a size exists only where every seed of it is certified. Otherwise its
  quantities are withheld and it carries `refused_rung` (the reason, "k of n" certified, the first failures): in the
  readings the law page draws, in the score, in the classing, in the rung summary the analyzer stores, in each start's
  numbers kept with the rung and in the rows of the study tables and the dex. Raw values stay in each seed's own record.
- **The classing names nothing it cannot read.** A refused start is the state `refused` (letter R on the Map and law
  pages); a law with one at 4,096 or at the size above is the class `unread`, parked whole: no zone, no search, no
  central law, until its seeds certify.
- **The score counts certified seeds only**; the budget stop labelled `AT_REST` (R2) is gone: a budget stop after a
  pass is `AT_REST_UNCONFIRMED`, and the run records `passes_required`.
- **The dex is written at once** when a seed whose run took an hour or more is certified at rest and probed (the
  operator, 19:39), beside 988's hourly writing.

## What it does not do yet

The decision engine's own rung cells (`decisions/every_chain.py`) still read every seed: what the ladder does with a
refused rung is C7's, the next build's, with the run length (C5). Until then a refused rung buys nothing on its
readings (the engine's starts reading, which the depth bar and the steady and known-result gates read, is gated),
and is not yet run longer by itself. The pages draw a refused rung as no point, not yet as a gap with its note (C8).
A start whose seeds ran past the mean-degree cap still reads `full`: the cap is what was measured, and no probe value
is taken from it.

## The tests

`tests/unit/test_a_reading_exists_only_where_its_seeds_are_certified.py`: the definition for every way a run stops,
T3 (a budget stop after one passing check is not certified, scored, classed or kept) and T4 (a law with one refused
start at 4k or at 16k is unread), and the dex's trigger for a seed of an hour. The tests that read rungs from
synthetic or tiny runs now make their seeds certify on purpose (a run that completes, or `reason` set), and each says
so; the score's own tests (`test_the_score_reads_what_settled_at_its_own_scale.py`) read the rule by the run's reason,
not its label.

## Verification

4951 passed, 41 skipped in 2596.21s (3 lanes at once)
