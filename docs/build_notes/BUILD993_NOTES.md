# Build 993: the twin starts told apart only beyond their own spread, and each run's two sides

**Type: science, deliberately** (992's finding; the operator's plan of 2026-12-07 03:50: four builds here, the fourth
the handover that lets study 188 start blind). Made on 992. The science freeze is re-anchored for
`scaleflow/equilibration.py`, `scaleflow/certified.py`, `measurements/certificate.py` and
`observability/chains_course.py`; the Rust half is not touched; the schema is 966's. **Outputs of laws move**: an
equilibrium seed whose twin starts differ in the cycle-rank density only as two samples of the same graph do is
certified where 992 refused it. The rule is named `gsd-certified-3`; the certificate stays `every-chain-certificate-3`;
each chain's course is `chains-course-2`.

## The structural split, from the chains' own spread

992's audit left one fault of the certificate on its known answer: the chain from empty and the given chain were
compared on one snapshot each against a fixed limit of 0.15 for the largest component's cycle-rank density, and at
N=64 two samples of one G(n, p) differ by up to 0.72. Since 993 that limit is three times the pair's own spread about
its late line, read from every twentieth point of the run as the other two split keys already were
(`equilibration._NOISE_STRUCTURE`: the cycle rank (edges, less nodes, plus components) over the largest component),
with a floor of 0.025. Judged again on part K of `certificate_audit_criterion_1.json`
(`docs/readings/certificate_audit_2_judged.md`, runs `certificate_audit_2_runs.json`):

| rule | known answer certified | refused for structure | 187's seeds certified at x64, held to x256 | at x256 |
|---|---|---|---|---|
| 991, the last chunk | 8 of 54 | 12 | none certified | 12 of 36 |
| 992, the late run | 37 of 54 | 12 | 7 of 7 | 13 of 36 |
| 993, and the split from its spread | **47 of 54** | **0** | 7 of 7 | 14 of 36 |

Every cell of N=64 at mean degree 4 is now six of six (two of six in 992). What still refuses the known answer, 7 runs,
is length, not a fault: too few samples at mean degree 8 (6) and drift (5), each a chain at its answer that a longer
chain certifies, which 991 orders.

**The drift test was audited and left as it was.** Its error is widened from the residuals' lag-one correlation,
capped at 0.8, which can undercount the correlation of a densely recorded chain. Widened instead by the residuals' own
correlation time (`certificate.BY_TAU`, kept selectable), it certified no more of the known answer (47 of 54, 4 refused
for drift against 5), so it was not adopted: a rule changes only where a known answer shows the fault.

## The two sides of a run

Each chain's course (`observability/chains_course.py`, the "over the run" tab) now carries, at each of its 40 points,
the energy's **+ side** (the terms whose energy is positive, summed, a node) and its **- side** (those negative), which
together are the energy; and each term's share a node at the run's first and last point. The engine already recorded
each term's component at every point; nothing new is run. On the law page the run tab shows them as a table under
its sixteen plots, a row a seed and start: the two sides at the end, and each term from first to last. A law that
rewards edges and holds degrees near 4 (`edge_count` -0.3, `degree_anchor` 0.4) starts from empty at +6.4 a node,
every node 4 from its anchor, and ends near +0.49 and -0.74: the anchor's price paid down as the reward is collected.
This is the operator's "two energetic +- groups" (2026-12-06 22:17); each move's change split by side is still later.

## The plan from here (the operator, 2026-12-07 03:50)

"plan and make 4 more builds here, the 4th one being the hand over for the new clean agent context, ideally, its also
the build that lets us start study 188 from scratch/blind (and then later on we import the dex to test/verify its
healing/mergin/verify capabilities)". So: 993 (this), 994 a dex with verdicts, 995 probes along the run, 996 study 188
designed and the handover (`docs/agent/PLAN_991.md`, rewritten). The zone rule with a dex, the heal of dex 187 and the
merge go to the next context. At 04:24 the operator withdrew the expiry of a verified reading ("once verified, ... it
remains verified"): 994 keeps when and under which rule each reading was verified, and nothing expires.

## Started in the sandbox

The rehearsal folder of 991 and 992 was started again on 993 and ran nine minutes: 530 measurements certified under
the new split beside the earlier ones, longer chains still one a law and size (39 for 36 laws), no run failed.

## Outputs of one law

`tools/outputs_of_a_law.py --against` the record 992's tree wrote: 3,328 outputs move, of two kinds only: every point
of every chain's course gains its two sides (2,800 points, with each chain's terms), and each check's certificate
gains the cycle-rank split's own spread and floor. No seed's end, no verdict and no decision moves in that design.

## The tests

`tests/unit/test_the_certificate_counts_over_the_late_run.py` (two samples of one G(n, p) at N=64 refused under 992's
limit and certified under their own spread; the rule's name; the second audit as judged) and
`tests/unit/test_the_run_carries_both_sides_of_its_energy.py` (the two sides sum to the energy at every point; each
term's first and last). The course's contract is renamed in `tests/unit/test_two_chains.py` and the page's smoke test.
The new readings are pinned in `tests/fixtures/committed_readings.json`.

## Verification

4985 passed, 41 skipped in 1904.58s (3 lanes at once)
