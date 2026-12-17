# The budget tied to size: larger sizes get fewer moves per node, and the rest test cannot see it

Status: item 1, the floor, built at 1064 and armed by a design (`scheduling/run_length_floor.py`), read where a run
ends since 1069; item 2 read at
1063 (`observability/doubling.py`); items 3 to 6 are builds 1066 and 1067 of `docs/agent/past/PLAN_1061.md`; from the
operator's session of 2026-12-11 on study 192's dex (`dex_192_2026-12-11T18-26-25Z`) and
build 1056

**The question** (the operator, 2026-12-11 19:46, on C67 at 262,144: "is the beginning to settle? or beginning to
accelerate?"; 19:48: "how can we know which one of the many candidates/laws we should look deeper into and why?" and
"we still dont have a 100% rock solid algo to determine if/when our thermalization is truely settled or not?"; 20:16:
"how do we heal this tie?"). The tie: for a quarter of the dex's laws, how many moves per node a chain runs depends on
its size, so a trend over N can be a trend over budget. Everything below was read from the dex's tables, not from the
code: the session's search of build 1056's code was refused, so each place in the code named here is for the build to
find. "Moves per node" is `moves / n` of `chain_runs`; the page's "sweeps" (A13) read as 4 moves per node.

## What the session found

**C9's law 23b6e2e4… is under-run at 65,536 and up, not a new geometry there.** On paper every node wants degree 2
(36.91478 a node; degree 3 is 37.24621, degree 1 is 37.80707), a set of rings. At 64 to 16,384 the chains end at
⟨d⟩ 2.0000 to 2.0006; at 65,536, 262,144 and 1,048,576 at 2.0012 to 2.0025, and with them the page shows energy
+0.0007 a node, the giant component at 1.0, reach flat near 2,000, d_V near 1.1, the Einstein ratio falling to 0.93.
The surplus is degree-3 junctions acting as long-range shortcuts: one junction costs 0.4442 above the ring (its site
term plus three neighbour terms), which accounts for the +0.0007 exactly. The chains' budgets: `sweeps_multiplier` 4
at 64 and 256, 16 at 1,024 to 16,384, 1 at 65,536 and up; moves per node 240 to 960 at 64 and 256, 960 to 1,920 at
1,024 to 16,384, and 240 at every size from 65,536 (262,144 and 1,048,576 from campaign 8). No chain `ended_at_cap`;
all are certified. Extra edges per node depend on moves per node, not on N:

| moves per node | sizes | chains | extra edges | per node |
| --- | --- | --- | --- | --- |
| 240 | 64, 256 | 24 | 3 | 6.5e-4 (95%: 1.3e-4 to 1.9e-3) |
| 240 | 65,536, 262,144, 1,048,576 | 72 | 28,516 | 8.6e-4 (the three sizes within 2%) |
| 960 | 1,024, 16,384 | 32 | 47 | 1.7e-4 |
| 1,920 | 1,024, 4,096, 16,384 | 40 | 18 | 7.6e-5 |

At one size, more moves leave fewer: at 16,384 the seed run to 1,920 moves per node ends with 1.0 extra edge a chain,
the two stopped at 960 with 2.9. The density falls about as moves^-1.2: the junctions meet and cancel slowly, a
coarsening, not a trap.

**The rest test is blind at that scale.** A15's late descent share is a share of a chain's fall: the whole junction
energy is 3.1e-4 of the empty start's fall and 8.1e-7 of the random start's (1.8e-5 of the current energy, if that is
the denominator), 30 to 10,000 times under the 1% line. A15's 65,536 to 1,048,576 lines end near 1e-4, not at the
floor, so those chains were still falling when they stopped. In C67's law the triangular chains carry
`sweeps_multiplier` 1 at 65,536 and 262,144 and still ran 1,920 moves per node, so the multiplier alone does not set
the budget: what stopped 23b6e2e4…'s large chains at 240 is the rest test or the schedule of its checks.

**It is not one law.** Of the 410 laws in the dex with probe readings at two or more sizes, 109 have a start whose
largest sizes got fewer moves per node than a smaller size did (a half, a third, an eighth and less; mostly landing
at 16,384 and 65,536; none from chains at a cap). Counting every start, probed or not, 235 laws have such a size, 287
of them as a dip in mid-series with the largest size back at full budget.

**Where the budget is matched, a trend over N stands.** C67's law 2d87fd91…, triangular start: 1,920 moves per node at
every size from 1,024 to 262,144, no chain at a cap, analysis-5.3.0 at every size; only the campaign changes at
262,144 (8, against 2). The graph has settled (⟨d⟩ 20.87, 20.80, 20.80 from 16,384, its standard error 0.24 to 0.03;
giant component 0.85 to 0.87), the walk probes are flat (d_s 1.305 to 1.324; d_w 2.799 to 2.808, its seeds' spread
widening, 0.028 to 0.073), the ball probes moved in the last step only (d_B 1.721 ± 0.020 to 1.844 ± 0.011, z 5.4;
d_V 2.027 ± 0.056 to 2.179 ± 0.021, +0.15, 2.5 standard errors). The same law's fcc chains all stop at a cap with ⟨d⟩
exactly 32.0, so its "keeps fcc" is the cap.

**Three seeds cannot rank hundreds of laws at 3σ.** 22.6% of the dex's 2,955 last-step probe readings clear 3σ, where
about 4% would by chance on 4 degrees of freedom; after false-discovery control at 5% (Benjamini-Hochberg) a step needs
about 5.2 standard errors to count.

**Smaller things.** 78 of 281 repeat readings of the same law, size and seeds differ (14 laws; up to 0.22 in d_V at
4,096). Campaign 8 records 0 s for most 262,144 chains, which is why the page's "each start" shows 0 s there. C9 and
C67 are class names (`entry.classes[].name`), not campaigns.

## The work

1. **A size's floor (fleet).** Find where `sweeps_multiplier` is set and what ends a chain before its budget (the rest
   test, the schedule of its checks). Then no size of a law and start runs fewer moves per node than the most any
   smaller size of the same law and start ran (the running maximum), whatever the rest test says, and the push prices
   it. For 23b6e2e4… at 1,048,576 that is about 30 min a chain at 1,920 moves per node, against 3.7 min now (chain
   time, from the dex's `seconds`).
2. **Rest read on what is reported (measurements).** A size is at rest when doubling its moves at the same N moves
   ⟨d⟩, the giant fraction and each probe read at that size by less than two standard errors of its seeds. The 1%
   share stays, as a record. Where the law has an on-paper value, the gap E - E_paper a node is read beside it, as an
   absolute. At zero temperature, optionally, the count of moves still downhill at the end: every local toggle, a
   sample of the global moves. Costs at most one doubling a size; the pairs are healing data.
3. **No trend across a budget change (certificate, then dashboard).** Two sizes whose moves per node differ by more
   than 5% are not drawn as a trend, voted or scored against each other; the page says "budget differs" between them.
   A13 in moves per node. A15 also in absolute units (energy a node above the on-paper value, or ⟨d⟩ minus its target)
   beside the share.
4. **Repair the under-run cells (fleet, then cleaning).** Each under-run size run again at the moves per node of the
   smaller size that ran most, priced from the dex as single-core chain time over all seeds (probes extra; for
   23b6e2e4… the probes were most of a seed's time):

   | laws | cells (law, start, size) | run again | extended from where they stopped | cells with no time recorded |
   | --- | --- | --- | --- | --- |
   | the 109 with a probe reading at stake | 2,028 | 37.6 h | 30.0 h | 16 |
   | all 235 | 4,251 | 47.9 h | 36.4 h | 23 |

   The largest parts are 65,536 (13.4 h) and 23b6e2e4…'s 1,048,576 (11.6 h); no cell is above 1.5 h. Order: the first
   cell is 23b6e2e4… at 65,536 (about a minute a chain at 1,920 moves per node); then one law a class, its class
   accepted if its probes stay within noise and run again whole if they move. Old readings are marked under-run, not
   deleted: each with its rerun is a doubling test. Whether `artifact_store/resume_state.py` and `engine/checkpoint.py`
   (in build 1056's file list, not read) can extend a stopped chain decides between the last two columns.
5. **The triage as the reading a plan picks pushes from (science).** `law_triage.csv`, one row a law and start, in
   this order: (a) comparable: the last two sizes within 5% in moves per node and no fewer than any smaller size; no
   chain at a cap; certified and not held back; repeat readings agree; standard errors present; (b) a real trend: the
   last step over its combined standard error (floored at 0.01), a t p-value on seeds - 2 degrees of freedom,
   Benjamini-Hochberg at 5% over all probe steps; (c) the probe families split (one of d_V and d_B, or of d_s and d_w,
   has a real trend while every step of the other family is under 2 standard errors), else one more rung can tell
   half the last step from the same step again by 2 standard errors; (d) set apart: no fixed dimension to settle to
   (the reading's small-world, log-diameter or exponential-growth flag at the largest size, or reach growth implying 5
   or more dimensions); within a group, the cheapest next rung first. All thresholds are the session's picks. By each
   law's best start: 14 push with families split, 23 push where one rung can tell, 26 with no fixed dimension, 199
   fix first (104 for fewer moves per node at the larger sizes, 98 not certified or held back, 22 noise unknown, 19
   budgets differing between the last two sizes, 4 repeat readings disagreeing), 148 with no trend past the noise.
   The 37 push laws fall in 13 classes and one unclassed law, 13 of them in C47: one law a class is the push list,
   mostly 16,384 to 65,536, and C67 to 1,048,576 (13.9 to 20.6 h and 9.6 to 9.8 GiB a seed, on the page's price).
6. **Seeds before sizes where the noise decides.** For laws in "no trend past the noise" and near the cut, +3 seeds at
   sizes already run (standard errors fall to about 0.7 of today's) before any push.

## Criteria before readings

* 23b6e2e4… at 65,536, three seeds at 1,920 moves per node: the large-N reading is the budget if extra edges fall to
  about 5 a chain (1,024 to 16,384's rate at that budget predicts 5.0; today 56.1) and ⟨d⟩ to 2.0003 or less; it is
  the size if they stay near 56.
* C67 at 1,048,576: a d_B step under +0.06 reads settling, +0.12 or more does not (3.8 standard errors apart if
  1,048,576 is as noisy as 262,144); d_V by the same rule tells them apart at 2.5; d_s and d_w cannot in one rung.
* After item 1, a test: no study writes a size with fewer moves per node than a smaller size of the same law and
  start.
* After item 3, the law page of 23b6e2e4… shows 65,536 and up as "budget differs" until they are run again.

## Left open

* What ends 23b6e2e4…'s large chains at 240 moves per node, and whether `ended_at_cap` is a degree ceiling of 32
  (C67's fcc chains end at exactly 32.0).
* Why 78 of 281 repeat readings of the same seeds differ.
* The 0 s timings of campaign 8 at 262,144.
* A15's denominator (a chain's fall or its energy); A16's units.
* The small-world flags are kept a size for all starts together, so a start can be set aside for a sibling.
* C67's triangular start reads d_s near 1.32 and d_w near 2.8, close to a 2D percolation cluster (about 4/3 and 2.87):
  a hunch only; d_V at 2.18 does not fit it.
