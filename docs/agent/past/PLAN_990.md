# The plan from 990: certified readings first, then the plan the operator approved

Written at 990, the handover of the session that made 985 to 989, for a context that opens this archive with
nothing else (the operator, 2026-12-06 19:48: "planned for the next clean agent context to start from, not needing
any further instructions beyond the archive itself"). The numbers go in the order the builds are made; a build is
gated by `tools/package_release.py` and delivered as its archive alone; two gates run at once
(`docs/agent/ENVIRONMENT.md`, section 9).

## Where it stands at 990

- **The P0** (the operator, 2026-12-06 19:14, `docs/agent/CERTIFIED_READINGS.md`): a reading exists only where its
  seeds are certified. **989 made the gate**: one definition of certified, refusal at the rung, the class `unread`,
  the score on certified seeds alone, no budget stop labelled at rest (T3 and T4 pass). Every reading made before 989,
  in every dex, bundle and study folder, is unverified prior data.
- **Study 187** runs on 969 on the operator's host (`/data/projects/GSD/187/main`). Its readings are all prior data.
  Its newest dex is `dex_187_2026-12-06T18-23-58Z` (gsd-dex-3, made 18:23:56Z, 31 columns a chain row, no seed's
  verdict), sent at 19:39 and held outside the tree: ask the operator for it again by name, with the bundle of
  17:41Z (`study_187_2026-12-06T17-41-20Z`) if the heal's report is to be set beside the figures of
  `CERTIFIED_READINGS.md`. Study 188 waits for the builds below.
- **The dex as the root** (988): what a folder reads in crosses into what it writes only once verified here; the dex
  is written every hour a seed was read, and at once when a seed of an hour or more is certified at rest and probed
  (989). A dex in `import/` is a pool of suggestions.

## The builds

| build | what | done when |
|---|---|---|
| 991 | **Run length, and the branch in time** (C5, C7) | T2 here; T1 asked of the host |
| 992 | **What you see** (C8) | T5, T6 |
| 993 | **The dex v4: quarantine, verify, heal** | T8, then T9's report sent |
| 994 | **Starts made extensible** | the eight starts are eight instances of one type, a ninth uploaded and run here |
| 995 | **The zone made solid** | Z32's search gives the degree anchor a bracket, no "+0.0%" |
| 996 | **Names and pages** | no page shows a study's code as a name; a committed reading not a byte apart |
| 997 | **Study 188 designed** | its criterion committed and rehearsed here, a dex arm and a blind arm |
| 998 | **The handover** | |

**991, run length and the branch in time.** C5: at zero temperature the multiplier doubles (30, 60, 120 sweeps); a
chain with no accepted move is dropped from the minimum of effective samples (or effective samples are not read at
zero temperature at all); the confirming chunk is sized after a first pass so that it fits. C7: a refused rung
orders a longer run automatically and the ladder does not advance on it (`decisions/engine.py`,
`db/decision_store.py` `enqueue_seeds` and `_longer_chain`; the `longer_chain` rule extended from d_s sampling refusals
to `NOT_AT_REST` and `AT_CEILING`). And the decision engine's own rung cells (`decisions/every_chain.py`, which call
`rung_summary` on every seed) read certified seeds only, the last consumer the gate left open. **The branch in time**
(the operator, 19:48: "not a recovery, just a different branch of the same origin and its main difference is
literally just in time ... we want to see its actual curve of change go down, and not just get cut off by our budget
engine"): a run is deterministic, so a refused seed's run is the beginning of its own certified run. Keep the last
saved state of a seed that stopped refused (today a job's checkpoint lives only while the job does: find where a
finished job's checkpoint is dropped, `one_shot` `RESUME_CONTRACT`, `tests/unit/test_resume_after_a_stop.py`), and
let the longer run continue from it, on the same branch, rather than start over. The budget of a longer run is no
scalar (the operator, 19:20): it is what the refused run's own record says the next chunk needs (`rung_terminal.work.next_chunk_predicted`),
within the start's room as 987 prices it (`operations/start_costs.py`); over the room the rung stays refused and says
"needs X, room Y". T2 here; T1 (S187-Z13-G0 at 262,144, campaign 11's seeds 3 to 5, run again) is three seeds at 256k,
too large for the sandbox: written as a press for the host, with what it must show (the random start's largest
component near 0 at rest, or refused; 0.238 never read).

**992, what you see.** C8: the A-grid (`resources/ui/candidate.html`: `tcMeetAcross` A13, `tcCheckFamily` A15,
`tcChainSettled`) draws a refused rung as a gap with "refused on every seed: not at rest" and a tooltip naming the
failure, as the probes' refusals are drawn; the cross-N tooltip says "k of n certified", never "3 of 3 seeds" for
seeds that did not certify. The law page shows each start's curve of change over the run (`chains_course` is
recorded already), so rest is seen, not inferred. T5 and T6 (every rung read ends below A15's 1% line).

**993, the dex v4: quarantine, verify, heal.** Read `gsd-dex-3` (and `gsd-dex-2`) as before; its readings enter as
`unverified_prior` (`operations/dex.py`; `operations/dex_export.py` already keeps what is not verified here out of
what a folder writes). A verify-and-heal command over a dex: each prior reading run again on this build from the dex
alone (each chain row names its run, `tools/zone_benchmark.py`), continued in time where its state is kept (991);
refused loops to the cap and stays `refused`; certified is set beside the prior value within the calibrated per-probe
tolerance the register already uses (`register.comparison_of`): `confirmed` or `replaced` with the difference
recorded. Verification offers each heal; applying it is a separate, logged step. The dry run over
`dex_187_2026-12-06T18-23-58Z` is T9: counts per heal state and every class that changes, sent to the operator. Then
the v4 export, every field of `CERTIFIED_READINGS.md`, "Dex v4", with the operator's additions of 19:39: the UTC time
of every recording in the hashes; each certificate's last verification, reset by each verification; expiry after a
window (theirs to set; advised 30 days since the last verification) into the folder's history; the curve of change
chunk by chunk. T8 (the same seed and sizing path on 969 and the new build, bit-identical) before any heal is applied.

**994, starts made extensible** (the operator, 2026-12-06 19:14: a decision long ago is reversed; the starts were
bundled tightly because they belonged together; now a start is one selectable among many: "we default include 8 but
it can dynamically change on demand/preference, and can be extended with whatever custom graph of your own you want
to start from ... add it to the dex and it should be asked, a new page perhaps for managing/uploading the 8 starts,
with 8 defaults already in place set in stone as reference examples ... a 'start' is generalized so its extensible, a
design approach we want to keep everywhere feasible/meaningful, which is part of the core simplification/
condensation, is to make it fully extensible & portable"). One `Start` type in the code (its name, colour, ⟨d⟩, the
graph it builds or the file it reads, its fingerprint); the eight as eight fixed instances, the references; a Starts
page to see them and upload a graph of one's own; a design names its starts; the dex carries each start's
definition, and a dex that brings a start this folder does not have asks the operator before it runs. Today the eight
are spread over `observability/conditions.ORDER`, `measurements/starts.py`, `measurements/shaped_starts.py`,
`calibration/start_reading.py`, the designs' `given_starts` and the pages' colours: one home for each.

**995 to 997** are the plan the operator approved on 2026-12-06 17:22, moved down (`docs/agent/past/PLAN_985_993.md`,
"The eight builds", for what was found behind each): the zone made solid (an edge inside the first step halved as
any other; a term no part of the core gives the law without it, stepped on the rest; the central law read on both
sides; the judges' disagreements counted); names and pages (`C1 a7fe~b23ac64b~d0fb`: the class numbered by the dex,
the hash's first 4, middle 8 and last 4, no widening; the composition as a balance; `docs/agent/REVIEW.md`'s
redundancy items on the pages); study 188 designed, a dex arm (the healed dex 187, read in, checked, exported clean)
beside the same design blind, "to compare how the zoning behaves if it doesnt already contain a dex, it should still
be able to assemble the same dex over time given enough data" (the operator, 17:22).

## Recorded, not planned (the operator's, for after the instrument settles)

- **The random stream as its own parameter** (20:17): an integer names each run's stream (0 the engine's Mersenne
  Twister, `engine_rs/src/mt.rs`; 1 the digits of π; anyone's own after), kept in the dex beside each run. The
  benchmark: started blind on one's own stream, how fast x zones are confirmed; the distributions of classes and
  readings should not differ between streams, "and if there is, that would be extremely interesting data". π by the
  BBP formula, which gives the n-th hexadecimal digit directly: 4 bits a digit ("im quessing 4 per will be enough"), a
  seed an offset into π, every stretch checkable by anyone. Limits: π's normality is unproven; BBP is slow per digit,
  so π seeds a fast generator or drives whole runs only at small N. The Rust engine is open since 20:39, so the
  stream goes into both engines.
- **Disputes** (19:55): "show me your thermalization process": a reading's claim is its described run (checkpoints,
  curve, certificate); anyone who runs it again reproduces it to the bit or continues it and shows another end, and the
  two curves settle it, within one class.
- **Transitions, the second primitive** (19:55): classes are the first (what a law ends as); transitions are where,
  along a path through the parameters, a law's class changes. Numbered in the order found, re-anchored as the blind
  search fills; they teach the curve of which pool gets which resource, which starts 100% blind.
- **The blind run that classes as it discovers** (19:39): it re-plans its own path from its own new readings; the blind
  arm of 188 is its first form.
- **Directed edges** (19:39): undirected, directed, mixed and combined, compared on the same term set: what merges into
  one scalar, what differs only by its exponent and whether that is a weaker coupling; nothing aware of N ("the
  system shouldnt need to be aware of total system size to remain coherent within its own local boundaries").
- **A proof in Lean** (19:55) that a law's class cannot be had without running it. Advised as the target: undecidability
  of the class map for a rich enough term set (a halting-style reduction), or P-completeness for a restricted one;
  not "outside NP" (running t steps of a local rule is polynomial in t).
- **The later items of the P0**: C9 (the trend panel), C10 (the equilibrium certificate audited), R5 (the rest test's
  conditioning), T7 (laws at the ceiling at double length).
- **Standing**: the engines' two faults no request reaches (`docs/agent/past/PLAN_985_993.md`, "The engines' doors"), open
  since the operator lifted the freeze (2026-12-06 20:39: "we can touch the rust too, we can frankly unfreeze
  everything"; a change to an engine is a science change, explained and re-anchored, read against the reference the
  dexes hold); one table of a campaign's parts; the pull requests of 928 on, opened by a session that can push.
- **Each folder its own tree of values** (20:39): what it verified itself, disputed and revised by its own runs; its
  reach in N set by its memory, start by start, as 987 prices it (a seed must fit in RAM; 92 GB reaches about 1M).
