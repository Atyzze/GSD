# A reading exists only where its seeds are certified

The operator's first priority since 2026-12-06 19:14. They sent a document, "Handover: refuse uncertified readings (P0
before all other work)", written from GSD969's source, from `dex_187_2026-12-06T16-12-21Z` and from study 187's
bundle of 17:41Z. This page keeps what it says, so that the archive needs no other file. It also records what 989
made of it and what is left, in order. The plan of the builds is `docs/agent/past/PLAN_990.md`.

## The ask

Pause the plan and refuse every reading that does not come from a certified run. **Refuse, never flag**: a reading
of an uncertified run is not shown, scored, classed or exported as a reading. The system says "refused: not at rest",
the way the probes already say "refused on every seed". Five things were asked for:

1. a refusal gate wherever a reading is consumed;
2. a fix for how long zero-temperature runs may go;
3. import of the last dex (gsd-dex-3) still working, as unverified prior data;
4. a verify-and-heal run over that dex, with a report of how its numbers change;
5. an export in dex v4 that carries each seed's certification.

Every reading made before the gate, in every dex and study folder, is unverified until it is run again on the new
build. It stays on disk as a test corpus and a heal baseline, and is never taken as truth.

## What happened: S187-Z13-G0

The random start of S187-Z13-G0 seemed to grow a giant component with N: its largest-component share read 0.004 at
N=65,536, 0.238 ± 0.015 at 262,144 (seeds 0.2614, 0.2101, 0.2422) and 0.47 at 1,048,576 (one seed); the 64k and
256k runs came from campaign 11. The record of seed 3 at 256k: stopped at its budget, because the next chunk would not
have fit the seed's work budget (3.73e13 of 9.60e13 units) after 2 chunks (630 sweeps), in 1.8 h; its last check
failed with the given chain still improving; zero passes in a row, on every seed. On the law page's "over the run"
tab, that start's largest component holds at 1.0 for a few hundred sweeps, then falls steeply and ends near 0.24,
still falling. The other starts that break apart are near zero by about 400 sweeps.

So the reading measured how far the breakup had got by 630 sweeps: a stopwatch, not physics. The breakup starts
later at larger N, so the same stopwatch catches it earlier, and the curve rises. The cross-N view gave no sign of
it ("N=262,144: 0.238 ± 0.015, 3 of 3 seeds"). The same law's class rests on N=1,024 (budget, all three seeds), 4,096
(budget, all three) and 16,384 (failing at the ×64 ceiling, all three): none of them certified.

## The root causes (in 969, and still so at 988)

| # | cause | where | effect |
|---|---|---|---|
| R1 | zero-temperature chunk length sized from effective samples | `scaleflow/equilibration.py` `next_multiplier`; `measurements/certificate.py` | the rung's count is the smallest over its chains; a chain that never moves (a kept bcc) reads about 1, so the length jumps ×1 to ×21 to ×64; ×64 is predicted over budget and the run stops after 2 checks |
| R2 | a budget stop could look certified | `equilibration.terminal_at_ceiling`; `one_shot.run_one_shot` | a budget stop whose last check passed was labelled `AT_REST`, and `two_chains.settled_classes` counted it as settled |
| R3 | the classing read every seed | `observability/conditions.py` | it read the all-seed summaries, never `counted`; scheme 916's "settled" means stable across sizes, not at rest in time |
| R4 | the cross-N plots show uncertified readings unmarked | `resources/ui/candidate.html`, the A-grid | A2 showed 0.238 as "3 of 3 seeds" |
| R5 | the rest test is badly conditioned for small drops | `equilibration._rest_row` | the late drop over the chain's whole drop (1%): a chain that barely drops fails on tiny amounts |
| R6 | the equilibrium certificate rarely passes | `equilibration.certificate_pass` | 25% of equilibrium sizes certify even at N=64: too strict, or not converging, unknown |
| R7 | exports drop the verdict | dex `gsd-dex-3`; the study tables | no per-seed `rung_terminal`; seen again on `dex_187_2026-12-06T18-23-58Z`, whose chain rows keep only the chain's own `termination` |

## How widespread (187's bundle of 17:41Z, each law's latest decision record, 3,061 laws)

The share of sizes whose seeds all passed their checks falls with N: at zero temperature 87% at N=64, 84% at 256,
81% at 1k, 76% at 4k, 56% at 16k and 45% at 64k; in equilibrium near a quarter (25%, 24%, 26%, 31%, 10%, 20%). Most of
the rest failed at the ×64 ceiling: at zero temperature 7% of sizes at 64 and 55% at 64k, in equilibrium 39% to
70%. Of the 352 classed laws, 27 could be checked from the folder; 6 have both class sizes (4k and 16k) certified,
and none of the 7 equilibrium ones has one certified size. Campaign 11's push runs are not in those records.

## The definition (989, `scaleflow/certified.py`, gsd-certified-1)

A seed is certified when its run ended `completed` (its passes in a row, or one pass at the ×64 cap, which 807
decided: a confirming chunk there runs no move) or `frozen` (two checks in a row with every deciding chain frozen).
A budget, ceiling or mean-degree-cap stop never counts, even after a passing check. A refused seed says why: `BUDGET`,
`AT_CEILING`, `NOT_AT_REST` (its last check found a chain still improving or a structural trend), `DEGREE_CAP`, or
`NOT_RECORDED` (no record of how it ended: every run before one-shot sampling). One start's chain on a refused seed is
still read where that chain itself was frozen at the seed's last two checks (a kept lattice that never moved).

A start's reading at a size exists only where every seed of it is certified. Otherwise every quantity of that start
at that size is withheld, and the start carries `refused_rung`: its reason, "k of n" seeds certified, and the first
failures. Raw values stay in each seed's own record (`measurements.metrics_json`), never in a summary.

## Made in 989: the gate (C1, C2, C3, C4, C6; T3 and T4)

| # | change | where |
|---|---|---|
| C1 | one definition of certified, unit-tested for every way a run stops | `scaleflow/certified.py`; `two_chains.chain_stopped`; `equilibration.rung_certified` |
| C2 | refused at the rung: no summary from an uncertified seed | `two_chains.side_of` (the readings, the score, the law page); the analyzer's stored rung summary (`certified_summary`); `rung_starts`; the study tables' and dex's rows carry `refused` |
| C3 | a refused start is the state `refused`; a law with one at 4,096 or 16,384 is the class `unread`, parked whole (no zone, no search) | `conditions.of_start`, `role`, `class_of`; `schemes.class_settled` |
| C4 | the score counts only certified seeds | through `counted` |
| C6 | a budget stop after a pass is `AT_REST_UNCONFIRMED`, never `AT_REST` | `equilibration.terminal_at_ceiling`; `one_shot` records `passes_required` |

Not yet gated: the decision engine's own rung cells (`decisions/every_chain.py`, `rung_summary` over every seed)
still read every seed, because what the ladder does with a refused rung is C7's. The engine's starts reading
(`law_starts_reading`, which the depth bar, the steady gate and the known-result gate read) is gated. A start whose
seeds ran past the mean-degree cap still reads `full`: the cap is what was measured, and no probe value is taken.

## Made in 991 and 992

- **991**: C5 (zero temperature doubles; the confirming chunk fits; T2) and C7 (a refused rung holds the ladder and
  runs a longer chain from each seed's saved state), `docs/build_notes/BUILD991_NOTES.md`. The push held to C7 at
  1009: it climbs only on a size read, and at its refused size orders the engine's longer chain.
- **992**: C10, R5 and T7 audited on known answers (`docs/readings/certificate_audit_1_judged.md`). **C10: too strict.**
  A law whose stationary graph is known exactly (edge_count alone, G(n, p)) reached its answer in all 54 runs and was
  certified in 8: each chain's effective samples were counted over the last chunk alone, often a few dozen sweeps.
  Since 992 they are counted over the late run (gsd-certified-2): 37 of 54, and every early certification of 187's
  laws held its structure to four times the length. What is left: the twin starts' structural split is read on two
  single snapshots against fixed limits, which at N=64 refuses the known answer 12 times in 54 (993 records the
  structure along the run, so its noise can be measured). **R5: not borne out** on 187's sample: the rest refusals
  coarsen slowly (62), none barely drops. **T7**: no seed certified only at x256 had moved from its x64 structure.

## Where it stands at 1040

Read against the tree at 1039 (the operator, 2026-12-10 17:42; `docs/agent/past/PLAN_1040.md`): C1 to C8 and C10 made, R5
audited, T2 to T9 done, the heal of dex 187 through 191 (1031), dex v4 written (1031). Left: T1 (a press on the host),
C9, and of dex v4 the whole end-of-run record per seed and the sizing path, the rule in its manifest, the heal words
of this page (the tree says verified, healed, differs, refused, unread), and the raw values of refused seeds apart
from the per-seed readings table. The table below is as it was planned at 991.

## Left, in order (the plan: `docs/agent/past/PLAN_991.md`)

| # | change | done when |
|---|---|---|
| C5 | zero-temperature sizing doubles (30, 60, 120 sweeps), ignores effective samples or drops chains with no accepted move from the minimum; the confirming chunk sized after a first pass to fit | T2: a rung with one frozen chain doubles, no ×21 jump |
| C7 | a refusal orders a longer run and the ladder does not advance on a refused rung; `longer_chain` extended to `NOT_AT_REST` and `AT_CEILING` (**at every size since 998**: until then a refused size above 4,096 lost its refusal in the engine's cells, the engine bought it again with no work, and 188's fleet stopped on it) | refused rungs queued for a longer chain automatically |
| C8 | the pages show refusals as the probes do: a gap and "refused on every seed: not at rest" (made at 995) | T5: A2 and A5 to A8 show a gap and a note, the tooltip names the failure |
| dex | gsd-dex-3 imports as `unverified_prior` (**made at 997**: `operations/prior.py`, the register's mode `unverified prior`); the verify-and-heal dry run over dex 187 (T9, 1001 since 998's revision); the v4 export (1002) | T8 before any heal is applied (read at 997) |
| C9 | the structural trend on the main grid: the largest component's late drift against its 0.025 floor | one panel per start (lower priority) |
| C10 | the equilibrium certificate audited before its refusals are relied on | a written finding: too strict, or truly not converging |
| R5, T7 | the rest test's conditioning; laws at the ceiling run at double length | readings within the probe's tolerance, or the rung stays refused |

## The tests

| # | test | passes when | status |
|---|---|---|---|
| T1 | S187-Z13-G0 at 262,144, campaign 11 seeds 3, 4 and 5, run again | the random start reaches rest (largest component near 0) or is refused; 0.238 never appears | the host's (three seeds at 256k do not fit the sandbox): a press on the law page once C5 and C7 are in |
| T2 | a zero-temperature rung with one chain that never moves | the multiplier doubles, no ×21 jump | 991 |
| T3 | a budget stop after one passing check | not certified, not counted by the score, the classing or the dex | **989** |
| T4 | a law with one refused start at 4k or 16k | its class is "unread" | **989** |
| T5 | a refused rung on A2 and A5 to A8 | a gap and a refusal note; the tooltip names the failure | **995** |
| T6 | the A15 invariant | every rung reported as read ends below the 1% line in A15 | **995** |
| T7 | laws that end at the ceiling, run at double length | within the probe's tolerance, or still refused | **992** |
| T8 | the same seed and sizing path on the old and the new build | chains bit-identical, as the dex check already reads | **997**: 162 of 162 runs of 16 laws of dex 187, to 1,024, to the bit on their own branch; under today's rules 107 end where the record ended and 55 sooner (54 at zero temperature, 991's doubling) |
| T9 | the verify-and-heal dry run over `dex_187_2026-12-06T18-23-58Z` | a report: counts per heal state, every class that changes | **1003** (dry run); the heal itself through 191, 1031 |

Expect T9 to refuse much before any run again: about 17% of zero-temperature sizes and most equilibrium sizes.

## The data: quarantine, verify, heal

Nothing from before the gate feeds a probe, class, zone, score or published dex reading. Import of `gsd-dex-3` keeps
working (and `gsd-dex-2`, through `operations/dex.py`); its readings enter as `unverified_prior`. Each chain row of a
dex names its run, so a chain can be run again from the dex alone (`tools/zone_benchmark.py`). The heal of one prior
reading: run it again on the new build (same seed, fixed run length); not certified, a longer chain is ordered and it
loops to the cap, then stays `refused`; certified, it is set beside the prior value within the tolerance: `confirmed`
(the prior value kept, now verified) or `replaced` (the certified value, the difference recorded). Verification
offers each heal; applying it is a separate, logged step. The first heal run over dex 187 is also the test of the
fix.

**The operator's reading of it (19:48): not a recovery, a branch of the same origin that differs only in time.** The
chains are deterministic: a refused run is the beginning of its own certified run. So a heal continues the same
branch from its last saved state where it can, rather than starting over; its prior value is a point on the new
run's own curve, at the sweep where the old run was stopped; and the dex keeps the curve of change chunk by chunk,
so that rest is seen as the curve going down to its floor, not cut off by the budget. The budget is the room a start
has, not a stopwatch: where it runs out, the saved state is kept and the rung says what more it needs.

## Dex v4 (from the document; where it and an earlier v4 sketch differ, these fields win)

Every reading carries its verdict, so no consumer can use a number without seeing whether its run finished.
- **Per seed**: the `rung_terminal` record: reason, classification, final multiplier, chunks, passes in a row,
  failures with code and detail, work units and budget.
- **Per chain**: the at-rest row (late descent share, at rest or not) and the structural trend of the last check.
- **Per run**: the sizing path (each chunk's multiplier), the largest multiplier, the budget, the certification
  rules' version.
- **Readings**: values only from certified seeds; a refused reading is a row with `refused`, its reason and "k of n",
  never a null that looks like a missing probe.
- **Provenance**: build, analysis version, `certified_under` (the rules' version), and for imported data its heal
  state: `unverified_prior`, `confirmed`, `replaced` or `refused`.
- **Raw values**, if kept at all, in a diagnostics table that no reader treats as readings.
- **Manifest**: contract `gsd-dex-4`, stating "a reading exists only where its seeds are certified".
- Added by the operator (19:39): the UTC time of every recording, inside the hashes, so the dex carries its own time
  history; each certificate's time of last verification, reset by every verification. The expiry they first asked for
  with it ("expire by itself unless recently verified") is withdrawn (2026-12-07 04:24: "once verified, ... it remains
  verified"): a reading keeps when it was verified, by which build and rule, and how many times since; a change of rule,
  not the calendar, is what can ask for it to be verified again, and until then it stays verified under the rule that
  verified it.

## The six decisions (the operator asked for guidance at 19:20; the defaults stand unless they say otherwise)

| decision | default | the other choice |
|---|---|---|
| certified seeds a rung needs | all of them | 2 of 3 keeps more rungs readable, but one unsettled seed hides |
| whether `frozen` counts as certified | yes, under its own label: no move is accepted and the graph is kept, so running longer gives the same graph | refused would drop about 18% of equilibrium sizes at small N |
| heal tolerance | the calibrated per-probe tolerance the register already uses, not a second rule ("2 combined standard errors" in the document) | tighter replaces more prior values, looser confirms more |
| whether heals apply themselves | offered; applying is a separate, logged step | automatic is faster and leaves no review point |
| gate the equilibrium regime now or after C10 | now, reported apart | waiting keeps equilibrium results visible, unverified, longer |
| the budget of a longer chain | no scalar: what the refused run's own record says it needs, within the start's room (987's prices); over the room, the rung stays refused and says so | the document's 1.5 (enough for ×64 at 256k); the operator, 19:20: "isnt the exact point of our fix in never needing to guess that scalar again?" |
