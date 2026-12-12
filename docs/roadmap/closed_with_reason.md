# Closed, with the reason

Status: closed; moved from `docs/ROADMAP.md`, "Unscheduled", at 1050

**Touches nothing a study decides**: none left; 837 took the list (below, and closed). Its notes say which were fixed
and which were closed.

**Closed, with the reason**:

* **The budget is read only between chunks** (821 on 169, 99 seeds past it; 172, 127): made at 840, a stop inside the
  chunk in both engines at the same move, the seed ending on its last whole chunk; a stop waits 120 s for the save
  and a seed saves inside a long chunk (`docs/build_notes/BUILD840_NOTES.md`). Left open by it: the first chunk runs
  whole; a save is JSON of every chain's edges, 19 s at 65,536 at mean degree 32, and grows with N, so before a study
  deeper than 65,536 the state is written faster or the wait is scaled.

* Taken at 837 (`docs/build_notes/BUILD837_NOTES.md`): a seed whose worker commits reads `committing`; the release
  ships only what git tracks and names what it left; `tests/integration/test_operator_path.py` runs its fleet in a
  folder of its own; the Campaigns page divides the fleet all or nothing and answers a failure as what failed; a
  deletion checks its guard again under the maintenance lock; the disordered reader leaves a study's controls out;
  the last dashboard test that read the page's source as text runs its code; two timing assertions count work instead.
* Kept at 837, each with its reason: the three connectivity floors', `DEGRADED_WITH_N`'s and `audit_sample`'s names
  are recorded keys (a campaign's spec, a policy's fingerprint, every report's bucket counts), and
  `docs/DECISIONS.md` says what each means; the CPU tile's btop is the publisher's child and dies with it
  (`power_sidecar._die_with_parent`), and an orphan one is ended at every fleet start (`leftovers`, `orphan_tile`);
  a re-made folder's old PostgreSQL is ended by `leftovers` (`replaced`), now held by a test; the staleness probe the
  2026-10-20 review named is not in today's code (the source fingerprint hashes every byte, the landscape counts
  inserts, updates and deletes).

* The d_s shape's errors are generous (`measurements/d_s_shape.py`) and the spectral gap is reproducible to its
  solver's tolerance, not to the bit: each touches a frozen file of the table's key or the start reading's
  fingerprint, so only on the operator's word; both stay as they are.
* The Rust engine on Python 3.14 waits for a PyO3 that builds it: outside the tree.
* Decisions of the starts' rule with two held lattices not replaying from their own row (the review of 2026-10-20):
  every decision of 169 and 170 replays from its own row (821, 827).
* The work unit weighs an energy evaluation alike at every degree (814): measured at 821 on 169's seeds, a unit at
  4,096 takes about twice the host's seconds at mean degree 16 and up as at 1 to 4; it decides nothing, the budget
  being in units, and the hours beside the units are an estimate.
* Readouts split by dynamics regime and by bands of each axis, budgets that scale with locality or swap share, causal
  structure as an axis: features, each offered when a study's data asks for it; the MEM BW tile after a suspend is
  parked by the operator.
