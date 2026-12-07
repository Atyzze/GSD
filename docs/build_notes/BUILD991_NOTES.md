# Build 991: run length, a refused rung runs on from its own saved state, and 187's record pinned

**Type: science, deliberately** (the P0 handover of 2026-12-06 19:14, C5 and C7; the branch in time of 19:48; the
operator's word at 22:51, "build build, agreed with all the latest recommendations so far", and at 23:04, to build
for the most stable, reliable base first and start study 188 later from it). Made on 990. The science freeze is
re-anchored for `scaleflow/equilibration.py`, `scaleflow/one_shot.py` and seven files of `decisions/` (`depth.py`,
`engine.py`, `every_chain.py`, `evidence.py`, `gates.py`, `replay.py`, `rungs.py`); the Rust half is not touched; the
schema is 966's. **Outputs of laws move**: a zero-temperature run grows by doubling, and a refused rung now runs
longer by itself instead of sitting idle. That is the build's purpose.

## What it changes on a host

- **At zero temperature the run doubles** (C5, `scaleflow/equilibration.py` `next_multiplier`). The multiplier went
  4, 13 or 15, then the cap, because the effective-sample count reads nothing where no move is accepted; now it goes
  4, 8, 16, 32, 64. Six zero-temperature laws of 187 run at N=64 on both paths:

  | law | 990 | 991 |
  |---|---|---|
  | 37e212d6f3dc | x4, x13, x64: ceiling | x4, x8, x16, x32: completed |
  | 692e4602280a | x4, x15, x30, x60: completed | x4, x8, x16, x32: completed |
  | 16a2a129606c | x4, x14: completed | x4, x8: completed |
  | 05d12fd865e9 | x4, x14, x64: ceiling | x4, x8, x16, x32, x64: ceiling |
  | 281756d9bdb0 | x4, x14: completed | x4, x8: completed |
  | 6d0b16b7ae46 | x4, x13: completed | x4, x8: completed |

  One law that ended at the ceiling now completes; every completed law needs fewer sweeps or the same.
- **The confirming chunk fits** (`scaleflow/one_shot.py` `confirming_chunk`): after a first passing check, where the
  doubled chunk would not fit the seed's budget, the largest chunk that does is run as the second look, so a seed at
  rest is confirmed instead of stopped at its budget (T2's test: x4, then x6, completed, at rest).
- **A refused rung holds the ladder and runs longer** (C7, `decisions/engine.py` `at_a_refused_rung`). A rung whose
  seeds did not all certify is kept as a `Rung` with its `refused` block. No size above it is bought. The same seeds
  run once more as a longer chain, to x256 at most (four times the one-shot cap), its budget priced from the seeds' own
  work per multiplier, not a scalar. A longer chain that is refused again parks the law, everything it measured kept.
  A size where some seeds reached the mean-degree cap and others did not parks the law: it reads as no one graph. A
  size where every seed reached the cap reads as too dense, as before.
- **The stall it ends.** Since 989 a refused rung's summary carries no mean degree, so `rung_from_entry` dropped it
  and the rung vanished from the engine's view: the engine bought the same size again, the store made no job, and the
  decider recorded `buy_made_no_work`. The law sat idle. Its rung is read now (`decisions/rungs.py`), and replay
  carries it (`decisions/replay.py`).
- **The engine's own cells read certified seeds only** (`decisions/every_chain.py`): a start's cell at a size is
  built only where every seed of it is certified, the last consumer 989's gate left open.
- **A gate of its own**: `refused`, operational, not salted (`decisions/gates.py`); the longer-chain stream now also
  covers rungs whose seeds did not come to rest. The map has 41 streams (`docs/diagrams/gates_and_streams.svg`).
- **The branch in time** (`services/worker/branch.py`, contract `gsd-branch-in-time-1`). A longer chain names each
  seed's last saved state (`db/decision_store.py` `saved_states`: the run's checkpoint artifact, where it is still
  present or in RAM scratch). The worker writes it as the new job's resume state before the child starts, so the seed
  goes on from where it stopped, on the same branch, instead of starting over. Its run records where it came from
  (`rung_terminal.branch`). Where the saved state is gone, the worker says why (`branch_in_time` in the worker's log:
  "no longer kept") and the seed starts over. A host restart empties RAM scratch, so that is the usual case after one.
- **One law's outputs** (`tools/outputs_of_a_law.py --against` the record 990's untouched tree wrote): 26 move, all
  of one kind. The cells of four starts (random, square, cubic, 4D) leave the decision's facts on both engines, and
  the starts reading's `references` reads false: in that design those starts' seeds end at the ceiling, so they are
  not certified. The decision itself does not move (complete the rung, 2 of 3 seeds).
- **The rule's revision stays 782.** The new rules act only on rungs that carry a refusal, and no decision recorded
  before 989 has one; a replay of every older decision gives what it gave. `one_shot_cap` joins the policy's set
  fields at its default (64), so no fingerprint moves.

## 187's record, pinned

- **`resources/readings/study_187_record.json`** (contract gsd-study-record-1, `tools/study_record.py`, which now
  reads a dex folder or its archive of any contract): dex 187 of 21:41:31Z, 376 laws, 352 of them read, 328 at two
  sizes, 170 zones, 39 classes under scheme 916. It is the base study 188 is read against.
- **`resources/readings/study_187_certified_census.json`** (contract gsd-certified-census-1, new
  `tools/certified_census.py`): how much of 187 the rule of 989 lets through, from each law's latest decision record
  of each size in the bundle of 21:35:43Z (4,070 laws, 14,017 sizes):

  | sizes all certified | 64 | 256 | 1,024 | 4,096 | 16,384 | 65,536 |
  |---|---|---|---|---|---|---|
  | zero temperature | 87.3% | 84.8% | 81.6% | 73.7% | 53.8% | 55.0% |
  | equilibrium | 44.4% | 41.4% | 43.9% | 32.5% | 12.8% | 15.8% |
  | equilibrium, completed only | 24.3% | 23.9% | 26.8% | 29.8% | 11.7% | 10.5% |

  The P0's "near a quarter" in equilibrium is the last row: it counted completed only, and a frozen seed certifies.
  Of the 352 classed laws, 23 ran both class sizes in these records and 6 are certified at both; none of the 5
  equilibrium ones has a certified class size. The zone search, the dex's verify and the push write no decision, so
  their seeds are not in these records.
- Probes took 18.8% of 187's fleet time (68 of 360 hours), 22% to 27% in the blind draw and 9.5% in the push, read
  from the bundle's chain and probe times; the question of their share in a seed's budget is the operator's.

## Started once in the sandbox, and what that found

The build was started twice in a scratch clone with its own PostgreSQL (`main.py run --spec
campaign_engine_survey.json --workers 2`, blind laws on the base block), as a build that changes what the fleet runs
must be. **The first start found two faults** the tests had not:

- **A longer chain ordered again and again.** While a law's base block is not whole, `DecisionStore.law_evidence`
  returned before it said at which sizes a longer chain had run. The engine never saw that a refused rung's longer
  chain had run, and asked for another, twice as long: in 18 minutes 11 laws ran 54 longer chains at N=64, from x128
  to x8192, and 6 runs failed past their budget. Now every evidence that has rungs says which ran a longer chain, and
  a longer chain is never asked for beyond its cap (four times the one-shot cap).
- **Seed 0 always started over.** The worker read a saved state's seed of 0 as no seed (`same_seed`), so 50 runs of
  seed 0 began again from nothing instead of going on from their own state.

**The second start, with both mended** (22 minutes): 18 longer chains, one a law and size, for 15 laws; 39 longer
runs, every one continued from its own seed's saved state, seed 0 included (13 runs); 20 of them came to rest (17
completed, 3 frozen) and 19 stayed at the ceiling. Of the 12 laws whose longer chain at N=64 had ended, 7 were parked
as refused, everything they measured kept, and 5 went on to the next size. No run failed. Tests now hold both faults
(`tests/integration/test_a_longer_chain_postgres.py`, the base block's evidence; seed 0 in
`tests/unit/test_a_longer_chain_continues_its_own_branch.py`).

## T1 and T2

T2 passes here (`tests/unit/test_zero_temperature_runs_double_their_length.py`). T1, S187-Z13-G0 at 262,144 on
campaign 11's seeds 3 to 5, cannot run in the sandbox: on the host its seed 3 took 1.8 hours for its first two chunks
and was still changing. It is the host's press, with the heal of dex 187 at 997 (`docs/agent/PLAN_991.md`). It passes when the random start reaches rest, its
largest component near 0, or is refused. 0.238 can no longer be read since 989: an uncertified seed is refused.

## What it does not do yet

The zone search, the dex's verify and the push decide their own runs: a refused reading there stays refused and is
not yet run longer by itself (995 makes one zone rule). A saved state is kept only as long as RAM scratch keeps the
checkpoint (the law not yet ended, no newer done job with a longer run); keeping it on disk for a later heal is 994's,
with the dex v4. The pages still draw a refused rung as no point, not yet as a gap with its note (993). C9, C10, R5
and T7 are 992's.

## The tests

`tests/unit/test_zero_temperature_runs_double_their_length.py` (T2: the doubling path, the confirming chunk under a
tight budget); `tests/unit/test_a_refused_rung_runs_longer_and_holds_the_ladder.py` (the rung kept, the ladder held,
the longer chain priced, parking after a second refusal and at a split cap, replay); `test_a_start_s_cell_is_built_only_from_certified_seeds`
in `tests/unit/test_every_chain_earns_a_rung.py`; `tests/unit/test_a_longer_chain_continues_its_own_branch.py`: a
refused seed continued from its saved state ends bit for bit where one straight run of the same length ends, on the
Python and the Rust engine, for a plain and a cooling law, and for a seed stopped at its budget; the worker writes the
resume state from the checkpoint or says why it cannot, for seed 0 as for any other;
`tests/integration/test_a_longer_chain_postgres.py`: the longer chain names each seed's saved state while it is
kept, and a size whose longer chain ran says so while the base block is not whole;
`tests/unit/test_study_187_is_recorded_as_the_base_a_new_study_is_read_against.py`. Tests whose expectations
move with the build: the operational gates now include `refused`; the law that rests at the cap is run with a cap of
x8 to keep one pass at the cap (at the default cap it now rests by x8 and confirms at x16, where it jumped from x4 to
x64); the tiny runs of the five and eight starts are read as certified on purpose, since their cells now need it; the
engine sources are patched where the execution hash is now taken (`services/worker/branch.py`). The two readings are
pinned in
`tests/fixtures/committed_readings.json`; `tests/unit/test_gates_map_is_current.py` counts 41 streams.

## Verification

4979 passed, 41 skipped in 1739.53s (3 lanes at once)
