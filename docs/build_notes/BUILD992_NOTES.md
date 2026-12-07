# Build 992: the checks settled on known answers, and the certificate counts over the late run

**Type: science, deliberately** (the P0 of 2026-12-06 19:14, C10, R5 and T7; the order the operator agreed at 23:04:
"build for what creates the most stable reliable base"). Made on 991. The science freeze is re-anchored for
`measurements/certificate.py`, `scaleflow/equilibration.py` and `scaleflow/certified.py`; the Rust half is not
touched; the schema is 966's. **Outputs of laws move**: equilibrium seeds that reached their answer are certified
where 991 refused them. The rule is named `gsd-certified-2` and the certificate `every-chain-certificate-3`.

## The audit, its criterion first

`graph_scale_dynamics/resources/readings/certificate_audit_criterion_1.json` was committed at 2026-12-07 00:05Z,
before any of its runs; one pilot run had been seen and is named in it. `tools/certificate_audit.py` (new) draws the
laws, makes the runs two at a time and judges them; the runs are
`graph_scale_dynamics/resources/readings/certificate_audit_1_runs.json` (each run's last two checks) and the judged
reading `docs/readings/certificate_audit_1_judged.md`. Every run uses study 187's blind policy with the budget
lifted, so only the checks stop a run.

- **K, a known answer.** One term, `edge_count`, in equilibrium: the engine's moves are Metropolis-Hastings with the
  add and delete proposals balanced, so the graph it samples is G(n, p), every edge apart, p = 1/(1 + e^c0). At N =
  64, 256 and 1,024, mean degree 2, 4 and 8, six seeds each, to x64.
- **B, 187's equilibrium laws** at N=256 whose every seed ended at the ceiling: the first 12 by the hash of their id,
  seeds 0 to 2, at x64 and x256.
- **C, 187's zero-temperature laws** at N=256 drawn the same way, under 991's doubling.

## What it found

**C10: the certificate was too strict.** All 54 runs of K reached G(n, p) (worst 3.43 standard deviations; K1
holds), and the certificate certified 8 (K2 fails). 45 of the 46 refusals were too few effective samples. The cause:
each chain's samples were counted over the **last chunk** alone (`_last_chunk`), and the multiplier path often ends
with a short one (x56 to x64 is 96 sweeps), so with a correlation time of 6 to 15 sweeps no count could reach 16. An
exact answer was refused for the length of its last step.

**The change (gsd-certified-2): the samples are counted over the late part of the whole run** (its last 60%, every
chunk alike; `certificate.LATE_RUN`, the default; `LAST_CHUNK` stays selectable by `certificate_window` for an audit).
Judged again on K: **37 of 54** certified, every cell of N 256 and 1,024 at mean degree 2 and 4 six of six, and K1
still holds (worst 3.07). On 187's laws (B), 7 of the 36 seeds are now certified at x64, where none was, and **all 7
held their structure to x256**; at x256, 13 of 36 are certified, and every seed certified only there had not moved from
its x64 structure (T7: 7 held, none moved; under 991's count 12 held, none moved). So the readings the old count
refused were, on this evidence, readings that hold.

**What still refuses the known answer** (K2 still fails, so the criterion's "sound" is not reached): the twin starts'
structural split, 12 of 54, mostly at N=64. It compares the chain from empty and the given chain on **one snapshot
each** against fixed limits (0.15 for the largest component's cycle-rank density), and at N=64 two samples of the same
G(n, p) differ by up to 0.72 there. Its noise cannot be measured yet, because the run records no cycle rank along the
chain; 993 records the structure at each check, and the limit can then be set from the chains' own spread. A few
refusals for drift (5) and samples at mean degree 8 (6) remain, each under its own noise. No rule was changed for them.

**R5: not borne out** on this sample. Of 65 chains that failed the rest test at a run's last check, 62 coarsen slowly
(their late share between 1% and 50% at both last checks) and none barely drops; the rest test refused what was still
improving. Under 991's doubling, 8 of 36 of these laws' seeds certify at x64 and 22 of 36 at x256: a longer chain is
what they need, which 991 gives them.

**B1 as written fails under the new count** (29 of 36 at the ceiling again, not 30): it predicted 187's refusals would
come again under 187's rule, and under 991's count they all did (36 of 36). That is the reproduction of 187's record
that T8 asks for, on 36 runs.

## Started in the sandbox

991's rehearsal folder (`main.py run --spec campaign_engine_survey.json --workers 2`, its campaign begun on 991) was
started again on 992 and ran ten minutes: the folder took the new build in place, 309 measurements were certified
under `every-chain-certificate-3` beside the 380 of 991's, longer chains stayed one a law and size (28 for 25 laws), and
no run failed.

## One correction to 991's notes

991 said the starts reading's `references` turned false on one law's outputs. That was the clone the comparison ran in,
which lacked the calibration table (`calibration/probe_calibration.json`, ignored by git); with the table the flag does
not move. The cells of the four starts leaving the decision's facts stand as 991 said.

## Outputs of one law

`tools/outputs_of_a_law.py --against` the record 991's tree wrote: 1,179 outputs move, all counts and words: each
chain's effective samples and correlation time, the certificate's contract, and the first code and words of each
refusal. No seed's end and no decision moves in that design (its runs end at its small cap either way).

## The tests

`tests/unit/test_the_certificate_counts_over_the_late_run.py`: the known-answer law at N=256 is certified counted
over the late run and refused counted over the last chunk, both at G(n, p); the rule's names; the committed audit
judges as written. Tests whose expectations move: the instrument's chunk test now reads both windows; the fingerprint
test's seed 0 is set at the ceiling on purpose, since it is certified now; the branch-in-time tests ask an
unreachable count of samples so their first run stays refused on purpose. The new readings are pinned in
`tests/fixtures/committed_readings.json`.

## Verification

4982 passed, 41 skipped in 1738.56s (3 lanes at once)
