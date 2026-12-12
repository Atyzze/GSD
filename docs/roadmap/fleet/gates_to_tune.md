# Gates to tune: what touches what a study decides, records or replays

Status: not built; moved from `docs/ROADMAP.md` at 1050, "Unscheduled"

**Touches what a study decides, records or replays** (measured on the pilots' bundles first, each fix named in the
notes):

* Where repeats_a_known_result or a gate can still change a law's share or signature at a size, the law waits, as
  before 834, for every earlier law to be past that size: a gate with `confirm_after` let-through laws there, or
  `known_result_after` laws sharing a signature. The narrower wait is for the laws let through by that gate, or sharing
  the law's own signature, alone; measured on 170's bundle (where the gate acted, as seen_enough) before a gated study
  runs, once there is more data to measure it on (the operator, 2026-11-21 02:32: "wait with this until we have
  more/better data"). In 172 a fact gate may confirm in 2,500 laws, so its laws may wait there; since 834 a waiting law
  gives up its place.
* **repeats_a_known_result tuned after the other gates** (the operator, 2026-11-21 02:32: "A gate we definitely want to
  keep, but not enabled at this time"): until then it records only and marks no law, and the laws that reach the same
  result are found by the signature every decision from 4,096 carries, in the study's tables; 172's criterion reports
  them so.

* The fate of a lattice chain whose mean degree is more than a tenth from its start's reads the reach alone below a
  kept of 0.8, so a random graph of half the fcc start's degree reads `partly` at 1,024 (819's K1, K10, K11): read on
  169's bundle how often a chain's fate is `partly` with its degree off by more than a tenth, by start and size, before
  `observability/starts_reading.lattice_fate` reads such a chain `melted`; then 819's criterion run again on the fix.
* **The let-through ledger leaves out the verdicts of a law stopped `over_budget`** (821; done at 841 as a design's
  `ledger_counts_priced`, on in study 173): `Ledger.feed` read `salted` only on `run_next` or `hold`, so 11 laws of
  169 that gates would have withheld were in no gate's count.
* **What a gate withholds that scores** (821, on 169's score's list; corrected at 825): all 10 of 169's drawn laws
  that score come through a lattice start and meet a gate read off the twin starts (at 256, 1,024 or 4,096); the
  ledger counts them held. (Its other three scorers are the standing controls.) Read on 170's
  let-through laws before any gate is confirmed for study A: what the withheld laws score a size later, by law id.

* The score names a standing control's given chain "given (random)" where it starts at the declared answer (825, on
  169's controls): report 28's entry for a control lacks its `given_family`; read on 170's bundle, fixed in the report.
* `complete_rung` records a decision and its core-seconds when no job is created (`decisions/depth.complete_budget`,
  `decisions/decider`): read on 169's decisions how often, before changing what a decision records.
* From the code review of 2026-10-20 (`GSD626_review_reports.md`, the operator's; not in the tree, so each is checked
  against today's code when it is taken up): memory kills classified the wrong way round
  (`observability/child_diagnostics.failure_class` reads a SIGKILL as `oom_killed`); report 28 and the law page reading
  the space score's stage differently; the worker reading a child's whole output into memory.
* What still reads the fleet's state when it decides, none of it acting where a ladder ends at 65,536, as 169's does
  (806 found them): a deep size's lane (`deep_lane_full`, `lane_resumed`, `lane_yielded`), `hold_released` when the
  queue is empty, the structure gate's audit and plateau follow under their in-flight counts, the gate's early stage on
  its five-minute cache. Each takes a fixed point of its own before a study deeper than 65,536 is run twice.
* The control-family match compares a law only at a size the calibration table holds a cell at exactly
  (`research/stability_score.control_family_match`), so the balanced binary tree (2^k - 1 nodes), the gaskets and the
  close-packed 4D lattices are never matched; a match withholds the law's points from the score, so a match at a
  nearby size changes the score, read on the pilots' laws first (moved here at 837).
* `REFUSED_COMPUTE_BUDGET`, which nothing has written since 782, is still a bucket (`scaleflow/probes.py`,
  `decisions/gates.REFUSAL_LIMITS`, the law page, two tests); taking it out moves every report's bucket counts.
