# Architecture

One process tree, one folder-local PostgreSQL, one blob store. Services coordinate only through the repository
(`db/repo.py`'s `Repo`, made of the `db/repo_*.py` parts) and never import one another, bar the executor, which
composes the worker and the analyzer (`tests/contract/test_boundaries.py`).

## The loop

1. **Proposer**: candidates for each active campaign not extend-only, while its base block has room
   (`spec.max_active_candidates + pool_min`). The controller admits a law while fewer than `max_active_candidates` of
   the campaign's laws are in their base block (`scheduling/admission.admission_slot`; a held law, one bought above
   it, or, up to one learning group, one waiting to learn, holds no place); the decider starts it.
2. **Jobs**, one (law, rung, seed) each, bought a rung at a time, leased by executor slots. A worker child runs
   `scaleflow/one_shot.run_one_shot` until the equilibration certificate passes twice (at zero temperature: every
   chain that decides at rest), the multiplier ceiling, the seed budget or the mean-degree cap, and writes a raw envelope (blob).
   Since 995 it also reads each running chain's four probes at the checks before its last, the chain from empty first,
   while their price (10,000,000 work units a node a chain) stays within `probe_share_along` (a quarter) of the work the
   run has done (`one_shot.probes_along`, gsd-probes-along-1); the price is kept apart from the run's work, so where a
   run stops does not move. The readings ride with their check, the compact evidence's `along` and the dex's chain
   rows; `observability/along.py` names the stretches where a chain's readings agree within twice their error.
3. **Analyzer child**: `scaleflow/one_shot.analyze_one_shot_envelope`, the four probes on the last chunk's recorded
   configurations, a probe valid where most read it; a cap-terminated envelope refuses all four. Since 906 a seed and
   its probes are one unit of work: the executor that grew the seed claims that seed's own probes at once
   (`executor._probe_what_it_grew`, `claim_analysis_job(producer_job=...)`) before it takes any other work; the
   queue's order serves only what that leaves: a seed's probes when its worker stops or its scratch is short, a probe
   retried, and graphs probed again under a new analysis version.
4. **Decider**: rung summaries, the phenotype, one engine decision per landed rung (`decisions/engine.decide`,
   `docs/DECISIONS.md`); from 65,536 only for a finite dimension on both chains (`decisions/structure_gate.py`, from
   each seed's census, `DecisionStore.law_structure`), from 262,144 only past `decisions/depth.bar`.
5. **Study runner, API, web**: the reports, the landscape, the dashboard.

The decision engine is the only mechanism that starts, continues or stops a law
(`tests/contract/test_one_decision_mechanism.py`). One exception: at a fleet start the repairs
(`operations/scratch_repair.py`, `operations/failure_repair.py`) set running again, once per rung, a law stopped
`failed` when every failed seed and analysis it had was lost to a full scratch or failed for the fleet. They write SQL
with no decision row (a `law_reinstated` event says why); the engine decides the law again when the rung is complete.
The let-through, `longer_chain` and the lanes are `docs/DECISIONS.md`.

## Campaigns, the search, and the fleet (`operations/campaign_control.py`)

A folder runs any number of campaigns, each with a frozen spec: its term set (`operator_whitelist`) is in
`science_contract_hash` and its grid in `search_policy_hash`, so a different experiment is a new campaign
(`clone_spec`, `derive_spec`, `create_campaign`, the parent recorded). What may change is what it is given: its share
(`workers_target`, 0 a pause), its extend-only switch and its law budget (flag `law_budget:<id>`: `top_up` proposes
nothing past it, `law_budget_reached:<id>` records it once, `budget_state` says **done** once nothing is in flight).

**A folder is a study**, chosen at its first start and recorded in `var/study.json` (`operations/study_record.py`,
`study.study_choice`); its name chooses nothing. No `--study`: the default study (`operations/study.py`, `start_study`:
`quadrant_specs`, every combination of `AXES`' two values, `zero_temperature` and `dense_cap`, each campaign with its
own search seed). `--study <id>` with a committed design
(`graph_scale_dynamics/resources/readings/study_<id>_design.json`, `operations/study_design.py`; the tree holds 169's,
170's, 171's and 172's, on 784's let-through rule, which every design must be on): its campaigns, each with its axes (an axis may be `drawn`), ladder,
budgets in work, starts, rules and law budget. A design may fix its campaigns' search seeds (`search_seeds`, one a campaign;
`study_design.seed_of`): every folder of it then draws the same laws, a law being drawn from its campaign's seed and
its index (`services/proposer/blind.law_stream`), and `--search-seed` is refused. Studies 169 to 172 do, a seed
a campaign, so their laws are their own; `tools/two_runs.py` reads a run against another of the same seeds.
A campaign of kind `perturb` (847, study 175; `study_design.perturb_laws`, `research/perturb.py`) draws nothing: its laws
are its holders, rebuilt laws each checked by its fingerprint (from the file its design names), and each holder's variants:
every real parameter (a term's coefficient, a power's exponent, beta at finite temperature, the locality and the swap
share where drawn) moved together by half to all of a radius, up or down, from a stream keyed by the study, the
holder, the radius and the variant, kept to 12 significant figures and to the declared space (the language's checks
and the proposer's `validity_problem`). A chain's random numbers are keyed by its law's fingerprint, so a variant at
1e-9 is the holder's physics on a new stream: the matched control. The design commits the laws' sha256, and `start`
refuses a tree that draws them otherwise; the campaign is a hand campaign, its laws inserted as proposed.
The default study is on 784's let-through rule too (`study.on_the_let_through_rule`).
The fleet stops at the host's physical cores (`scheduling/cpu.fleet_ceiling`, the operator's rule); `GSD_MAX_WORKERS`
overrides it.

**The search** (`services/proposer/blind.py`) draws each value uniformly from the grid: a list or an interval `{min,
max, spacing}`; `grid.per_term` overrides whole keys for one operator (`term_grid`); `betas` and `term_counts` apply
to the whole law. A draw is kept only if `is_valid` (a sparse phase reachable, `_bounded_below` on the reduced form,
the complexity budget); `equilibrium_identity` deduplicates physics written two ways; a campaign whose draws stop
finding new physics is `surveyed`. A grid names `sampler: blind-sampler-2`, the one sampler, draws each law from its own stream (`law_stream(seed, index)`), and may stratify
(`research/strata.py`) or draw in each operator's own unit (`units: "natural"`). A design since 795 leaves a
term out of its pool (`terms_left_out`: the campaign's `operator_whitelist` lacks it, `operations/study_design.without_terms`).

**A law's dynamics** is drawn the same way (`draw_dynamics`: `localities`, `local_moves`, `zero_temperature`,
`swap_shares`) into the `dynamics` block (`locality`, `local_move`, `zero_temperature`, `move_mix`), written only when
not the default so a law at the defaults keeps its id. Both engines run them draw for draw (`run_chain` in
`engine/engine.py` and `engines/engine_rs/src/lib.rs`): a local move toggles the edge between two neighbours of a node; zero
temperature accepts exactly the moves that do not raise the energy. `dsl.dynamics_regime` derives the regime,
equilibrium or zero temperature, and `dsl.dynamics_record` resolves every axis for a reader. The toggle is the one local
move (`dsl.LOCAL_MOVES`); a law or a grid that names another is refused as not one of them. A grid's `local_moves`, now
`toggle` alone, is still drawn from where a law draws a locality, so a design that lists it draws the laws it drew. The sampler audit (`proposal_locality`) is refused
beside a law's own locality.

**The fleet** (`services/worker/main.py::allowed_campaigns`) offers work first to the campaigns furthest below their
share; with none declared, each is owed an equal part of the running simulations, counting only work a claim could
take (`repo.worker_allocation(claimable=True)`). A share is a floor: with nothing to claim under any share, every
reserve is tried again for every campaign (`claim_simulation_for_owner`, two passes), and a slot over a declared share
is reclaimed only for a campaign under its own share with work queued (`repo.preempt_reason`, `db/share_floor.py`).
The Campaigns page divides the fleet all or nothing: every share is checked before any is changed
(`campaign_control.workers_problem`, 837), and a deletion checks its guard again under the maintenance lock. A
claim tries, in order:

1. the seed memory is held for ("Memory admission");
2. the half of the fleet owed it (`scheduling/fleet_halves.py`, the operator's): extension, every rung from 16,384,
   while it holds fewer than half the running simulations (the asking worker counted, the half rounded down), else
   base exploration; a half with nothing to claim hands the worker to the other;
3. within extension: a lane's rung (from 1,048,576) while fewer than three workers run one (`LANE_RESERVED_WORKERS`), a
   rung from 32,768 while fewer than two do (`EXTENSION_RESERVED_WORKERS`), each deepest first, then its rungs below the
   lanes by the priority each was bought at, then longest queued (741); within base exploration: a rung up to 1,024
   while fewer than two workers run one (`SMALL_RESERVED_WORKERS`), then the base block by queue priority;
4. last, the lanes past their reserves.

A seed refused for memory waits 5 s, and its worker claims again below that seed's size, in the same order, until
one is admitted or none below is left (747): a lane's seed that does not fit leaves the worker to smaller work.

Analyses are divided the same way (`services/analyzer/main.py::claim_analysis_for_owner`): extension's by the priority
its rung was bought at, then longest queued; base exploration's by queue priority (`decision_store.queue_priority`:
the base block's rungs, then priority 1, then 2, then released holds, each by N). No claim is made without room in the
scratch ("Scratch"). At a full lane an audit law's running seeds stop with their chains saved (`preempted_lane_yield`)
and resume later (`lane_resumed`, `db/lane_yield.py`).

**The controls** were campaigns of their own until 1001 (their laws and criteria: `docs/OPERATIONS.md`, "The controls,
and hand feeding"): the standing controls (`operations/standing_controls.py`, each law's given chain at its answer by
`given_start_by_law`, judged by `research/control_verdict.py` against `controls_criterion_2.json` or the design's
criterion, stamped `controls_judged_by`) and the positive control (`tools/benchmark_campaign.py start --kind control`).
Since 1001 no folder is given them (`standing_controls.ensure`, `NOT_MADE`); a folder that holds them keeps them as they
are, given only a law of theirs they lack, and the pages call their laws hand fed (`zone_live.CONTROLS`, the group
letter C). A law is hand fed through the import folder (`operations/hand_fed.py`): a `.json` list of laws, or a dex, is
read by the dex's own door (`dex.files`, `dex.is_dex_path`, `imports.is_bundle`) as a dex of laws alone
(`gsd-dex-1`, `made_by.hand_fed`), seeded into the study's campaign of what is read in with every law run
(`register.mode_for(hand_fed=True)`), its record and Home's Workers saying so (`study_seed.hand_fed`); the lattice law
leads the zones only once it is read in (`dex_check.known_first`).

**Reporting** follows the campaign last reported on (`campaign_control.reporting_focus`: the stored `home_campaign`
while it is live, else the newest active continuous one). `services/api/campaign_manager.py` is the Campaigns page's
payloads and actions.

## Limits (`scheduling/limits.py`)

`mean_degree_window`, `connectivity_floor`, `mean_degree_cap_armed_from_n`; the cap is enforced inside the engine
(`run_simulation(mean_degree_cap=…)`). The `disconnected` verdict reads the policy's own floor
(`engine.policy.connectivity_floor`, 0.5): from N=1024 a law whose largest component is under it and not growing
stops, less the let-through (`Policy.salt_share`). A seed's budget is its rung's entry in
`engine.policy.work_budgets`, the only copy (`limits.work_budget`), in units of the engines' weighted count of work
(806): the six parts every chain's move accounting counts (moves, energy evaluations, changes, list operations,
entries, tests) times the whole-number weights of `engine.policy.work_unit` (`gsd-work-unit-1`, a unit 0.1 ns of the
sandbox's process time, fitted once by `tools/work_unit_fit.py` and committed as
`graph_scale_dynamics/resources/readings/work_unit_fit.json`; a running study never moves it). No clock decides
anything a study records: no deadline reaches either engine, and the run is cut at its budget in work
(`scaleflow/one_shot.run_one_shot`): before each chunk it predicts that chunk's work from the last one's work a move
times the moves the next multiplier asks of the chains still running (`predicted_chunk_units`), and ends with reason
`budget` when the work done and the prediction would pass the budget. **Since 840 a chunk that passes the budget all
the same is stopped inside** (in 172, 127 seeds ran past their budget, since work a move can climb): both engines
weigh the chain's work every `WORK_CHECK_MOVES` (64) moves against the room the seed has left (`work_room`,
`engine.units_spent`), stop at the same move, and the seed ends with reason `budget` on its last whole chunk, the cut
chunk's work spent and its state dropped, so a seed cut inside reads what a seed refused that chunk reads. **Since 1017
a chunk after the first is cut chain by chain**, each in its own room (below, "A seed's budget in work is shared
among its chains"); only a chunk that cuts every chain it ran ends the seed so. **Since 943
the first chunk is cut at the budget too**: a seed's budget is a ceiling in every chunk. A seed cut before a whole
chunk it could be read from (`one_shot.PastBudgetBeforeAWholeChunk`, the class `past_budget_first_chunk` in its
child's terminal receipt) ends with nothing read and is never tried again (the worker's failure path, which gives it
no retry, and `failure_repair`, which counts it the law's own); its law is parked `over_budget` at that size
(`decisions/engine._decide`, from `DecisionStore.law_evidence`'s `past_budget_seeds`), a push ends at the size below
and the zone search skips the size (`first_chunks.past_sizes`). The price before a size is bought only saves the
waste of seeds bound to be cut.
`rung_terminal.work` (`gsd-seed-work-1`) holds the seed's units, moves, budget, its first chunk, at a budget end the
chunk it refused, and `cut_inside_a_chunk` (the multiplier, the chain, the move and the units spent) where it was cut
inside. A seed whose first chunk
would not fit is not started: the decision engine predicts it from the law's own seeds a size below
(`decisions/engine.first_chunk_prediction`: the median units a move of their first chunks, times their median moves
a multiplier scaled by the sizes' ratio, times the next size's first multiplier; since 943 the units a move grown as
they grew over up to three sizes below, the slope of their logs fitted and never below none, `growth` and
`from_sizes` in its facts; a longer chain at the same size from that size's own seeds, its reason saying so since
835) and parks the law by `over_budget` (`budget_gate`, an
operational stop like `failed`, no verdict and no let-through). `engine.policy.seconds_a_unit` turns units into estimated seconds for the pages and
the ETAs only (`limits.estimated_seconds`); the pages show each size's budget in units with its estimate beside. The
worker and the analyzer have no watchdog: a lost or hung process is the fleet's heartbeat and lease to catch. A
design's ladder gives `budgets` (`[[n, units], ...]`), which `scheduling/ladder_spec.engine_ladder` writes; a law
bought depth on merit gets `merit_budget_scale` (2) times the size's budget (`depth.budget_scale`), carried on its
jobs and its decision's facts, outside the blind draw (1009: in a blind campaign every scale is 1). A job's budget is
computed in one place, `enqueue_simulation_rung`, from the size's budget and the scale its caller passes; the decider,
the push, the dex check and a press pass the scale alone (five places computed it before 1009).

## Memory admission (`scheduling/memory.py`)

The guards a claim meets, in order, are `docs/DECISIONS.md`, "3. Memory". A claim is admitted when its reservation fits
the headroom (`admission_headroom`): available memory, less the floor (10 GiB on the research host), less what running
children have yet to take (each one's growth to its rung's median peak, plus the two largest spikes above the median
among them), from the supervisors' heartbeats; a leased seed counts once admitted, its reservation written or its memory
seen (`admitted`), so the seed being admitted and those other workers are taking cost nothing (747). The claim lock
covers only the live leases, the reservations and its own write (`locked_admission`); a claim that fails on the way goes
back uncounted (`returned_on_failure`). Every attempt records its memory at each lease renewal (`pss_timeline`). With
enough runs at a rung a claim opens at the rung's p95 peak, never below the law's own peak there; since 782 a law's
later seed at a size its earlier one ran is priced from that seed's measured peak with the model's safety
(`own_earlier_seed_bytes`), not floored at the fallback, which had held such a seed at 4,096 at 17 times a median
run's peak (781); a law's own peak read only as resident memory (`rss_only`, where a host gives no PSS or USS) keeps the older path; a running child's
reservation is capped at the limit it is stopped at (35% for an analysis given back). A claim of at most 1% of the host
(`SMALL_POOL_FRACTION`) is admitted against a small pool that borrows the growth large children reserved and have not
taken; the floor is never lent.

**A push's room** (`operations/push_reach.py`, gsd-push-reach-1, 925). A pushed law plans against what the host
could give once the fleet drains (available, what running children hold, what the scratch may move) less two
reserves of the floor's size: the system's, which is the floor, and the scouts', kept for the zone search beside
the push. `rooms` gives the three a push may be given: both kept, the scouts' given to it, none kept.
`push_ladder.reach(repo)` is the first, so a push plans with one reserve more than it did; the entry of a law
pushed with a word carries `room`, the fleet's mode carries the first law's, and `push_ladder.room_of` reads it
for that law alone. `push.to` refuses a size one seed cannot fit (`push_reach.judge`, priced by
`push.seed_memory` from the seeds a push row counts, 963) and its words say where it breaks. At a pushed seed's claim
`push_ladder.claim_ceiling` replaces the quarter of the host by `seed_ceiling`: the larger of the quarter and the
seed's ask, no more than the room; the worker stops the child there (`process_stop_bytes(ceiling_bytes=)`) and
caps its settled reservation there. With no reserve kept, `memory.floor_given(conn)` is true while that law
leads and the floor is 0 in `locked_admission` (the headroom, the launch guard, the ramp), in
`memory_shed_reason` and in `memory_hold.reach`; each takes the override as an argument passed only when it is
on, so every other call is the call it was. `GSD_HOST_MEMORY_FLOOR_BYTES`, the host's own setting, stands first.

**The runaway bound** (`process_stop_bytes`). A child is stopped when its resident memory passes four times its
opening reservation, at least 2 GiB, or the host's ceiling where that is lower. The reservation is a guess (the law's
own earlier seeds, the rung's peaks, the fleet's profile), so where the bound is that guess's (`runaway`) the stop is the
host's mistake, not the law's: since 843 the seed or the analysis goes back to the queue unspent 30 s later
(`memory_runaway_requeued`, an interrupted attempt), and its next reservation is at least 1.25 times the peak it was
stopped at (`runaway_seen_bytes`), so its next bound is at least five times that. A stop at the host's ceiling fails
the attempt as before (`memory_hard_stop`, `memory_hard_cap`). Before 843 a law could fail by the order its seeds ran
in: 173's two runs each lost a law this way at 65,536.

**The shed.** When available memory falls more than 2 GiB under the floor, each supervisor stops its child if it is in
the cheapest set (compute at risk per byte freed) that brings the floor back (`memory_shed_reason`); the attempt
closes as `preempted_memory_floor`, the work is queued again, and a simulation resumes from its last chunk.

**Room held for a lane** (`scheduling/memory_hold.py`). A lane's seed (from 1,048,576) refused for
memory has its room held, one hold at a time: every other simulation's claim leaves it free (`held_bytes`) and the
held seed is tried first. **No analysis is held back** (749): an analysis consumes a raw result that sits in the RAM
scratch, so holding it back kept that RAM taken and the held seed further from fitting (2026-11-09: a 23.9 GB hold
against 21.1 GB of headroom refused every claim, the 60 analyses waiting too); an analysis's own
reservation counts against the headroom as any claim's does (`locked_admission`).

**A hold starts, and stands, only when its seed can fit** (749). `memory_hold.reach` is the headroom the host could give
once the fleet drains: reach = available + what running children hold now (their PSS) + what the scratch relief may
still move to disk − the floor. What the relief may move is 0 unless the scratch is a tmpfs, otherwise the bytes above
40% of its size, no more than the bodies of the kinds it moves and the disk's room above its 20 GiB
(`scratch_relief.movable_bytes`); the maintenance tick publishes it every four seconds (the `scratch_relief` control
row) and the reach counts it only while under a minute old. Each refusal of a lane seed reads the reach (the worker's
`_hold_for_lane`): a seed asking more gets no hold, and the row keeps it as `unfit` with the numbers for the status
(rewritten at most every 30 s unless a larger ask comes); a held seed that no longer fits ends its hold (`cannot fit`,
which neither rests the fleet nor counts as a run-out) and takes it up again within its hour if it fits again. A seed
that never fits does not stall the fleet: it waits, refused every five seconds as any seed larger than the room does,
while the worker refused takes a smaller seed. On a bundle of 2026-11-08 19:05Z (30.2 GB available, no child
running, the scratch at 40%) the reach is 18.2 GiB and the 1,048,576 seed asked 22.3 GiB: 748 held for it for an
hour, ran out and rested the fleet's holds for eight hours.

The hold ends when the seed is admitted, no longer waits, its campaign pauses or it no longer fits, or after an hour;
then no seed is held for half an hour, doubled for each hold in a row that ran out (to eight hours). Only refusals that
mean the room is taken start one (`HOLDING_REFUSALS`). Workers change the row without a lock, a write taking only if
the row is still what that worker read (`rev`), so there is one hold and one end.

## Scratch (`operations/scratch_namespace.py`, `operations/scratch_holders.py`, `operations/scratch_relief.py`)

The folder's scratch is a tmpfs on `var/scratch`, mounted by a holder inside the folder's own unprivileged user and
mount namespace, which the supervisor joins before PostgreSQL, the blob store or any thread. It holds the blob store's
RAM tier (`transient-blobs`: raw results waiting, every live law's resume checkpoints), stopped chains' states
(`resume`), staging, the services' logs and temporaries (`runtime`), and PostgreSQL's runtime and spill. It is half
the RAM by default (`GSD_SCRATCH_SIZE`), which the kernel cannot reclaim, so admission counts it. It outlives a fleet
restart (a restart costs a chunk, not a rung); a reboot loses it. **A stop empties it** (1145): the supervisor, once PostgreSQL has stopped, moves every file to `var/scratch_parked/` and ends the
holder (`release`). **An idle holder ends itself** (790), which is what a killed fleet leaves: every 30 seconds
it counts the other processes in its mount namespace (`members_of_my_namespace`); once none has been there for
`GSD_SCRATCH_IDLE_GRACE_SECONDS` (60; 600 until 1145) it moves every file to `var/scratch_parked/` on the folder's disk, paths kept and
PostgreSQL's runtime, sockets and pipes dropped (`park`), and ends; a start that joins moves them back first
(`restore`). The folder's lock (`var/run/scratch-holder.lock`) keeps the two apart: a start joins and restores under
it, and the holder parks only when it can take it, so no process joins a scratch whose files are being moved out.

**Relief** (`scratch_relief.relieve`): past 60% the maintenance tick moves bodies to the blob store's disk tier, at most
4 GiB a tick, until under 40%, coldest kind and largest first (resume checkpoints, raw results nothing will analyse, raw
results waiting, states of chains not running). Nothing is deleted and no reader changes: the store resolves a digest on
disk first. It keeps 20 GiB free on the disk (`DISK_KEEP_FREE_BYTES`, for PostgreSQL's 16 GB of WAL): under that nothing
more moves, the RAM scratch fills and new simulations wait for room, and every tick raises `scratch:disk_floor` on the
page while it lasts (734). PostgreSQL runs `synchronous_commit = off` (`tools/postgres_instance.py`), so a crash can
lose seconds of commits that recovery replays; a commit a file's deletion rests on (a body moved to disk, a body or
checkpoint evicted, an unreferenced artifact collected) is made with `Repo.commit_durably` and reaches the disk before
the file goes (733). Logs of ended processes silent for six hours are deleted. Room (`scratch_relief.room`): a
simulation needs a tenth free and at least 2 GiB, an analysis 256 MiB (`scratch_short` once a minute while waiting).
`scratch_relief.at_fleet_start` runs before any service: the repairs (with `operations/queue_ranks.py`), then the relief
under 40%. Alerts `scratch:pressure` and `scratch:full`.

**The relief gives way to memory** (749). The scratch's pages are RAM the host cannot reclaim, so while admission is
short (`scratch_relief.shortage`: a hold is active, or a seed was refused for memory in the last five minutes, read
from the jobs deferred for memory each tick) and the scratch is a tmpfs (the store's `staging_backend`), the tick moves
from wherever it is toward 40%, as past 60%: the same kinds in the same order, the same 4 GiB a tick, the same disk
floor; moving a scratch on disk frees no RAM, so there it keeps to 60%. On 2026-11-09 a folder's scratch held 25.9 GB of
49.4 GB (52%) while 25 seeds were refused in a few seconds, and nothing moved. Each tick then publishes the scratch's
bytes, what it moved, what it may still move (the hold's reach reads it) and what it is doing, in words
(`scratch_relief.publish`, the `scratch_relief` control row), which the live status shows.

**A folder acts only on its own.** `scratch_holders.discover` reads every folder's tmpfs of this user from `/proc`, a
namespace at a time; `name_other_folders` names the others' and ends none (at `main.py run` and the calibration tool's
start). A holder is known by the tmpfs in its own namespace, whatever path its command line names
(`scratch_namespace._is_holder_of`). A new holder's size is capped (`planned_size`) so every folder's scratch together
stays under the RAM less the floor; a start with no room stops before PostgreSQL (`scratch_namespace.refusal`).

**Nothing of a fleet outlives its folder.** The holder takes its folder's identity
(`process_ownership.folder_identity`) and ends when the folder is gone or replaced (checked every 30 s,
`GSD_SCRATCH_FOLDER_CHECK_SECONDS`); the CPU tile's publisher (`operations/power_sidecar.py`) dies with its run and
checks its folder before every write; `operations/leftovers.at_start`, before anything starts, ends every fleet
process of this user whose folder is gone or was made again, and names another folder's live fleet.

## The simulation child (`services/worker/child.py`)

Every job is one-shot: the child refuses a job without `execution.one_shot` or with an engine version no build made,
runs the rung for one seed from its start or saved state to its verdict, and publishes the envelope. One engine
(`engine-3.3.0`) and one certificate (`one-shot-sampling-3`); an earlier compatible stamp runs on these
(`engine.COMPATIBLE_ENGINE_VERSIONS`, `one_shot.ONE_SHOT_CONTRACTS`). Exit 75 is a stop on request with the state
saved, 74 a full filesystem (`child_diagnostics.exit_code_of`), for the analysis child too. The worker writes the
job's file inside `run_one`'s `try`, so a full scratch hands the job back as an interruption.

**A child is forked from a process that is ready** (`operations/ready_children.py`, 1124). To 1123 each run started a new Python twice, for its chain and
for its probes, and each read the whole program in again: about 0.7 s apiece on an idle core of the sandbox, for a chain of 64 nodes that takes 0.05 s. Now
every worker keeps one process (`python -m graph_scale_dynamics.operations.ready_children`, some 28 MB of its own) that has both children's modules loaded
and forks one child a run: it starts in 1 to 2 ms, in a session of its own, with its own output files, on the CPUs its worker holds, and is killed the same
way. It is one run's and ends with it: nothing it did reaches the next. It is named by what it runs ("sim N64", "probe N4096"), in btop too, and
`startup_reaper` and `memory_ledger` know it by that name. The worker hears of its end at once; it used to look every quarter of a second. A
worker whose ready process died starts another. Every run still checks that the source it was started from is the source on the disk
(`domain/version.source_fingerprint`): it reads again only the files whose size or time changed, 16 ms where it took 240 to 370 ms.

**A declared start** (`sampling_contract.given_start`, or `given_start_by_law`) gives every seed a second chain started
at that family's graph, which must reach the rung's N exactly (`job_creation.resolve_given_start`). The edges come from
`measurements/calibration.control_family_edges`, then `measurements/known_answers.py` (lattices folded to every power
of 4; the square torus and honeycomb past 1,048,576); `run_simulation` applies them (Rust: `init_declared`) and the
checkpoint carries the start (`init`). A chain started at a declared answer is read by every probe
(`one_shot.given_probes`). A start may be a shape (`random_geometric_<d>d_degree_<k>`, `measurements/shaped_starts.py`,
from the job's seed) and may name that chain's own moves: `kernel: local_walk` (`engine.LOCAL_WALK`, `_LocalWalk`)
moves it by local deletions, swaps along a path and edges to the end of a short walk, Metropolis-Hastings, no global
move, while the chain from empty grows by the law's own moves. Both engines run it; a continuation that would change
the kernel is refused.

**The starts.** A start is defined once, in `measurements/starts.py` (769): its name, kind (empty, random or a
lattice), family, dimension, neighbours, and whether study A runs it. Eight run: empty, `random`, `square`,
`triangular`, `cubic`, `bcc`, `fcc`, `tesseract`; the honeycomb is known, a family of the calibration table, and no
start. The module imports the lattices' builders and nothing of the calibration table's key imports it, so a change to
it measures nothing again. `observability/starts_reading.LATTICES` and `NAMED`, `research/dimension_rule.LATTICES` and
and `GROWN` are made from it; a design lists the
starts its campaigns run, and `tests/unit/test_the_eight_starts_run.py` holds the shakedown's to the definition.
**A job is one start** (1123, the operator, 2026-12-21 16:27: "each law, each start, each rung, is its own equal sim"). A law's run at a
size is one job for each start and each seed: `scheduling/job_creation.enqueue_simulation_rung` asks a job a seed and a start
(`starts_asked`), its execution's one-shot policy cut to that start (`of_one_start`: `only`, and the one given start it needs), its row's
`start` column naming it by its key (`domain/campaign.start_names`: `empty`, `given` for the first start listed, the rest by their names).
The job runs one chain, to its own certificate, against its own budget in work, and is claimed, timed, counted, probed, shown, stopped,
resumed and filmed by itself. What the starts of a seed number share is their number alone, and the grouping is an analysis: the
readings are joined where they are read (`observability/seed_of_starts.joined`, `gsd-seed-of-starts-1`: a law's rows at a size and a seed
put side by side, each start's longest run, over every campaign of the study that ran the pair), so a law's class, score and decision are
read from all its starts as before. The chain is the one a run of all eight made, to the bit: edges, energy and random state were
compared at 1123 for six laws from four starts. To 1122 a seed ran its starts one after another in one job, shared one budget among
them (each its own room in it, 1017), was held to agree between empty and random at a finite temperature, and skipped the chains
left when those two had crossed the mean-degree cap; a study's records from before are read as they were written. A size's chains
are grouped (`starts_reading.groups`) by the fewest groups in which every two meet, searched without walking every partition: 4,140 for
eight chains.

**The starts, as the code names them** (`sampling_contract.given_starts`, resolved by
`job_creation.given_starts`; the random start's degree from the law's id, `measurements/random_starts.py`): the first listed start is
the policy's `given_start`, the rest its `more_given`, and a job's own policy keeps the one it runs. **The twin starts** (781, the
operator, 2026-11-14 18:45 and 18:55) are the chain from empty and the random start's, the only two given no
structure, of equal weight (`measurements/starts.the_twin_starts`; in the engines' list the chain from empty and a first
given chain whose start is random, `domain/chain_list.twin_names`); the six lattice starts are given structure and ask
whether it melts, changes or stays (the twins, the six lattices and the four probes are named once, in
`domain/names.py`, since 1047; the frozen sources keep their own copy). The word names only this pair. A
chain stopped on request names itself by its start (`in_segment.chain`) and resumes where it stood. The certificate
(below, "The certificate") counts every chain on its own, the analysis reads every chain
alike (below, "Every chain its own readings"), and whether two starts agree is a reading made afterwards from the late half of each
run (`observability/meeting_reading.py`: `side_of_run` keeps a run's own side, `between` reads two of them, `of_starts` every start
against empty). Every reader finds a chain in the list by its start through
`domain/chain_list.py`; `scaleflow/engine_door.py` is the one place the tree reaches an engine (`run_simulation`, the
reference's, and `simulate_of`, any registered engine's, below; the kernels and chain names a job is checked against),
and since 775 it translates nothing.
Every committed file and every bundle a reader takes is in today's names (822: the controls' criteria, the findings,
the references and the cost baseline written again in them, nothing else changed; the 2019 model's criteria and
readings left at 829). A folder made before 797 does not
open on this schema (`db/repo.py`), the one refusal of a folder this build cannot run. A gate renamed at 773 draws its
let-through with its name of 772 (`gates.SALT_STREAM_LABELS`, read by `gates.salted`), as `repeats_a_known_result`
draws with its name before 835 (`gates.DIE_LABELS`; a design's `one_die` draws one pick a law a size for every gate,
`gates.die`), and a random start's streams
keep their labels (`measurements/random_starts.py`): a stream's label is part of its draws, so each is kept to the
byte. `engine.policy.every_chain` decides chain by chain (`decisions/every_chain.py`),
and depth by the starts' reading (`observability/starts_reading.py` against the references it makes from the
calibration table's own cells, `table_references`, below; `decisions/starts_rule.py`;
`docs/DECISIONS.md`, "Every chain alike", "The starts decide depth"). A reading stored and read back lists its
lattices in another order than they were measured in, so whatever walks them takes the starts' order
(`starts_rule.in_start_order`): the lattices a law holds, which the reason names and the structure gate reads
first, since 770. The law's page shows its chains alike and none first, each start in a colour, a mark and a dash of
its own and in the page's own order, empty, random, square, triangular, cubic, bcc, fcc, tesseract (`START_STYLE` and
`START_ORDER` in `resources/ui/candidate.html`, held to the starts a law runs by
`tests/unit/test_the_law_page_draws_every_start_in_its_own_colour.py`); the chains run in the order of
`measurements/starts.py`, which the page does not change (`observability/two_chains.py`, `observability/space_score.py`;
`observability/every_chain_graph.py` for every chain's graph and census, read by the one reader
`research/structure_reading.law_structure`, and for every chain's kept curves a size at a time,
`/api/curves/<campaign>/<law>/<N>`, thinned to 120 points a curve).

**A term** is updated by the engine on every proposed move: written in `engine/engine.py` and `engines/engine_rs/src/graph.rs`
(named in `engines/engine_rs/src/lib.rs`), held equal by `tests/scientific/test_engine_parity.py`, priced in `dsl/dsl.py`, and
known to `research/hamiltonian_preflight.py` and the pages' short names.

## The engines (`engine/`, `engines/engine_rs/`, `engines/engine_c/`, `engines/engine_base_asm/`, `engines/engine_vector/`, `engines/engine_watch/`)

**One list of chains** (775). `engine/engine.py`'s `run_simulation` sets a seed's chunk up (the law's energy model,
the context, the checkpoint's identity) and `engine/chains.py` runs its chains in one list and one code path: the chain
from empty, then the first given chain (`given`), then each further start in the order the study lists it
(`chain_list`, which marks the twins, `is_twin`). For each, in turn, it is carried as it stood (the chunk already ended
by both twins at the cap; a chain that ended alone at the cap, `ended`, which every chain at the cap
does since 781; or a chain before the one a stop request cut, which finished the segment), or rebuilt from its checkpoint
block and run, or started (the chain from empty at the empty graph; a given chain at its declared edges, applied in
order with no random number, `declared_given`; the first given chain with no declared start at the random graph of
mean degree 8 drawn from its initialisation stream, `GIVEN_START_MEAN_DEGREE`). A chain stopped on request returns
the stopped envelope at once, with every chain before it at the end of the segment, itself where it stood and every
chain after it as it stood at the segment's start. The envelope (`raw-simulation-envelope-v2`) holds the run's fields
at its top (sizes, moves, the run's termination, which is the chain from empty's or, when both twins have
crossed the cap, the second twin's crossing with its `chain`, the proposal model, the
initialisation stream) and `chains`, one record a chain in run order, each with the same keys: `start`, `init`,
`kernel`, `sweeps`, `termination`, `skipped`, `skipped_reason`, `ended`, `late` (the last third of its trajectory),
`final` (edges, degrees, energy, ledgers), `final_structure`, `acceptance`, `accepted_moves`, `accounting`, the
fast-path counters, `seconds` and `stream`. Its checkpoint (`adaptive-chain-checkpoint-3`) holds one block a chain that
has a state, named by `start`: the edge list in the state's own order, energy, random state, counters, trajectory (240
points a chunk on every chain since 780), the late change, peak, accounting, `final` and `final_structure` (so a
carried chain needs no graph rebuilt). A chain's final graph and its trajectory live only in its block;
`domain/chain_list.py` finds both (`edges`, `sorted_edges`, `trajectory`). **The late change** (780, the operator's
answer of 2026-11-14 15:49): at 85% of a chunk's moves (`engine.LATE_FROM_FRACTION`) every chain starts two sets on its
graph state (`GraphState.late`, in both engines), the edges added and the edges removed since, an edge that comes back
cancelling out of the other set; the block keeps them as `late_change` (`late-change-1`: `from_move`, `added`,
`removed`), a chunk whose 85% fell before it began carrying on the last chunk's; the late edge overlap is
`(|end| - |added|) / (|end| + |removed|)` (`engine.late_edge_overlap`), the overlap a copy of the graph at that move
would give, exactly. No graph is copied at any size; the chain record keeps the change's size and overlap.

**One envelope validation contract** (971). `artifact_store/envelope.validate_raw_envelope` is used by
both ordinary readers and streaming publication. `canonical_edges` checks the same integer endpoint and ordering
rules for both edge indexes. The streaming index uses sorted unsigned 64-bit keys and bounded search batches for
late-change relations, with exact pairs beyond the key range; ordinary readers use sets. Both validate the declared
chain and checkpoint names, final graph counts and degree, trajectory list, provenance and finite values before
publication. `retention.degree_histogram` supplies the streaming path's compact array histogram. The artifact and
checkpoint schemas and serialized valid payloads are unchanged; invalid historical artifacts are not rewritten.

**The study's state is written by one at a time** (974, 983, `db/control_documents.py`). Every function that loads
the state, changes it and saves it (`focus.step` and the controller's five other passes; the operator's sixteen
actions) runs under one session advisory lock, `control document:study_focus`, from load to save; a call inside a
call takes it once. The controller's pass waits for it (`patient_pass`: a poll every half second, its heartbeat
written meanwhile) and its log says at most once a minute how long the locks were held and waited for
(`study_lock`). An action waits no longer than the connection's `lock_timeout` and then raises `StudyBusy`, which
`/api/focus` answers 503 with the words to ask again. A repository with no advisory lock (a test's) takes none.
Every service of a folder runs one build: a writer from before 974 does not take the lock.

**A confirmation by counters** (972, 983, `dex.verify`, `register.counter_agreement`). A law's chains run here are
compared with every recorded run of the same law, size, seed, start and length. Confirmed: at least one agrees,
none differs, and no two records of one chain disagree; coverage (`chains`, `other_length`, `complete`) is carried
and decides nothing. A reading set beside a record (`observability/reading_comparison.compare`) verifies only at
one size, over a start both hold and with every probe present, else it is "insufficient evidence"; what reads
apart is still listed, a missing probe and another size among it (`fingerprint.differs`, `register.reads_as`).

**No final graph** (797, the operator's of 2026-11-14 14:33: a chain's edges take far more room than anyone reads). The
chain record (`chain-record-4`, `artifact_store/chain_record.py`) keeps each chain's graph as its edge count and the
SHA-256 of its sorted edge list (each edge low end first, the list in order, as little-endian 64-bit words:
`graph_digest`), with its trajectory, accounting and late change; no edges. A graph is had by running its seed again
from the law, the size, the seed, the start, and the engine: the same bits on either engine give the same digest
(`tests/unit/test_the_chains_are_recorded.py`).

**Every chain its own readings** (781). `scaleflow/one_shot.analyze_one_shot_envelope` reads the chain from empty at the
top of a seed's metrics, as the decision engine has always read it, and every other chain that ran and did not end at
the cap by `chain_probes` (contract `gsd-chain-probes-1`: the four probes, the half-volume radius, the diameter's bounds
and the log-diameter flag and state, the d_s shape and the whole-range reading), into `chain_probes`, one entry a chain
named as the engines' list names it. The census, the curvature, the move accounting, the descent record and the chunks'
timing are one map each, a chain to an entry (`census.cubic`, no `more_given`), and so are `chain_mixing` and
`chains_course`. **Since 960 every chain's census counts its triangles, cliques, k-core and squares to N=1,048,576**
(`one_shot.COUNTED_TO`), as the calibration's census has since 531: the census module keeps its own default of
262,144, since it is in the starts' fingerprint and so in the dex's science, and the reading path asks it for the
ceiling. Above it, and past the module's work budget for squares (200,000,000 wedges, about mean degree 20 at a
million nodes), the count says why it is missing; the gap stays at 65,536. The law page takes the ceilings from
`law_place.census_limits` (`census`), never from its own text. Measured on the sandbox at 1,048,576 nodes: 51 s and a
3 GiB process peak at mean degree 19, 8 s on a bcc lattice; the calibration's `census_memory.json` has the full census,
gap included, at 4.8 GiB and 290 s at most. A chain at the cap is not read: the chain from empty's probes are refused with
`REFUSED_MEAN_DEGREE_ABOVE_WINDOW` where it ended alone, and `limit_refusal` is set only where the rung ended at the
cap; `ended_at_cap` lists the chains that did. Every reader finds a chain's entry through `domain/chain_list.py`
(`of_chain`, `chains_in`, `chain_probes`, `probes_of`), which read a seed of 780 and before (`more_given`,
`given_probes`, `more_given_probes`, the descent's `given:<name>`) as well. The structure reading
(`research/structure_reading.law_structure`) gives every chain the half-volume radius, the local d_s, the log-diameter
guard and the three readings; `decisions/structure_gate.rung_structure` keeps each chain's log-diameter flags beside its
census.

**A size's floor** (1064, `scheduling/run_length_floor.py`): a design that names `run_length_floor_from` gives a
seed at a larger size a floor, the most multiplier the law's seeds reached at a smaller size from it, read from its
measured runs; the one-shot loop does not end a passed run below it, a frozen chain still ends, and the terminal record
says `floor` and `under_its_floor`. A design that names no size runs as before. Since 1066 the size is read from the
campaign's `limits` (`limits.run_length_floor_from`), where a design's `limits` land in every campaign it makes; 1064
read it from a `policy` no design writes, so it armed nothing until 193. The other way, a larger size's length given back to the
smaller ones, is the rule `one_length` (1096, `docs/DECISIONS.md`).
**When a run may end, where a design asks** (1135, study 197). `ladder.longest` is the most multiples of its size's first length a run may take (`sampling_contract.max_sweeps_multiplier`; 64 where a design
says nothing): at 1,048,576 only rest, the degree cap or the budget ends it. `limits.unmoved_starts_run_to` is how long a start that has taken no move must go on before it may be called at rest, unless
the paper proves it unable to move (`proved_starts.unmoved_runs_to`, `one_shot.unmoved`): 23 lattice starts of 195 were called at rest at their first look with a move open to them.
**A run waits for a smaller size of its start** that is queued or running, doubling its length meanwhile, since that size sets its floor. A seed pressed for goes before whatever was not, so since 1135 it waits
only for what runs or was pressed for too, once taken and, since the engines' bench asked for one size alone (2026-12-23), before a worker takes it as well (`repo_jobs.SMALLER_SIZES_ENDED`);
until 1135 a larger size pressed while the smaller ones were still queued ran on to the end of its budget and was refused for it. A run that passed, is not under its
floor and only waits is at rest when its budget ends.
`limits.run_length_floor_of: "rested"` takes the floor only from runs that came to rest, so a seed its budget ended at a small size does not hold every larger one to the same length; and a run that passed its
checks is at rest where its budget ends before the floor, which its record says (`under_its_floor`). `limits.moving_starts_run_to` (`scheduling/spent_budgets.py`): at a finite temperature a start none of whose
seeds came to rest inside its budget at the size below runs about that many times its law's sweeps at the next and no longer; its budget there is priced from its own runs below (`still_moving_at` in its
policy). In 197's trial such starts, of 5 of the first 48 laws, took over half of the hours at N=256 without it, and 90 of their 93 runs were still moving there too.
**Still moving** is the word of a start whose seeds not at rest were all ended by their budget (`observability/conditions.IS_MOVING`, `certified.out_of_budget`: ended so and still changing at its last
looks, whatever the reason's code). It gives a law its class and never a dimension or a score.
**Since 1069 the floor is read where a run ends**, and since 1123 it is a start's own (`gsd-run-length-floor-4`: the most any smaller size ran from that start). 1066's start of 193 in the sandbox found
the floor armed in every campaign and on no job: it was read when a job was made, from the analysis, and the blind
draw makes its base block, 64 to 4,096, at once. Now a job of an armed campaign carries only the size the floor is
armed from (`one_shot.run_length_floor_from`, `run_length_floor.of_policy`, no floor fixed at its making); its worker
keeps the law's floor beside the child, in `floor.json` next to `job.json` (`run_length_floor.keep`, at the start and
every 15 seconds while the child runs), read from the law's simulations that have ended, in any campaign: the most
moves a node of their chains, as each run's committed result wrote them into `seed_chains` (`floor_now`), in the
multiplier's units, and how many of its runs at a smaller size from that size are still running or queued where a
worker may take them. The one-shot loop asks the file where its certificate passes, and where it ends at its ceiling on
a pass (`run_one_shot(floor_now=...)`): a run under its floor, or with a smaller size of its law still in flight, runs its next doubling; the ceiling rises to the
floor; a frozen chain and a budget still end it. The terminal record says `floor_read`: how often it asked, how often
it waited, and its last answer. A floor the worker cannot read is written as one waited on, so the run doubles rather
than ending unread.

**The certificate** (`measurements/certificate.py`, `scaleflow/equilibration.py`, `every-chain-certificate-4` since 1123). One rule: every
graph must stop changing. Each chain counts on its own record and on no other's: its effective samples (`own_count`: the windowed
autocorrelation sum and the 8-batch means on its late 60% of the chunk's points, the smaller), its late energy drift (`own_drift`, its
last 30%, in its own errors widened for lag-one correlation, `widened_line`, 803), its late activity and late edge overlap (`own_activity`;
frozen at most 0.05 accepted changes a node over its last 30% and at least 99.9% of its edges kept), its structural trend
(`structural_trend`, `structural-trend-3`: the slope of its connected fraction and of its components a node over its late points, in the
errors about its own line; at zero temperature over the rest reading's late window), and at zero temperature its rest, which needs the
trend too (803). A chain that ended at the cap is left out (`left_out_chains`). A chunk passes when the chain passes its own. Each chunk
records what the certificate asked (`asked`: the samples and the drift) and what it read. To 1122 the twin starts had also to land
together at a finite temperature (a split z of their late means of at most 3, their structure within the pair's own spread); that
condition left with the job that ran them together, and the agreement is read afterwards, held against no run
(`observability/meeting_reading.py`). The change moved no stop: 448 runs of 28 laws of study 195 from four starts, two seeds at 64 and
256 nodes, ended at the same check with the same certificate values before and after it. The count is judged on known answers, read
again at 816 (`docs/readings/certificate_known_answers_3_judged.md`).

**The random streams** are named by their labels with the engine contract, the law's id, N and the seed
(`domain/randomness.stream_id`): `simulation-declared-chain` for the chain from empty, `simulation-control-chain` for
the first given chain and the same with the start's name added for each further one, `simulation-control-initialization`
for the first given chain's random start (`engine/chains.py`). The labels predate the chains' names and are kept to the
byte, since a new label draws every chain again: `tools/outputs_of_a_law.py --against` names every output it would move.

**Where the random numbers come from** (1145, `services/worker/random_sources.py`; the operator, 2026-12-24 02:02: "make sure tis clear in the records what rng source was used, let that also be swap-able basically, just like the engines themselves").
A source is a stream of 32-bit words. How a move turns words into a node, an edge or a chance is the same for every source (`randrange`, `random` as CPython has them), so another source is the same law of motion on other numbers. `SOURCES` names two, each
with its published first words, which a test reads: `mt19937`, the Mersenne Twister, on which every run before 1145 was made; and `philox4x32-10`, a counter scrambled under a key. **A seed says its source**: each owns a range of seed numbers (Philox from
1,000,000,000), so no two runs of one law, size, start and seed can differ by it, and every place that compares runs by seed is right as it stands. A run's envelope, a study's `chains` table and the dex carry `random_source`; a record without one is the
Mersenne Twister's. A design swaps it with `limits.draws_from`, which moves the first seed into that source's range; each engine declares what it `draws` from, a design whose engine does not have the source is refused, and a seed of a source the fleet's
engine lacks (a dex from elsewhere) is made by one that has it (`engine_registry.maker_of`), or answered `OutsideCoverage`. The state of a Philox chain stands in the same 624 words and index a checkpoint keeps, marked by its name in three of them, so every
checkpoint, request and saved run is as it was. The engine's own package makes each chain's stream and is frozen; the source is chosen in the layer around it (`random_sources.FromPhilox`), which begins the Philox stream from the chain's own.

**The engine contract** (797; the operator, 2026-11-13 18:47: the Python engine stays the reference, and any other
engine can be added). `services/worker/engine_registry.ENGINES` is the one place an engine is named: each declares its
name, whether it is the reference, its source files (`engine_sources_digest`, which guards resumes, lists them from
here), its extension and the file its version is read from, and its doors; `DEFAULT_ENGINE` is the one a job runs on
unless it names another, `simulate_of(name, door)` the way in. The Python engine is the reference and runs whole
chunks; another engine answers a **boundary of plain data** (`engine/boundary.py`, `gsd-engine-boundary-1`) of four
operations, `init_random_graph`, `init_declared`, `run_chain` and `rebuild_graph`, each a request and an answer of
numbers, strings, lists, maps and nulls only: the terms with their coefficients at this N, the random state as
`getstate()`'s 624 words and index, the edge list in the state's own order, the counters, the late change, the
accounting, the clock's limits; back, the edge list, adjacency, energy, ledgers, counters, trajectory points, late
change, termination and random state. A fault comes back named (`ValueError`, `KeyError`, `FloatingPointError`,
`RuntimeError`) and is raised as that error. The Rust crate answers it through two doors: in the process
(`gsd_engine_rs.call(operation, request)`, the move loop run with the interpreter released) and through a C ABI
(`gsd_engine_call(operation, request)`, the request and the answer as JSON text, the answer freed by
`gsd_engine_free`; floats written in the shortest form that reads back to the same bits, `NaN` and `Infinity` as
Python's `json` writes them; no third-party crate). An engine in another language needs only the C door.
`services/worker/engine_rs.py` builds the requests from a chain's context and reads the answers back into a graph
state. The parity lane runs every comparison over every engine the registry lists and every door it declares, against
the reference (`tests/scientific/test_engine_parity.py`), and both doors give every operation the same answer
(`tests/scientific/test_the_engine_contract.py`). The curvature probe calls the crate on its own until the
recalibration, its source being in the calibration table's key.

**The C engine** (876, `engines/engine_c/`): the Rust engine ported to C, the second of the reference set
(`docs/agent/APPEND_ONLY_PLAN.md`, R3), answering through the C door only. The registry compiles it the first time it
is asked for (`engine_registry.library_path`: `cc -std=gnu99 -O2 -ffp-contract=off`, into `var/engines/` under the
hash of its sources) and reports it unavailable on a host with no C compiler. Its version and science version are in
`engines/engine_c/engine.toml`, read as the crate's are; while it computes the same chains its science version is Rust's, and
the parity lane and the contract hold it to that. The default engine stays Rust in process.

**The base assembly engine** (1145, `engines/engine_base_asm/kernel.S`; 877 to 1144 an assembly engine of five terms, `engine_asm/`): every term, on any x86-64 processor. The vector engine's C calls twelve kernels; this file has the same twelve in the
instructions every such processor has (SSE2), so the engine is that C with these kernels and no term is written twice. It draws from both random sources. It is an appended engine: its sources are hashed by themselves. Every chain is the reference's to the bit
(`tests/scientific/test_a_seed_names_its_random_source_and_every_engine_that_has_it_makes_the_same_run.py`, the parity lane and the contract), and no instruction in it is newer than 2003 (the same test reads the source). An engine may still declare that it covers
a part of the terms (`Engine.covers`); none does.

**Which engine a fleet runs on** (1139, `scheduling/fleet_engine.py`): the one a study's design names in `limits.runs_on_engine`, Rust where it names none, and one given on the start (`GSD_ENGINE`) before either. At every start
an engine that is not Rust first makes 56 short runs beside Rust in a process of its own (`services/worker/engine_trial.py`: every term, at zero temperature and above it, moves over the whole graph and near by, N=64 to
4,096); one run that comes out otherwise, or a crash, and every run is made by Rust, with the reason in the start's own lines. Where the processor lacks what the engine asks for, the base assembly engine is tried the same way and makes the runs (1145); Rust where that fails too. For a study on another random source the engine is also set beside the Python reference on that source. The services get the engine in their environment, so runs and
the sweeps of limits are made by the same one. A folder begun before keeps its engine, since a half-made run is carried on only by the engine that began it. Until the engine has times of its own, the dex's records, which are
Rust's, stand in for them scaled by what the bench measured (`dex_check.seconds_expected`), and the ratio of what runs take here to what was recorded puts that right as they end.

**The watching form of an engine** (1142, `engines/engine_watch/watch.c`): the vector engine's own source, or the C engine's where the fleet runs on another, read in whole and unchanged, with two of its calls passed through a few lines
that keep, for each weight of the law, between which values not one move taken so far would have been refused and not one refused would have been taken. It is no engine of the fleet: it is not in `ENGINES`, no run of the dex
is made on it and no fingerprint moves with it (`engine_registry.WATCHES`, `library_of`). `research/watched_runs.py` calls it, at zero temperature alone; where it cannot be compiled the sweep runs as before.

**The vector engine** (`engines/engine_vector/`): the C engine's boundary with its loops written for x86-64 with AVX-512F and BMI, every term covered, in files of
its own beside `engines/engine_c/`, which it shares only its values' header and its accounting with. A host without those instructions reports it unavailable
(`Engine.needs`, read from `/proc/cpuinfo`). Its kernels (`engines/engine_vector/kernel.S`) are the loops a compiler leaves scalar because they leave early or branch
on a random number: a neighbour's place in a list in one masked compare (`gsd_v_find`); the Mersenne Twister's block twisted and tempered sixteen words at
once (`gsd_v_refill`), and a node drawn by testing sixteen candidates and taking the first below N (`gsd_v_below`), since N is a power of two and half of all
words are refused; the acceptance decided from the bits of the random number, `log` called only where its bounds do not settle it (`gsd_v_accept`); squares
and pentagons found by a filter of a node's neighbours held in two registers, each hit then compared exactly (`gsd_v_paths_wide`, `gsd_v_pentagons`), with no
mark array read. Four changes are not assembly: the count of missing edges is `N(N-1) - 2E`, so no Fenwick tree is kept; the logarithms of the proposal ratio
are kept by edge count; a number is written at 15 digits first and not at each from one; and from 8,192 nodes the next six moves' random words, already
tempered, name the nodes they will read, which are prefetched (`look_ahead`). A prefetch is a hint, so a wrong guess costs time and moves no value. Every
chain is the reference's to the bit (`tests/scientific/test_the_vector_engine_runs_the_same_chains.py`, the parity lane and the contract). It is an
**appended** engine (`Engine.appended`): its sources are hashed apart (`engine_sources_digest(name)`), so adding it moved no other engine's resume hash and no
saved run was lost to it.

**The engines against each other** (`operations/engine_bench.py`, `services/worker/engine_race.py`, the Engines page). A bench takes the central laws of the
hundred best classes of the last dex written here, by the central law's score, and asks one seed of each from every start at the size chosen and at no other:
N=4,096 unless another is picked, up to 65,536, with a second size beside it where the two are to be compared (the operator, 2026-12-23 08:12). The seed is one
the law's record does not hold. A class whose central law does not run in this folder is stood in for by its best law that does, and the page says for how
many; one whose laws are all in the dex's archive is left out and named. Only sizes on the ladder of every one of these laws' campaigns are offered. Python is left out
above N=4,096 unless it is ticked. A bench is the operator's press (`scheduling/pressed.py`): its runs go before the dex's check and the blind draw, and what is running gives
its slots to them; of two sizes the smaller one's runs are all taken before the larger one's are queued. The job is a seed like any other: the fleet's own engine makes it, the probes read it, and the dex keeps it. Once it
is made the same job races the engines: each runs that seed again from its first move, one after another on one core, in an order that turns from run to run,
each in a process of its own, so its processor time and its memory are its own, and its chains must be the seed's to the bit. The race's seconds are taken out
of the run's own (`attempts.wall_seconds`) and its memory out of the run's peaks (the job's child leaves a file where the race begins, `race_begun`, and what
its processes hold from then on is watched but not recorded), so neither teaches the fleet what a seed costs. Its result stands in the attempt's record under
`engine_bench`, and nothing of it is in the seed's artifact or in the recipe a dex keeps of a run. An engine that fails, that does not cover a law, or that a
stop cuts short is said so; the seed counts all the same. `GET /api/focus/engines`; `POST /api/focus {"do": "engine_bench", "sizes": [4096], "engines":
[...]}` with one size or two, and `{"do": "engine_bench_stop"}`.

**A run's time is told from its own engine's runs** (`scheduling/fleet_engine.py`; the operator, 2026-12-22 23:12: "when we rely on previous data for best
predictions we know to only compare the same engine etas"). The fleet notes at its start which engine it runs on, and since when (flag `fleet_engine`); every
time told reads only the attempts of the spans that engine ran in, and each chain a dex holds names its `engine`, one that names none being Rust's. A folder
that has run on one engine asks nothing more of the database. Where the engine in use has timed nothing yet no time is told. What does not hang on the engine,
a run's length in moves, its memory and its probes' reading, is still read from every run.

**The engines' memory** (875): the Rust graph keeps each edge's slot beside its ends' neighbour lists and its square
and cycle counts in arrays by slot, no hash map per edge; the in-process door shares one Python number per node; a
run's Python state (`engine_rs.RanInRust`) keeps its edges and degrees and builds the rest only if asked. The crate's
version moves with its code and its science version (`engines/engine_rs/Cargo.toml`, `[package.metadata.gsd] science`) only
when a chain can come out different; the science hash reads the second.

**The same bits on both engines.** The Rust crate (`engines/engine_rs/src`, built by `tools/build_engine.sh`) owns the move
loop (`run_chain`), the checkpoint rebuild (`rebuild_graph`) and the two initialisers (`init_random_graph`,
`init_declared`), behind the boundary above, and everything else is the Python engine's. They agree to the last bit
because: the generator is MT19937 exactly as CPython's `random.Random`
drives it (`engines/engine_rs/src/mt.rs`: seeding by `init_by_array` from the integer's 32-bit words, `random()` from two
draws, `getrandbits` and `randrange` by rejection on the bit length), and its state crosses as `getstate()`'s 624 words
and index, so a chain begun on one engine continues on the other; every draw is made in the same order, each
neighbour list walked ascending; every ledger change is an integer held in a float, so the order a neighbourhood is
walked in changes no value; a move's energy change is summed from its terms' changes in term order, and a change no
larger than `EXACT_ZERO_SHARE` (1e-12) of the sum of its terms' own sizes is exactly zero (two terms on one scale whose
couplings stand in a whole-number ratio cancel only to a unit in the last place); a cooling law's beta at a move is
computed by the same four operations (`cooled_beta`). The clock is read on a stride sized by time
(`next_clock_stride`: from one move, doubled while a stride takes under half a tick, shrunk in proportion past a tick,
at most `CLOCK_STRIDE_MAX_MOVES`), so a stop request is read every two to four seconds whatever a move
costs (`STOP_CHECK_SECONDS`, 4); a rebuild reads it every `REBUILD_CLOCK_EDGES` (64) edges, fixed, since a rebuild's
edges get dearer as the graph fills. A recorded point carries the graph's structure every `STRUCTURE_POINT_STRIDE`
(20) points, about 7% of a chain's cost. The move accounting counts every proposal that reached an energy change by
kind, scope, sign and outcome, with a log2 histogram of the change clamped at `DELTA_H_BIN_LIMIT` (40) and a late
window of a segment's last quarter, in integers. Since 794 it also counts the chain's **work** (`work`, and the late
window's own), one integer both engines compute by one rule whatever their data structures (the Rust engine scans
lists where the Python engine looks up sets): an energy change costs 1, plus, for each term it computes, the
neighbour lists it reads, each by its length: u's and v's for the degree gradient; u's and v's for the common
neighbours of any neighbourhood term; v's, u's and every neighbour x's of u (but v) for the square paths; for the
induced squares 2 a square path and 1 a pair of common neighbours; for the square overlap 3 a square path and 1 an
edge it touches; for the triangle overlap u's, v's and twice w's for every common neighbour w; for the curvature u's,
v's, twice every x's and every z's of x (but u and v) for its cycles, then u's, v's and 1 an edge it touches. An
applied edge change costs 1, a try of the non-edge sampler 1 (and 1 a node its last scan passes), a local pair's
node list its length, and the local walk every neighbour list it copies and every copy it searches, by length. The
structure points, the start's building and the checkpoint's rebuild are not counted. Work replays exactly from the
seed. The one count decides nothing (an entry read costing a few nanoseconds where a move's own overhead costs
hundreds, it did not track CPU seconds at 794); the budget weighs the work's **parts** (`parts`, whole and late;
`engine.policy.work_unit`, "Limits", above):
`moves` run, `evaluations` (energy changes), `changes` (edges applied), `lists` (neighbour lists opened, and for the
degree gradient every neighbour's degree read), `entries` (list entries read) and `tests` (the units above, and every
membership test a proposal makes: the swap's, the walk's end, a local or audited pair's, the global swap's), each
counted alike in both engines, and a stop and resume leaves them as an unbroken run would. A checkpoint's edge list is refused by both engines alike for an
endpoint outside the graph, a loop or a repeat (`engine/checkpoint.py`, `check_edge_list`). A given start may name
its own way of moving, `local_walk` (`LOCAL_WALK`, `_LocalWalk`): a node, then a deletion of one of its edges (a
fifth), a swap along a path from it (two fifths) or an edge to the end of a walk of two or three steps, each toggle
accepted by Metropolis-Hastings with the chance of proposing it and its reverse. The parity lane holds all of it
(`tests/scientific/test_engine_parity.py`), and `tests/scientific/test_the_running_energy_is_the_graph_s.py` holds
every chain's running energy to its graph's at every chunk's end on both engines and across them.

## Resume (`scaleflow/one_shot.py`, `artifact_store/resume_state.py`)

At every chunk boundary a run hands out its state (both chains' checkpoint, the next multiplier, the passes, the
chunks, the prediction of the next chunk's work, the seconds spent). After 20 s of a seed's own time the child keeps the latest, by rename, in
`<scratch>/resume/<job id>.json.gz` (the relief may move it to `<blob root>/resume/`). The next attempt continues from
it only under the same `execution_spec_hash`, which carries both engines' sources
(`engine_registry.engine_sources_digest`); otherwise it starts again and records `resume_refused`. The file, and a
copy the relief moved to disk, stays until the worker's commit of the rung is on disk: the worker writes the rung's
`job_done` event with `Repo.commit_durably` after the result's commit and only then deletes them
(`services/worker/main.done_and_state_let_go`), so a lost lease, a database away past the commit wait or a kill at a
drain resumes the rung where its chain stood (742); a state left behind goes with the prune once its job is no longer
queued or leased. A resumed rung equals an uninterrupted one, on either engine (the parity lane).

**A resumed seed holds what a fresh one holds** (901). A saved state is read back as the engine keeps it: a packed
pair a tuple, equal numbers one object (`resume_state.unpacked_list`), decoded while the JSON is parsed
(`unpacking`, `json.load`'s `object_hook`), so the file's arrays are not held beside what they decode to. The child
counts the moves its saved state had run before the run starts (`cpu_speed(envelope, moves_before, ...)`) and, at
the first state the run hands out, lets the saved checkpoint and its whole chunk go (`let_go_of_its_states`,
`HELD_STATES`); from there the run holds what a fresh seed holds, its checkpoint inside a chunk until the next save
and its last whole chunk until the next. Before 901 a resumed seed kept both for its whole run beside the engine's
graph, every edge a list of two numbers of its own: at 16,384 (G73's seed 2, stopped inside its third chunk) a fresh
seed held at most 170 MiB, the resumed one 304, with 901 181, the chains identical to the bit; in 178 the resumed seeds of 262,144 peaked at 3.05 and 3.19 GiB against 1.47 to 1.53 for
those that ran through. `scaleflow/` and the engines are untouched: the run reads its `resume` before its first
chunk and, after it, only the chunks it had (`chunks_before`).

**The fleet ladder's graphs** are those grown, a start of every finished seed (`rung_distribution`'s `completed`
times the starts a seed), with a + those under way on the same line (898, 904). Since 906 its "running" counts the
laws with a seed evolved or probed, the probing lane's own running and queue gone (a seed is probed where it was
grown), and the laws stopped by rule are four kinds and their total (`app.js` `STOP_KINDS`): broke it (empty, too
dense, disconnected, no giant component), no dimension (no finite dimension, nothing read, no steady chain, the
starts with no shape held, d_s never settling, not promising), known (kept its shape, repeats a known result), out of
reach (over budget, memory ceiling, cut, failed, the deep lane full); a rule of none of them counts in the total. **A seed's
rough time** in Home's Workers, at a size none of its law has finished, is the law's own time at the size below over
the seeds that ran there (`rung_eta.own_rung_seconds`, `Repo.dashboard_live_candidate_timing`'s `rung_seeds`), times
the ratio of the sizes (898: it divided by 3 where the N-push ran 16, so 1,048,576 read 34 h 44 min for about 6.5 h).
**Since 954 Workers (Now researching until 1134) lists the longest-running first** (`app.js`, `liveLongestFirst`): its laws by their
longest lease, each law's leases by how long they have run, whatever order the fleet lists them in; a lease's bar is
the evolving blue or the probing green (`--evolve`, `--probe` in `system.css`, the same on the fleet ladder, the law
page, the Top page and the Dex page's working list), and one past its typical says so by its multiple alone.

**A resumed run's time** is its own: `rung_terminal.wall_seconds` counts every stretch its save carried
(`resumed.seconds_before`), and the fleet ladder's "time per
seed" reads it (`Repo.resumed_run_seconds`, found through the measurement whose input is the job's result); an attempt's
`wall_seconds` is its own stretch, so etime adds each attempt once and a paused stretch stays in the "halted" line.
Until its rung is measured a resumed run counts at its last stretch. A seed not yet finished counts in the ladder's
slowest at its time so far, marked +: a running one at its lease's age and the save's time before it
(`live_panel.resumed_seconds_of`), a paused one at its save's `seconds_spent`, the note read from the RAM scratch
or, once the relief moved it, the blob root (`live_panel.resume_note_of`). Every batch shown, the fastest is the least
of the batches', the slowest the greatest and its mark that batch's (`study_scope.merge_ladder`). A seed whose chains
have finished and whose worker is writing the result reads **committing**, not evolving, on Home's live list: the
worker's heartbeat names the job and `phase: committing` before its commit (`services/worker/main.py`,
`workers_now.committing_jobs`, 837).

**A probe's time on the ladder** (`observability/rung_distribution.py`) is its median over the seeds it ran on, from
`measurements.probe_seconds_*`. The box probe's median jumps (862, the operator 2026-11-25 09:12): it answers in
under a millisecond on a graph with no window of box sizes (it refuses, or the ball probe has already called the
growth exponential) and takes seconds on one that has a window, so its median reads 0 ms while most graphs at a size
have none and seconds from the size where most of the laws still running have one. Its 95th percentile shows the
full cost growing smoothly: in study 174 (06:26Z, campaign 1) 0 ms, 30 ms, 0.2 s, 1.1 s, 6.4 s and 29 s from 64 to
65,536, about five times for four times the nodes. The ladder's headers keep to one short line (787), so this lives
here; splitting the time into "read" and "refused" needs the probe's verdict stored beside its time, a schema change,
not yet planned.

A stop does not wait for a boundary: a pause, a shutdown or a lane yield writes `<staging>/stop`; both engines look at
most every `STOP_CHECK_SECONDS` (4), stop after the current move and return a checkpoint inside the segment
(`in_segment`); the loop raises `StopRequested`, the child saves it and exits 75, and the resume is byte-identical to
a run never stopped. The worker, and the supervisor for a suspended compute group or a shutdown, kill a child only
after `STOP_GRACE_SECONDS` (120 s since 840, 8 before): a save is JSON of every chain's edges, 19 s for the largest,
densest state of 65,536 nodes (eight chains at mean degree 32, 52 MB) and 38 s with its last whole chunk beside it,
and the 8 s ended 5 of 14 seeds of study 172 unsaved at one restart, three of them 5.2 hours into a chunk. A child
that has saved exits at once, so a stop is as quick as before for every seed but the largest. A memory shed and every
other preemption kill at once. **A seed also saves inside a long chunk** (840): every `SAVE_EVERY_UNITS` of work (8 T,
`scaleflow/one_shot.py`, a quarter to three quarters of an hour on the host) the engines stop as they do at the
budget, the loop saves that state and goes on from it in the same process, byte for byte the chunk never stopped, so
a kill costs at most that much work. Measured at 16,384 nodes on two chains: 1.2 s to write a save and 0.5 s to stop
and go on, which scaled to eight chains at 65,536 is under a minute in every quarter hour or more. A state saved inside
a chunk, or where one ended, carries the seed's last whole chunk (`whole`, `whole_envelope`), which a seed resumed
from it and then cut at its budget ends on.

## The graph archive (`artifact_store/graph_archive.py`, `operations/graph_keep.py`, 1051)

Until 1051 no final graph outlived its run: the edges sat in the checkpoint and the raw envelope, both transient, while
the record (`chain-record-4`) kept each start's graph only as its sha256 (of the edges written lower node first, sorted,
as little-endian 64-bit pairs). The archive keeps the graphs themselves, beside the dex and not in it, for the laws that
pass the whole selection: every law on the push list or done with it (`pushed`, `pushed_done`) and each class's central
law (`class_pushes`' kept classes, `push.central`). The controller writes the list each minute (the tick "the graph
archive's laws", flag `graph_archive_laws`, `gsd-graph-archive-laws-1`); the worker reads it at most once a minute,
keeps the last list read while the database is away, and hands the child the archive's folder (`var/graphs`, the blob
root's sibling) and the reason with each job of a listed law. After publishing, the child files every start's final
graph and the run's entry (`graph_keep.keep`); nothing it does there can fail the run (`kept_quietly`: an error is the
manifest's `graph_archive.error`), and the job's resource record keeps the note (graphs, new, bytes, seconds).

- **A graph** (`gsd-archived-graph-1`) is a short header (N, edges, sha256, `directed: false`) and its upper rows: each
  node's count of neighbours above it, then each neighbour's gap from the one before (the first from the node), as
  32-bit planes, xz 6 (3 past 8 MiB; the standard library's, so a host needs nothing more). A graph of unordered
  labels costs about 2 bytes an edge, near the entropy of its edges; a lattice, next to nothing. It is filed at `graphs/<N>/<ab>/<sha256>.gsdg`, so the same edges at another N
  are another graph, and read back only if its edges hash to its name.
- **An entry** (`gsd-graph-archive-entry-1`, `index/<ab>/<job_id>.json`) is the run's origin: the law (its spec filed
  under `laws/` by its content's hash), the way it was run (`runs/`: execution, record points, engine contract), N,
  seed, multiplier, sweeps, engine, the science fingerprint it was made under, build, campaign, why, the seed's verdict (`certified`, `refused`, `seed_ended`) and
  each start's own (`held_back`, `held_by`, `refused_alone`) as the folder's chain rows read them, and each start's
  graph. Graphs, specs and entries are written once, by a hard link from a file of their own: a second writer finds
  the name taken and leaves it.
- **The dex names each archived graph** by the first 16 hex digits of its sha256 (`final_graph` on the folder's own
  chain rows, null elsewhere: 78,793 rows of the dex of 2026-12-11T09:20:37Z would carry 2.5 MB of digests in full);
  its `made_by.graph_archive` gives the archive's entries, graphs and bytes, by reason.
- **A replay is its check** (`graph_keep.replay`, `zone_bench.run_again`): an entry is run again from its law and its
  way of running, as the child ran it, and every start's final graph compared byte for byte; the engines are
  deterministic, so any of them gives the same bytes.
- **A register entry reads it** (`graph_keep.read`): the register's `on_a_graph` names an entry's reader of one graph
  (`structure_census.census`, `one_shot.chain_probes`, `curvature_probe.read`, `quantum_walk.measure`) and the keys
  of its answer that are the entry's; the reader is given N, the edges and, where it takes them, the run's seed and the
  start's name, as the run gives them.
- **Runs from before 1051** are kept by running them again from the dex (`graph_keep.fill` on a zone benchmark's
  spec), each only where it reproduces its record to the bit.

## What every class's central law must hold (`observability/central_held.py`, `operations/central_work.py`, 1058 and 1059)

The operator, 2026-12-11 17:49: a measurement "should become part of the general set of measurements that are
asked/required/stored of every single central law of every class", and one added or changed is found missing or
outdated and read again "from wherever is needed". The register says it: an entry's `of_central_laws` names its sizes,
its seeds, its version (the code's own constant, held equal by a test) and the two functions that read it on a run
(`reads`) and sum a size up for the dex (`said`). Healing of the law's own space is the first (1,024, 4,096 and
16,384, three seeds, criterion 3). Since 1070 (`gsd-measurement-register-4`) every entry says how it stands to a dex's
records (`dex`: `of every reading`, `of central laws` with its `step`, or `not of a dex record` with why), each of a
record with its version and requirement (`measurement_register.dex_gaps` holds that an entry a dex carries a value of
is never said outside it); the Dex page's steps are `measurement_register.steps`, the entries of central laws placed
after push, and a central job's stage carries its requirement and version (`central_work.enqueue`,
`gsd-central-work-2`), so two requirements on one seed are two jobs. **Since 1082** (`gsd-central-work-3`) a size
where a central law ran fewer seeds than the entry asks waits (`SHORT`), each law that waits is put once on the push
list to the entry's largest size (`push_owed`, `HEAL_BY`, a central law there by `push_ladder.central_laws`), as is a
law the last dex holds back (`HELD_BACK_BY`); a replay that failed for good, a heal push that ended short and a law
no campaign holds are named (`FAILED`, `ENDED_SHORT`, `NOT_HERE`) and settle the law (`settled_laws`), so the strip's
heal step ends.

- **The store** (`artifact_store/central_store.py`, `gsd-central-store-1`), the blob root's sibling `central/`: one
  file a requirement, version, law, size and seed, written once (a part file hard-linked into place), holding the
  records of every start. A reading at another version stays where it is and counts as outdated.
- **The overview** (`central_held.of_dex`, `gsd-central-held-1`): each class's central law of the dex's class table,
  each requirement held, partial, outdated or missing, size by size, and each size's summary (`central.readings`).
  The folder's dex carries it, the dex press carries its parts', and a dex read in counts as held where its version
  is in force. The Dex page's class table says what each centre holds and what the fleet is doing about it.
- **The work** (`central_work.tick`, the controller's tick "the central laws' readings", every five minutes, flag
  `central_work`): the centres of the last dex written, against the store; what is owed goes to the fleet, the
  smallest size first, at most six seeds queued at once, each the law's own run at that size and seed (its rung run
  before a longer chain) asked again with `execution.central` beside it, in a campaign of its own (focus part `C`,
  decided by no engine, in the tier of the dex's laws read again). A size the law has not run here waits on its runs.
- **The read** (the worker's child, `central_work.read_quietly`): the run gives the law's own end state to the bit,
  the requirement is read on it (`own_space_screen.of_envelope`: every start the law made and certified, healed with
  the probes once) and filed in the store; nothing it does can fail the run. The campaign's runs are replays: the
  dex leaves them out of its runs (`dex.study_campaigns`) and the study bundle leaves the campaign out, saying why.

## The seed spread (`observability/seed_spread.py`, 1052)

A readout's spread over the k seeds of a law at a size (s, k - 1 in the denominator; r = s / |mean|; for a probe also
s over the root mean square of the seeds' own errors), recorded beside it and with no vote. A rung's summary keeps
each start's readouts as mean, se and seeds, se being s over the root of k (`two_chains`), so a rung row carries
`spread` (each start's `[s, r, k]`, the bundle's `rungs`) read from it, and the dex carries only `spread_seeds`, the k
that differ from the rung's seeds: the rest is its `per_start` se times the root of k (`of_dex_reading`). The check
(`trend`, `tools/seed_spread.py`) is the slope of log s on log N over a law's last four sizes, log r for a count that
grows with N; at zero or above it is a red flag to research.

**A pushed law's score** (`push_ladder.score_pushed`, 1052): once a minute the push's tick scores each law on the
push list or done with it on its home campaign's board, under the score in force, over its home sizes and the push's
sizes above them, again when the push reads a new seed or the engine pass wrote the home score alone; the law page,
the bundle's `law_score` and the dex's claim read that board.

## The course of a run (`observability/course.py`, 1053; every start and its own edges, 1107)

The one-shot doubles a run's length chunk by chunk and hands the child each chunk's state (`on_chunk`), every start's
graph in it. The child reads there the cheap metrics of every start's graph (to 1106 the twin starts' alone): edges, the
largest degree, components, the largest component's share and cycle rank, the assortativity and, to 16,384 nodes
(`DIAMETER_UP_TO`), the diameter's bounds, with the census's own functions; past 65,536 nodes (`CENSUS_UP_TO`) the edges
alone. The run's end is the last point; the points are saved with a resume state and kept by the run that resumes it.
The envelope and the compact evidence carry `course`; the bundle's chain rows carry each chain's own points from 4,096
nodes (`IN_THE_BUNDLE_FROM`), and the dex's chain rows since 1063. Nothing in `scaleflow/` reads it, and the run's bytes
are the run's without it.

**What a start's graph still holds of the start (1107, `gsd-course-2`).** At the child's start the starts' own graphs are
built again from their family, size and seed, by the function the one-shot builds them with (`starts_of`:
`scaleflow.one_shot.edges_of_a_family`, the given start's by `control_family_edges`; the empty start is no edge), each
kept as the sorted keys of its edges (`keys_of`: the lower end times N plus the higher). A point then also holds, for
every start (`start_counts`): `kept`, how many of the start's own edges the graph holds; `lost_nodes` and `lost_most`,
how many nodes the lost edges touch and the most at one node; `new_nodes` and `new_most`, the same of the edges the start
did not have; and `giant_leaves` and `giant_max_degree` of the largest component, with `accepted`, the moves accepted so
far. The end's point holds the largest component's degree histogram (`giant_degrees`; held at every point in the resume
state and dropped from all but the last in what is kept), and `course.late` says what the late window did to the start's
own edges (`late_of`: `start_lost`, `start_back`). `course.starts` is each start's own edge count.

**A graph is read again only where its chain accepted a move since the last point** (`_as_before`): a graph changes by
accepted moves alone, so a point whose `accepted` is the last point's is the last point, carried. A chain that ended
inside a chunk on as many edges as before and on another graph (swaps alone) is read, since its count moved; a point
written before 1107 names no count and is never carried. A frozen start is so read once a run.

**In the tables** (`reporting/study_tables.py`): a chain row carries `start_counts` (`start_of_chain`: the start's edges,
the end's, the points read, the least it ever held and when, the end's five counts, the late window's two),
`largest_piece` (its share, cycle rank, leaves, largest degree and degrees), `accepted_by_kind` (adds, deletes, double
swaps, from the chain's own record) and `artifact`, the run's result, which every reading of it names as
`input_artifact` (`operations/rows.READING_COLUMNS`); the dex's chain rows keep the same four (`operations/dex.CHAIN_KEPT`).
Six identities tie them (`tools/study_195_reading.IDENTITIES`, T7). From 1109 `start_counts` also holds the late window's
totals (`late_from_move`, `late_added`, `late_removed`), and two fields come from the seed's newest measurement, read
by one query that takes from each measurement only those parts (`study_tables.seed_values`): `probes`, the seed's own
reading of that start (each probe's value and error, or its refusal's code; `reach`, the half-volume radius;
`small_world`; `analysis_version`), and `census`, its end graph's structure census without its settings and timings.
The dex's writer keeps both under the measurement they came from (`operations/dex_kept.VALUES`, the per-measurement part
of the cache made general beside the seconds), so a measurement is parsed once, and a seed measured after a write is
read at the next.

**What it costs** (1107's notes, eight seeds of dex 194 run on 1106 and 1107 side by side in the sandbox): 0.28 to 0.37 s
more a seed at 4,096 nodes, 0.67 to 2.5 s at 16,384, 9.5 s at 65,536, of which 3.7 s is building the starts again;
0.24% to 2.7% of the seed's process seconds; its compact evidence 5.1% to 6.9% larger. The end graphs are the same to
the bit on both builds.

## The healing of a law's own space (`research/own_space_healing.py`, 1054)

A law's own end state and a damaged copy of it are each run on by the law as a declared start (the engine's given
chain; the chain from empty held to no room, `work_rooms`), on the same seed and so on the same random streams: 250
sweeps, then on to 2,500 from the short run's checkpoint (the long arm is the straight run of 2,500 to the byte). Damage
is scattered (the mender screen's rewiring, 1 in 256 or 1 in 16 of the edges) or local (the edges inside a ball of whole
shells around a node the seed draws, holding 1 in 256 or 1 in 16 of the nodes). Ten readouts are read at the start,
at 250 and at 2,500 (mean degree, the largest component's share, triangles and squares per node, the mean curvature,
the half-volume radius, the four probes). Over a law's seeds, each readout's difference between the damaged and the
undamaged run is counted in the pooled seed spread of their ends, the largest over the readouts every seed read: the
operator's words in the order collapses, frozen (only where the damage took something out), restores (within two),
eases, spreads, and the length by which it restored. A reading's four probes are 98% of its cost. The words have no
vote; the experiment reads a study's laws only once its committed known answers hold (`own_space_healing_criterion_2.json`).

## The film of a run (`research/film.py`, 1115, `gsd-film-3` from 1126, `gsd-film-4` after 1137, `gsd-film-5` after 1139, `gsd-film-6` from 1145, `gsd-film-7` from 1146, `gsd-film-8` from 1147, `gsd-film-9` from 1150, `gsd-film-10` from 1156, `gsd-film-11` after 1160)

No graph is stored (2026-11-11): a chain is the same to the bit every time it runs, so a film runs its seed again and draws the graph as
it goes. `film.Chain` holds one chain between its stages: `to(sweeps)` calls the engine's `run_simulation` from the last checkpoint; it builds the chain's
start with the one-shot loop's own helpers (`given_start_of_the_chunk`, `starts_of_the_chunk`) from the family its record names (the
record's `init` without `family_`); each chain draws from its own stream, so the others need not run. Checked at 1115 on law
C9 334e~03cad673~cdca at N=1,024 on seed 15, 7,680 sweeps: the chains from empty, from the random start and from the square lattice ended
with 1,029, 1,031 and 1,028 edges, their records' counts. `film.film` refuses a film whose last stage is not its record's end
(`film.differs`: edges, largest degree, pieces by size), a record whose moves are not whole sweeps, and a record that ended at the
mean-degree cap (the film does not pass the cap). `film.layouts` lays out the largest piece of each stage by classical MDS and 40 steps
of stress majorisation on its graph distances (from 1122 the two largest directions alone are sought, by Lanczos, and the
majorisation works 256 rows at a time: a stage at 4,096 nodes takes 9 s on one core where it took 34 s, its dots the same to 1 part in 10^12; 12 steps from the last positions where at least half the edges are kept), turned onto the
last stage. From 1126 every other piece of 12 nodes or more (`LAID_FROM`) is laid out the same way at the same scale and set beside those before it,
none on another (`beside`); the smaller ones stand on a ring round them and are counted. `film.frames` moves the dots between stages that keep half their edges and
otherwise holds a stage and fades into the next. A law of degrees alone with swaps rewires itself almost wholly between stages (the first
film kept 0% to 10% of its edges from one stage to the next), which is why the film says on each frame how much it kept.

**A film adds no sweep** (`gsd-film-6`, 1145; the operator, 2026-12-24 02:44: "our films shouldnt have to add more frames/sweeps themselves! because now our reported d_s etc probes are not measuring on the actual final last state"). Its last frame is the
graph the probes read. From 1122 to 1144 a film ran a chain on past its record's end by a rule and a limit of its own, up to 500 times the work of the run: law a283415b's films took hours, showed where its starts end, and threw those sweeps away, while the
law's page read and refused the unfinished graph. A run that has not settled now goes on first, as a run ("Films as queued work"). How the run ended is kept in its record (`ends_as`, `how_it_ends`, `ENDS`; on the last frame too until 1147):

- `empty`: no edge is left.
- `lowest`: its energy has stood for a fifth of the run, and 1,000 sweeps at the least, on the lowest any graph can have under its law
  (`degree_screen.floor_per_node`). Nothing lies lower; at a finite temperature that is not a proof that the chain stays there.
- `quiet`: no move was taken for as long as the chain had run before, and 1,000 sweeps at the least. A thousand quiet sweeps alone are no end: of 17 chains of law
  a283~d3182851~babe at N=64 (beta 4) every one had 93 to 1,072 such spells before it reached its lattice, the first after 7,508 to 70,514 sweeps, and
  none of its spells was longer than 0.35 of the run before it.
- `settled`: from 2,000 sweeps on, its edges changed over the last doubling by no more than twice the square root of their number (`edges_changing`), a straight line
  through its energy against log2 of the sweeps does not fall by more than twice its error over the last doubling or the last five (`energy_falling`), and the
  share of its moves taken in each of the last five doublings lies within a factor of 1.5 (`moves_unsteady`). The last is what tells a plateau from an end: a chain
  that takes fewer and fewer moves is still on its way, however level its energy looks.
- `unsettled`: none of these and its record is not certified: "the run ends here, still changing". A record that is certified and shows none of the four is said to be `settled`, since the certificate looks closer than a film's stages do.

**Its pace** (`research/film_pace.py`, `gsd-film-pace-1`, `gsd-film-7`; the operator, 2026-12-24 07:52: slower "where the degree distribution changes a lot", "even multiple frames per sweep"). Time goes by the logarithm of the sweeps, and slower where the graph changes most: the share of nodes that change places in the
degree distribution between two stages, above what the run does anyway, gets five seconds for each whole turnover, 40 s at the most. The first 64 sweeps are looked at 32 times a sweep for eight sweeps and 16 times a doubling after that (`film_pace.opening`), by cutting the run where a look is due: a run cut is the same run.
From empty a graph turns its degree distribution over about four and a half times in its first eight sweeps, which went by in under two seconds and take 25 now. **Its end** (08:05): once the last move is made the graph stands and its drawing goes on settling for four seconds, to the layout at rest (`comes_to_rest`: the
majorisation goes on until nothing moves, its path cut into 15 equal parts). No sweep is added. A largest piece of under a quarter of the nodes is drawn smaller, by the root of its share, down to a quarter of the width.

The rule only words the last frame, kept as `ends` and `end_said` in the film's JSON and row; no run, score or decision asks it. **The bottom plot** draws the mean degree to its own highest value, the
largest piece's share, and the share of proposed moves accepted since the stage before (16:57: "it might look frozen, but is it ... really
frozen?"), on a logarithmic scale whose floor is a decade under the smallest share seen; a stage that accepted none lies on the bottom line. **Colours**: a
dot's colour is its node's degree (`colour_of`): 0 to 4 as before, from 5 on four more in turn, so any four neighbouring degrees differ; a line above the plot
counts the nodes of each degree in its colour, 14 degrees at the most and "and N more" (`key_of`). **The lowest H per node** (`degree_screen.floor_per_node`) is named only where it
is a floor: the least over every degree of its degree terms and half its edges' own floor (`floor_per_edge`). An edge's floor is zero where no other term of the
law can fall below zero; where squares or triangles pay and their overlap costs, it is the least of `gain s / k + cost s (s - 1) / 2` over whole `s`, the shapes on one
edge (`k` edges a shape, 4 or 3), since every shape is counted once on each of its edges. For `5 (d-4)^2 - 6 induced squares + 1 square overlap` that is -2 an edge, at two squares
on each, and -4 a node, where the square lattice stands. No floor is named where a term pays and nothing holds it, or for the curvature term, which has either sign; until 1126 it stood on every law with a degree term, also where triangles or squares lower H under it.
`film.Screen` draws what does not change once and restores it under every frame.
**Its layout** (`gsd-film-8`, 1147): 1080 by 1350, the law and its three rows (temperature, locality, global moves, a line each, set smaller where one is long) above the graph and the counters under it (`COUNTERS`). No words mark the end (the operator, 2026-12-24 17:09: "I rather it be obvious from the continued movie instead of needing to mark it explicitly"). A run that settled ends at four times the length it first looked settled at, so its curves lie flat over the last two doublings, about six seconds, before the four in which the drawing comes to rest. The counters stand still there: `between` gives the sweep itself where two stages share one.
**The sweep under the curves** (`gsd-film-9`, 1150; the operator, 2026-12-24 23:14: "the sweep counter should move together with the line"). The sweep stands under the curves and goes along with their upright line (`inside` keeps it in the picture); a quarter, half and three quarters of the logarithmic width are marked with the sweeps at those
**The fourth line** (`gsd-film-10`, 1156; the operator, 2026-12-25 14:25: "add it in our videos as the last 4/th line to add on top of the other 3"). Of the moves accepted, the share that were swaps, 0 to 100%, blue and dashed, over the last 20 changes or more; kept as `course.swapped`. It marks where a graph stops growing and starts to be rewired, not where a sheet closes: there it stands at 100% before and after, and the moves accepted fall.
places (`quarters`), and the last sweep stands at the right end from the first frame on, with "so far" where the run was still under way (`last_said`). At a cut the graph fades and the curves do not: one line and one sweep go from the one stage to the next (`Screen.standing_at`). The build that drew the video stands in the top right corner.
**A film has no budget** (`gsd-film-11`; the operator, 2026-12-25 22:57, on three seeds "not visualized"). Until 1160 `film.work_of` allowed a film a thousand of the survey's budgets: at N=64, 256, 1,024 and 4,096 that is 4 x 10^14 units, 1.66 x 10^12 moves at 241 a move.
A run has had no budget since 1144 and makes its refused moves for nothing since 1146, so it passes that: study 204's laws 7eb4960f and cb33df47 run to 4 x 10^15 moves. The engine then stopped and said so, `film.Chain` did not look, and every later stage showed a graph from long before under its own sweep.
`film.differs` told it only by the edges, the largest degree and the pieces, which on a closed sheet are nearly always the same: of the 12 films of study 204's log of 22:34 that were past it, 3 were refused and 9 made. Now no budget is asked, a run that stops before its stage is refused with the move and
the reason, and the changes made are compared with the record's (`accepted_moves`): 31 of 31 shorter films of that log have their record's to the last one.

## A run under way has a page of its own (`/run/<job>`, 1150)

`resources/ui/run.html`, `operations/run_window.py`, `gsd-run-window-1`. It reads the run's kept state (`artifact_store/resume_state.py`), never the run: the graph and its energy, the curves from the chain's trajectory, `closed_sheets` for its surface, the history of looks. A running seed's bar on its law's page and the word "evolving" on Home lead there.
**One button stands beside what the run is doing, and it is the one that fits** (216, `run_window.PRESS_AT`; the operator, 2026-12-25 22:32: "'stop' is perhaps the better naming here [...] a button that shows next to the running state IF it is running and if it is not than it should become a 'start' and if it is already started and is in the queu then [...] 'put to the front'").
"stop" (`held_runs.pause`) while it runs: it saves where it stands, gives its worker up within seconds and is taken by no worker. "start" (`held_runs.go_on`) once it is stopped or was ended: it waits for its turn, from where it was saved. "put to the front" (`held_runs.to_the_front`) while it waits; first in line, or over, it has none. First in line is the run put there last: of the runs that "+ all" starts in one press none is, since they take turns with each other. `POST {do: 'run', job, press: 'stop' | 'start' | 'to_the_front'}`.
A run put to the front counts as pressed for from that moment (`pressed.note_put_first`), so it goes before everything that waits, a worker makes room for it within seconds, and it gives its place to nothing started before it. Who asked for it stays written in `requested_by`, with the mark behind it. The run is told all the same what it waits for
(`held_runs.keeps_it_waiting`): a smaller size its length is read from, or a campaign that is paused. A run of an engines' bench is not put to the front, since its runs are timed beside each other. "End" and "make a video so far" went from the page (the operator, 20:42); `held_runs.end` and `films.ask_so_far` are still there for the code that calls them.
**Its graph is shown in motion** (216, `operations/run_motion.py`, `research/motion.py`, `resources/ui/run_motion.js`; the same message: "we will see [...] the evolution up to the point that we have gotten it so far [...] exactly like GSD2 is doing"). The player is GSD2's (`web/player.js` there): from the first graph to the last one saved, a rest of four seconds, and again, turning; dragged it turns by hand, a press on the line under it
goes to a moment. The frames are the run made again from its seed, 24 for every tenfold of sweeps (12 from 1,025 nodes on), each what links came and went. A program of its own makes them, at the lowest priority, two at a time at the most, and only while the page is looked at (`LOOKED_AT_SECONDS`); it goes on from where it was whenever the run has saved itself further.
At each place where the run was saved the graph made again must be the saved one link for link, and that of a run that is over must fit its record; else only the last graph is shown, turning, and the page says why. Since frames stand evenly in the logarithm of the sweeps, nine tenths of a film of ten powers of ten are there once a tenth of its sweeps is made again; until the rest is there it jumps from
the last frame to the graph as last saved, and says so. The films stand in `var/run_motion`, the last 64 of them, and can be deleted at any time. What a graph on its way looks like (`research/shape_so_far.py`: "torn torus", 88% right) is GSD2's reading too, and says what it is now, not what it becomes. Above 4,096 nodes the page shows the still picture as before (`run_window.graph_of`).
**A video so far** (`films.ask_so_far`, `film.Until`, `film.Chain.until`) is the seed run again to the exact move of that state. `film.graph_digest` of its last graph must be the saved one's; the row is `film-...-w<sweep>` and the file ends `_sweep<number>.mp4`. Everything that counts a seed's own video leaves these out (`films_of(..., so_far=False)`).

## Laws written by hand (`operations/hand_crafted.py`, `gsd-hand-crafted-1`, the Custom page, `main.py craft`; after 1139)

The operator, 2026-12-23 17:43: "a 'customize' button on the specific law page that when you click on it brings you to a new page that starts with the same hamiltonian but is now aimed at
letting you change all its couplings/remove/add terms do w/e you want with it, then save it, its stored as hand-crafted, simmed to its end, and then video taped as well". `/custom?law=<id>` opens a
law of the folder as it stands (`hand_crafted.reading`); every weight, its scale with N, k, the terms, T or beta, the share of swaps and the locality can be changed, and what is written is checked as it is
typed (`GET /api/focus/craft-check?spec=`: `hand_crafted.checked`: the problems of `dsl.validate`, else the law's fingerprint, whether the folder has it, and the energy a node no graph can go below).
**Saved** (`POST /api/focus {"do": "craft", "from", "spec", "sizes", "starts", "seeds", "films", "note"}`: `hand_crafted.press`), the law is held in the push's campaign under its own fingerprint and a
run of every start chosen, 1 to 32 seeds each (`SEEDS_AT_ONCE`, 4 before 1147), is queued at every size chosen (64 and 256 unless said, to 4,096), as a pressed seed is, so before the fleet's other work. The document `hand_crafted` in `study_state` keeps which law
it came from, what was changed in words, the note and its runs; the law page says so (`crafted`). Saved again unchanged, a law runs the next seed. **As a file** (1146; the operator, 2026-12-24 08:12): "save" gives the law on the page as a `.json`, "save all" every law written here, in the shape the import folder reads (`hand_crafted.saved`, `hand_fed.file_of`); "upload" takes such a
file, a bare spec, or the file a law's page saves, and opens its laws on the page. The search field finds a law of the folder or of its dexes by any part of its name (`hand_crafted.laws_named`, `/api/focus/craft?find=`). **It joins the dex by itself** (08:15: "if it's unique enough, it should automatically join our dex
list"; `hand_crafted.join`, in the controller's pass): once all its starts have settled at N=1,024, what its eight starts ended as is set against the same reading of every law of the dexes read in and of every law run here for the dex; where no law ends so, it is written to `import/` as `hand_crafted_<its short id>.json`, by which it is read in
and gets the dex's runs. N=1,024 because the smaller sizes do not tell laws apart: of 12 laws of the dex tried, ten classes there and one or two at N=64 and 256. The page says which, and beside which law it stands where one ends the same. **To its end**: in a study of one run a seed it has no limit; in an older one it is given 5 x 10^13 units of work (`hand_crafted.WORK`,
by `budget_scale`) in place of the campaign's first budget. Nothing of the sampler, the certificate or the decisions is changed. Once a run is in, the controller's pass asks its film (`hand_crafted.keep`), which finishes the run first where it has not settled. A film refused is said on the page; one deleted is not asked again by itself. `{"do": "craft_stop", "law"}` lets the queued runs go. A law written by hand is a law of the
folder like any other from then on: its readings go into the dex this folder writes.

**What names a law** (229; the operator, 2026-12-25 23:26: "make a better/final selection of what is in and what isnt and then never have to re-do this ever again", and 2026-12-26 09:07, asked whether one card is to have one name: "Yes"). A law of `dsl_version` 2 is
named by what its card shows and by nothing else (`dsl.identity`): its terms with their weights, k and scale with N, its temperature or that it has none and how it goes with N, the shares of its moves, and where they go. A field that comes later counts only where a law uses it, so no name moves when
one is added. How a law is run is not in it: neither the sweeps between two looks nor a cooling. One law written in two ways has one name: a term of weight 0 is no term, N^0, N^-1 and N^-1/2 are `one`, `inv_N` and `inv_sqrt_N` (of a weight and of beta alike), no swaps are swaps of 0, and at zero temperature
beta says nothing. Laws whose cards differ keep names of their own also where they are one function (beta halved with every weight doubled); the function hash tells those. The hash still holds 250 sweeps and the empty start as fixed words, so a law that was made with 250 sweeps keeps
the name it had (babe, `a283~d3182851~babe`). A law of `dsl_version` 1 is named with its run, as before: no law of a study, a dex or a record changes its name. Its name seeds its random numbers, so a run can only be made again under the name it was made with. A folder that holds a
law under such an older name therefore goes on using that one on the Custom page and with `craft`, and it is found by both (`operations/law_names.py`). What is written by hand is version 2; a blind search draws version 2 where its grid says `"dsl_version": 2`, and version 1 where it
says nothing, so a study under way goes on as it began.

**A cooled run** (229; the operator, 2026-12-26 09:07: "make sure Cooling can be changed, it's... Part of the execution and not part of the fundamental law itself I think?"). A press on the Custom page, or `craft --cool-from BETA --cool-over SWEEPS`, may ask that its runs begin hotter
than the law and cool by equal steps of beta to its own (`services/worker/cooled.py`). It is off unless asked for: at 64 and 256 nodes a temperature that changes along the run was not sooner than a steady one (build 1163). The cooling stands in the run's rules
(`execution.one_shot.cooling`), so its films, its picture in motion, its saved state and its longer rounds are made with it. The engine's own cooling makes it, under the law's name, to the last sweep of the cooling; from there on it is a run like any other, the engines that make no
refused move included. It is first looked at once it has run as long again at the law's own temperature. Cooled runs have seeds of their own, from 500,000,000 on in each random source (`domain/seeds.py`), so none is ever taken for a plain run of the same seed. They stay on record
and have their pages and videos, and they count neither in what is read of the law, its class included, nor in what was seen of it.

## One run a seed (`scheduling/one_run.py`, `gsd-one-run-1`; `scheduling/longer_runs.py`; 1145)

The operator, 2026-12-24 02:44: "what do the videos then get right that the apparent initial run/sim/evolve didnt get?" Nothing but length: under 1144 a run was stopped after a first helping of work, read, refused as not at rest, and made again later from its
first move, eight times longer (below). A study whose design says `limits.one_run` (200 is the first) has no helping: its runs have no length and no work that ends them (`one_run.without_end`, in every policy `job_creation` writes), only `scaleflow/settled.py`
and the degree cap. Nothing is recorded before its end, so nothing is refused as unfinished and no chain is made twice.

**A long run shares.** A run counts as long once it has gone for ten minutes and three times the seconds its size's work is priced at, over all its turns (`longer_runs.long_from`, `running`, `BEFORE_SQL`). No more long runs go at a time than the share of the
workers on the System page while anything else can be taken; with nothing else to take they may have every worker. Where they are over their share and others wait, as many give way as others wait for, the one that has run longest first, none before it has had two
minutes; and once a turn has lasted an hour a long run gives its place to one that has run less (`makes_way`, asked every two seconds by the worker that holds the run, as the other reasons to give way are). Its state is saved and it goes on from that very move; of
those that wait the one that has run least goes first (`waiting`), and no chain keeps another waiting for good. A seed pressed for gives way to none of this, only to a newer press and to the turns of its own (1151).
Whether a run was ever taken is asked of its lease's generation, not of its `attempts`, which a run that gives its slot up gets back: until 1147 such a run counted as fresh, was first in the line and was taken again within the second (201's log of 2026-12-24: the runs of two laws, 426 turns of about two minutes, 5,700 runs waiting).

## The quiet phase (`services/worker/quiet_phase.py`, `gsd-quiet-phase-1`; `research/quiet_moves.py`, `gsd-quiet-moves-2`; 1146, cheaper from 1147)

The operator, 2026-12-23 20:15: "once we are in the quiet phase, ... perhaps we can swap out engines to one thats is optimized for that kind of work? where the majority of moves is rejected?"; 2026-12-24 07:45: "test whether or not we can switch engines mid-run to
adapt based on the current observed regime?". A design asks for it by `limits.quiet_phase` (201 is the first); it is written into each run's policy (`one_shot.quiet_phase`, `job_creation`).

**The engine without refused moves** (`quiet_moves.c`, built as the other C parts are). It holds every move the graph can take now with its chance (additions, deletions, swaps, and the local ones), which is the engine's own proposal times its own acceptance; draws after how many tries the next one is
taken (a geometric wait) and which one it is; makes it, and weighs again only what lies near. The law of motion is the same move by move, so it stands at each graph as often. Its wait and its pick are drawn from a Philox counter keyed by the run and by the try at which the graph last changed, moves are picked in the
order of their names, and their chances are summed as whole numbers (2^70 to one), so the sum does not depend on the order they came in: a run cut anywhere, saved, or given its edges in another order is the same run to the bit. The last 256 graphs are held, and one it comes back to is not weighed again.
Every chance is the engine's by a full count on 16 random laws of all 13 drawn terms, local moves and zero temperature among them; it stands at each of the 1,024 graphs of five nodes as often as its energy says; and from empty it is where the engine is after the same number of tries
(`tests/unit/test_the_quiet_moves_are_the_engine_s_moves_without_the_refused_ones.py`). It does not cover the curvature term, a law's local walk, or a run that is cooled.

**The sheet engine** (1149, `research/sheet_moves.py`, `gsd-sheet-moves-1`) makes the quiet engine's runs to the last bit for graphs of up to 256 nodes, on a processor with AVX-512. It weighs the whole graph afresh after each change: the price of every exchange of two links is a sum of rows looked up, thirty-two exchanges at a time, by five formulas checked against full
counts. A graph too dense for its 16-bit numbers is weighed by the quiet engine's own code, and the run is the same run. A change costs 34 to 61 times less at N=64 and 15 to 20 times less at 256 on a grown graph (one sandbox core; the table is in 1149's notes). **It takes the quiet engine's place** wherever it covers the law (`services/worker/quiet_engines.py`): each run
makes its first 24 changes with both and goes on with the sheet engine where they are the same; where they are apart, or it cannot be built, the quiet engine makes the run and the run's report says so (`left_out`). When a run goes over is unchanged, though the new engine would pay sooner: that would make other runs.

**The babe engine** (1151, `research/babe_moves.py`, `babe_core.c`, `gsd-babe-moves-1`) makes the quiet engine's runs to the last bit for `a283415b` and laws that differ from it only in what a node's degree costs, at beta 3.75 or colder, to 32,768 nodes. Two links far from each other are priced by the two alone and counted, not listed; every link remembers what the links near it change of that, and after a change
only what stands near it is worked out again. At N=1,024 a change costs 0.29 to 0.36 ms where the quiet engine takes 14 to 25. It stands after the sheet engine in `quiet_engines.MAKERS`, so it makes the runs of 129 to 1,024 nodes (since 1155: at 256 it takes 0.2 to 0.3 ms a change where the sheet engine takes 0.6 to 0.9; to 128 nodes the sheet engine is the sooner), compared over the first 24 changes as the sheet engine is. `research/babe_draws.py` (`gsd-babe-draws-1`) is another engine beside it, asked by nothing yet: the same law of
motion with random numbers of its own, nothing held for a pair, so that a change costs the same at any number of nodes while the graph still moves.

**Drawn stretches** (1152, `services/worker/drawn_stretches.py`, `gsd-quiet-phase-3`, first asked by 204). For graphs of 256 to 32,768 nodes, of `a283415b` and the laws the babe engines cover, a run is made without its refused moves from its first look on, at 1,000 sweeps, whatever they cost: nothing weighs whether that pays, since it always does. What is told at each look is which engine goes on (`goes_on_by`):
`babe_draws`, which draws its moves with random numbers of its own, while it draws no more than 5,000 moves for each it takes (a millionth of a second a change at 4,096 nodes, 5 to 40 at 1,024); else `babe_moves`, a third of a millisecond at 1,024 and more above. A run meets both as its graph asks, and a run cut anywhere is the same run: the choice hangs on the graph alone, the draws on the state of the run's own
source. Its course is recorded where a run's course is, its counts are added up from arrays and not change by change, and the share of swaps that can be made is counted sparsely (`made_of_swaps`). A graph in which a node would get more than eight links goes on by the other engine from the last point recorded. At 256 nodes too: runs that shook between graphs alike were 11 and 48 times sooner drawn, one that waits four times sooner without drawing. So a stretch by lists is weighed again after every 2,048 changes, and goes over to drawing at that change where it pays (`_by_lists`); how many it has made since its look is saved with the run. Below 256 nodes, and for other laws, it is the second contract. No run ends for standing still short of 4.5 x 10^15 tries. A limit of work, which every run of a study has, ends or saves it at the next point recorded.

**The surfaces on a law's page** (1153, `operations/surfaces.py`, `gsd-law-surfaces-1`). The report a run writes at its end (`limits.run_report`) names what its last graph is, from its links alone (`research/closed_sheets.py`, at any size since 1153: a tenth of a second at 4,096 nodes, half a minute and 1.8 GiB at a million; to 1,024 before, so a run that ended larger on an older build says "not read"). The shortest way round is told by one pass: the sheet is unrolled onto the plane from one node, each link that comes back to a node already placed is a step by which the plane falls onto itself, and the least such step, over all of them put together, is the width (`_unrolled`, `_way_round`). Before, a Klein bottle was walked round from every node, 36 seconds at 4,096 and weeks at a million; the test keeps that way as the check. A run under way says its surface at any size it is read at (65,536), and is drawn to 1,024. The law's page counts them by size: tori, Klein bottles, other closed sheets, sheets apart, none, with their Betti numbers; over each, from which starts and how many steps round and long. Each run's record is read once, 1.5 seconds' worth an answer, and the page asks again until all are in. No vote in a class or a score.

**The closed sheets of a folder** (1156, `surfaces.of_folder`, `/api/focus/surfaces`, `gsd-folder-surfaces-1`). A box of the Dex page: every law of which an ended run closed, by size, how many of its runs from the empty and from the random start did, how many from all starts, and as what. The laws that close out of nothing come first, those at the largest size before the rest; the laws of which no run closed are counted under it. Only a folder with a campaign that asks for `limits.run_report` is searched. A run is read once by the dashboard and kept while it runs, 1.5 seconds' worth an answer.

**What the probes read on a closed sheet** (1157, `surfaces.probed`, on a law's page and in the Dex page's box, from 256 nodes, where the probes begin). The links say that a graph closes and as what; beside it stands what `d_s`, `d_V`, `d_B` and `d_w` read on the same graphs, the least, the middle and the most, apart for sheets that are wide, long, or between. Where the limits lie was measured on tori and Klein bottles made by hand, 256 and 1,024 nodes, three walks each (2026-12-25):

| times as long as round | `d_s` | `d_V` |
|---|---|---|
| 1 to 3.2 | 1.87 to 2.04 | 1.94 to 1.99 |
| 4 | 1.71 to 1.89 | 1.91 to 1.98 |
| 5 to 7 | refused | 1.96 or refused |
| 10 to 64 | 0.98 to 1.12 | 1.04 to 1.13 |

So up to 3 it is wide and 10 or more is long, a tube, which is a line to a probe. Of the first nine closed runs of `a283415b` at 256 nodes, all from lattices, eight have a reading: six are wide and read `d_s` 1.89 to 2.03; a tube reads 0.97; one between reads 1.10. No vote in a class or a score.

**A law is written on its card** (204, 1157, `resources/ui/custom.js`, `law_badge.js`). On the Custom page the badge is unlocked: a tap puts a term in or out, sliding sets its strength and sign, the thermometer and the bars slide too; everywhere else a tap says that it is locked and offers the way there. A mix that adds more than it cuts, or cuts more, is sampled right: the engines weigh each by how often the other is tried, checked move by move for `babe_draws` against the formula.

**When a run decides next** (209, 1158, `operations/next_decision.py`, on a run's page). At a decision the time to the next one is reckoned from the stretches before it, whose sweeps cost less as a run gets older, which levels off; once a fifth of the stretch is behind, its own pace is all that counts, over as many of its last sweeps as are still to come. For that the api keeps the saves it has seen in its memory (64 runs, 512 saves each), not in the database: after a restart it takes the whole stretch until it has seen eight again. The give or take is how far off the same reckoning was at the last four decisions and how much the pace has swung since the last one, 10 seconds at the least. Tried on two runs of one law at N=1,024 on two workers; no other size or law. No vote in a decision: it only tells when one comes.

**A browser that drops its connection ends it quietly** (206, 1157, `services/web/main.py`), in the web process as in the API; only a fault of our own prints a traceback.

**Which engine made which sweeps** (1154, `Effort.went`, key `course` in the report's `effort`). A run notes each stretch as it is made: the engine (`vector`, `rust` or `python`, the study's own; `quiet`; `sheet`; `babe`; `babe draws`), from which sweep to which, how many changes and how many seconds of a core; stretches of one engine after another are one line. It is saved with the run and goes on with it, and a part made again is told once. The run's record and so the log hold it (`run_report.effort.course`), for studies that ask for `limits.run_report` (202 on); a run begun on an older build has it from where it went on.

**The engines that skip refused moves are listed** (218, 1160, `operations/skipping_engines.py`). The Engines page has them in a box of their own: their runs are not the study's engine's to the bit, so the bench does not race them. A run's page and the Engines page take their names and words from one place (`run_window.ENGINES`): an engine is shown by what it does ("tally", "sampler"), and a run's record keeps the name it was noted by ("babe", "babe draws", "babe late"). Each says what it is best for and what it is weak at, in words that name no term; the exact laws stand in the title of the cell. The two ways of sampling (`babe_draws`, `babe_late`) are one row, "sampler": the one the folder's study uses (1161).

**A settled graph drawn another way** (213, 1160, `gsd-quiet-phase-5`, `research/babe_late.py`; no study asks for it yet). Once few links of a graph of babe are cheap to give up, an exchange near itself is drawn through the link in the middle of the path it closes, by a weight held for each link, and every move keeps its chance. 1,024 nodes to 100 million sweeps take 1.6 times less at beta 4 and 2.4 times less at beta 5; to 10 million sweeps there is little or nothing to gain (`engines/engine_sheet/measured/late_phase.md`). It needs a processor with `avx512vbmi`; without it `babe draws` makes the run.

**Drawn from the first move, at every size** (1155, 193, `gsd-quiet-phase-4`, `services/worker/drawn_at_every_size.py`; no study asks for it yet). A run of a law the babe engines cover is drawn from its first move at every size `babe_draws` holds (2 to 16,777,216 nodes), and its points are counted from its changes (`research/babe_course.py`) and not by rebuilding its graph. To 32,768 nodes the engines that weigh every change take over where drawing would cost more, told at fixed looks and after fixed numbers of changes, so a run cut anywhere is the same run. Every other law is made as `gsd-quiet-phase-2` makes it.

**The page of a run** (194, 1155). At each doubling a run decides whether to finish (`one_shot`, `settled`); `decisions_of` tells every one so far from the kept state's history, in words of a node, and when the next comes. `engines_of` tells which engine made which stretch: what the run kept of it (`course`), and before that, for a run begun on an older build, what its points say. A picture is laid out from the one before (`film.layouts(after=)`), and anew every sixth time to 4,096 nodes if that lies better. A run that is over shows its engines and decisions from its record.

**A law's badge** (196, 200, 201, `resources/ui/law_badge.js`) draws a spec: from top to bottom where its tries go (near, anywhere), its terms at fixed places with its temperature, and its moves; on a law's page, a run's, Custom and Explorer. Every sign has a balloon in plain words. It is in two parts (215, 1161). The upper one is the law and could be drawn from its JSON alone: its name on top with the gear, the JSON and the picture, then the rest; it never changes. The lower one, under a dashed line, is what was seen of it, from `/api/focus/seen` (`operations/law_seen.py`): its class, the shapes its ended runs became with their shares, at the largest size with eight ended runs or more and without those that began as the square grid, and how many runs that rests on. `tell` and a new class touch only the lower part. The Explorer has the same card in each row (`row`), and a press opens it at full size. A new term of the DSL needs a place in `FAMILIES`, a drawing in `GLYPHS` and words in `MEANS`; a test fails until it has a place, and until then it stands at the end with a question mark. The curvature term stands there today.
**A law's badge** (196, 200, 201, `resources/ui/law_badge.js`) draws a spec: from top to bottom where its tries go (near, anywhere), its terms at fixed places with its temperature, and its moves; on a law's page, a run's, Custom and Explorer. Every sign has a balloon in plain words. Where the law's hash is given (a law's page, a run's) it has one row more: what its ended runs became, a drawn shape and a share for each, read from `operations/surfaces.py` at the largest size with eight ended runs or more, without those that began as the square grid; the hash; its JSON and its picture to save. In Explorer a badge is made once a row (`row`) and drawn as it comes into view. Where a law's beta follows N, an arrow beside the thermometer runs from the temperature at 64 nodes to that at 4,096, and the balloon names the betas. A new term of the DSL needs a place in `FAMILIES`, a drawing in `GLYPHS` and words in `MEANS`; a test fails until it has a place, and until then it stands at the end with a question mark. The curvature term stands there today.

**A temperature that follows the size** (220, the operator, 2026-12-25 22:42: "we want to be able to couple temperature/beta to N according to a specified ratio"). `dynamics.beta_scale` says how a law's beta goes with N; `dynamics.beta` is then its beta at 256 nodes (`dsl.BETA_AT`). `plus_log_N` with `r` is beta + r ln(N/256), `power` with `p` is beta (N/256)^p, and `log_N`, `inv_log_N`, `inv_N` and `inv_sqrt_N` are the scales a term can have, set to 1 at 256 nodes. A law without the field, or with one that changes nothing, is the law it was, under the same hash; any other is a law and a function of its own. Its beta stays above 0 from 64 to 1,048,576 nodes, or it is no law. **No engine reads the field**: `dsl.at_size(spec, n)` gives the law with the one beta it has at that size, `services/worker/law_at_size.py` does so at each door into the engine, and the run keeps the law's own name in its record, its checkpoints and its random numbers. The engines that skip refused moves cover a law only once it has been told its size. Where laws are compared by one number (`classes/nearest.py`, `db/law_columns.py`, a zone's box) that number is the beta at 256 nodes. The Custom page sets it on the thermometer, `main.py craft` with `--set beta_scale=plus_log_N:0.593`.

**The engines' folder** (1155, the operator, 2026-12-25 11:55: "since our engine set is growing, we should probably group them all together under the /engines folder"). `engines/engine_rs`, `engine_c`, `engine_base_asm`, `engine_vector`, `engine_watch`, `engine_sheet`, each under the name it had, so that no source changed by a byte and every engine's fingerprint is what it was. The science fingerprint files the Rust sources under their old names (`science_identity.filed_as`), so a folder's science is the same before and after. A build laid over an older one takes the six old folders out at its start (`operations/moved_folders.py`): the program's own files and what a compiler left there; a file of anyone else's stays and is named. The engines written for the quiet stretches (`quiet_moves`, `sheet_moves`, `babe_moves`, `babe_draws`, each a `.c` beside its `.py`) are still in `graph_scale_dynamics/research/`.

**A graph too large to weigh every pair** (1154, `research/far_layout.py`, `gsd-far-layout-1`). A run's page draws a graph to 4,096 nodes as a video does, from the distance between every two nodes, and to 65,536 from the distances to 160 nodes, each the farthest from those before it, and to the nodes linked with: 13 seconds of a core at 16,384, 50 at 65,536. Above 1,024 nodes it is made beside the page, one at a time, and the drawing before stands until it is there, with the sweep it is of; a graph the page has is not sent again. Videos are drawn as before.

**When a run goes over.** From 1,000 sweeps on, at eight sweeps fixed beforehand in every doubling (`looks`), the chance that the next move is taken is worked out from the graph. Where the study's engine would refuse more moves before the next one than weighing one change is worth, the run goes on to the next look without
refused moves, else by the study's engine. So a run goes over and comes back as its graph asks, and where it does is a matter of its graph alone: not of the clock, the machine, or where it was stopped. To N=1,024 (`LARGEST`); above that a change costs too much.

**What a change is worth** (`tries_a_change`) is told from the law and the graph's size and density alone: 40 moves a node, or 8 times the square of the mean degree where the law counts squares (once the square where it does not), whichever is more. It was set on 247 graphs of 27 laws, N=64 to 1,024, mean degree
0.2 to 28, from what a change and the vector engine took on each. It is a rule of thumb: for a law like `a283415b` (degree 4, 128 moves a node) the two are level at 65 to 125, but over all laws it can be off by ten times either way. That costs little, since it matters only near the line; in a run that waits long, the chance lies
far below it. A single line of 150 moves a node for every graph, tried first, was off by 30 times on dense graphs that count squares. A graph is weighed at all only where the stretch to the next look is two such changes long (`WEIGHED_IN`), so weighing cannot come to more than about what the engine would have spent.

**A graph is weighed once** (`alive` in `quiet_moves.c`): the moves held are kept from one look to the next and from one stretch to the next, and a graph that has not changed is not weighed again; for a graph with many moves open the weighing stops as soon as their sum tells that it is not quiet. Before that, four runs of the
trial that take 1 to 5 s now took 8 to 54 s, nearly all of it weighing the same graph again. A stop is heard while a graph is weighed.

| N | one change (`a283415b`, one core of the sandbox) | the same time on the vector engine |
|---|---|---|
| 64 | 1 to 4 ms | 1,000 to 4,400 tries |
| 256 | 5 to 13 ms, from 1147 4 to 10 | 6,000 to 17,000 |
| 1,024 | 32 to 86 ms, from 1147 15 to 28 | 50,000 to 130,000 |
| 4,096 | 700 to 850 ms | not used |

**What a change keeps** (1147, `quiet_moves.c`; the runs are 1146's to the bit). The sums are changed by what the change moved and not added up again (`hold`, `drop_move`, `settle`). Two links far from each other are swapped at a price that is the sum of their two losses, so such swaps are weighed by the likeness of their links' losses and
not one by one (`liken`). What was weighed at a place is remembered under what stands round it, and taken again where the same stands there again (`place_of`, `beside_swaps`). `check` compares the moves held with those of the graph weighed afresh, bucket by bucket: a sum that agrees is not a set that agrees.

**What it draws from.** The stretch without refused moves is keyed by the state the run's own source stood in when it began; that source does not move meanwhile. So a run that went quiet is another run of its seed than one made without the switch, from that sweep on, and is not compared with an older record to the
bit: `rung_terminal.quiet` names the contract and the sweep it began at, the chain's row carries it (`quiet_from_sweep`), and the dex's check passes such a chain by where it compares move by move and still compares how it ends. A refused try is counted by its share, not drawn: what a record says it proposed and
refused in that stretch is the expected number, what it took is exact.

**Sooner, for a study that asks** (1150, `gsd-quiet-phase-2`, first asked by 203). What a change is taken to be worth was set when one cost 3 ms; the sheet engine makes it for a tenth of a millisecond or less at N=64, and a run of `a283415b` then spent two thirds of its time in moves the main engine refused before it went over. Under the second contract a
change is worth 5 tries a node to N=90, a try a node for every 18 nodes to 256 and 40 above, up to a mean degree of 5 where a law counts the overlap of squares (denser graphs the sheet engine hands back) and 12 elsewhere; and a run below 256 nodes is not probed on its way, as no probe gives a number there. 24 runs of `a283415b` at N=64, twelve
seeds from an empty and a random start, took 34 s in place of 125 s of a core, each of both on the lowest energy. The law of motion is the same, so what is expected of a run is too; its draws after its first look are others. `gsd-quiet-phase-1` is unchanged to the bit.

**No run ends for standing still.** Under 199 and 200 a run ends once it took no move for as long as it had run before (`settled`, "quiet"). On `a283415b` at N=64 that ended 4 of 57 seeds, and 4 of 80 fresh ones, above the lowest energy its law allows, their next change due within about as many sweeps as they had waited. Under
`limits.quiet_phase` such a run goes on, twice as far each time (`to_its_end`), while its graph has a move it can take and stands above that energy, to 7 x 10^13 tries: a wait costs nothing now. 48 of 48 fresh seeds from four starts then ended on it, in 3 to 28 s each, where the vector engine takes up to about half an hour (33 million sweeps).
A graph with no move left ends at once, as before. The rule itself (`scaleflow/settled.py`) is frozen and unchanged: what goes on is decided in the layer around it.

**Two readers of shapes** (1147; the first asked by 202 from 1148). `research/closed_sheets.py` (`gsd-closed-sheets-2`) tells a closed sheet from its links alone, at any size: every link lies in exactly two squares (or two triangles) and the faces round each node close into one ring. Nodes less links plus faces, and whether left stays left all the way round,
name it (torus, Klein bottle, sphere); a flat one of squares also has its steps round and its length; `pieces` reads each piece of a graph. `research/level_shapes.py` (`gsd-level-shapes-1`) tells at zero temperature whether a run that still takes moves only goes round: every graph of the same energy it can reach is made and counted once for
its shape, and where all are seen and none has a move down the run is over. A shape is told by links and by ways of two and three steps, which is no proof that two graphs are one. Either enters a study only by a design and a criterion committed first (`docs/agent/HANDOVER_1147.md`).

**What a run ended as** (1148, `limits.run_report`, `gsd-run-report-1`; `quiet_phase.report`). The last graph is not stored, so the worker that holds it reads it: each piece's closed sheet, its steps round and length, the **Betti numbers** of its faces (pieces, ways round that no faces fill, rooms shut in: 1, 2, 1 for a torus, 1, 1, 0 for a Klein
bottle), and for a graph that is none how many links and nodes are off; how far its energy stands above the lowest; from which sweep on it stood there; and the seconds and changes of the quiet engine by its contract and build (`Effort`, kept in the saved state, so a run taken up on a later build names both). It stands in the chain's row as
`run_report`, has no vote in a gate, a score or a class, and a reader that fails costs the run nothing. To N=1,024 and six links a node. **The lowest energy with chords** (`limits.lowest_by`, `gsd-floor-with-chords-1`; `degree_screen.floor_with_chords`): a law that pays for squares with a chord has at most as many of those as pairs of
triangles on a link, which gives `ad81c988` its -11 a node. Only a run whose design asks counts it, since `scaleflow/settled.py` ends a run on that energy and no older study's run may end otherwise.

**How far a law can go** (1150, `limits.law_edges`, `gsd-law-edges-1`; `research/edges_of_a_law.py` plans, `operations/law_edges.py` asks the fleet; the operator, 2026-12-24 22:22). For each law of the import folder, one after the other, at N=64. **What it does** is the word nine in ten of its seeds end with (8 from every start), told from the run's report: a flat closed sheet, closed
spheres, a curved closed sheet; where nothing closes, from the edges, by `limit_sweep.ended`. A start that begins there is run and not counted. **Its edges**: every weight, the anchor's degree, beta, the share of swaps, the share of additions among additions and deletions, and locality are each moved alone, all steps of a side at once on 4 seeds a start; a value holds where half its seeds do it; the step
in which it is lost is halved to a twenty-fifth of the value as drawn, and both sides are run on 8 seeds. **The fastest**: the best values of each parameter together, then steps of a fifth of the room round the best law so far, four rounds at the most while one gains a fifth; compared by the sweep from which a seed stood there, over the slowest quarter of seeds. The three best and the law as
drawn on 16 seeds, the best and the law as drawn at N=256 on 4. **Then the edges at N=256** (`beside`), on half the seeds, beginning beside where they were at 64. Everything asked is an ordinary run in the push's campaign (`requested_by` "the edges of ..."), so what is owed is worked out anew from the runs themselves each pass and a stop loses nothing; the state document `law_edges` holds what was asked and why, and enters the log's `focus.json`. **A run that takes fifteen times the middle run
of the law as drawn**, a minute at the least (five times and ten minutes at N=256), counts as not there and is ended, unrecorded, by itself; once half a law's seeds are not there, its other runs are ended too, and the edge says "not there in time". No study before 203 asks for any of it.

**A ladder of its own** (1148, `campaigns[].ladder`, `dex.ladder`; `study_design.ladder_of`): sizes, seeds, `first_seed`, and `bought_to`, the last size the study buys by itself. A design that names none is unchanged. `listed.source: import` takes a listed law from the folder's `import/` by its hash, so the tree holds no law.

## Chains carried on until they have settled (`operations/to_the_end.py`, `gsd-to-the-end-2`; `scaleflow/settled.py`, `gsd-settled-1`; 1144)

The operator, 2026-12-23 19:46: "all chains get unlimited time to settle, no exceptions, because our stopping condition doesnt depend on time but on observed metrics changing over time". Until 1144 a run that its budget ended
stayed as it was ("still moving", 1135), and from 195 on no longer run was bought for it.

**Rounds, and no last one.** A start's seed that has no run at rest and none at the degree cap is owed (`to_the_end.owed`, read from `seed_chains` once a minute by the controller's tick). It is made again on the same seed with
eight times the work of its longest run, looked at from early on but ended no sooner than at twice the length that run reached, and so on without a limit. The one that has had least work goes first, a seed pressed for before that, so a chain that takes days
holds up no other. The jobs stand in the push's campaign, which no decision engine reads: the study's own campaigns, their decisions and their bars see nothing of it. A law is read over every campaign of the study alike
(`dex_groups.at_own_pairs`), the longest run of a seed in place of the shorter ones, so the law's page, its class and the dex the folder writes take the longer run by themselves. No more run at once than the share of the workers
chosen on the System page (`{"do": "to_the_end", "share"}`, `main.py to-the-end --share`; a quarter as it comes, nought turns it off). A start whose larger size is queued or running waits, from the size on where a run takes its
length from the smaller ones (`run_length_floor`), since that run would wait for this one to the end of its own budget.

**What ends it.** The certificate, and `settled.reading` beside it, which `run_one_shot` asks for where the job names `settles_by`. Over the last five doublings of the chain's sweeps and over the last one alone it asks: does the energy, the
number of edges, the spread of the degrees, the share of nodes with no edge, the number of pieces or the largest piece show a trend of more than three of its own errors (`certificate.widened_line`, its error widened by the
correlation time)? Do its junctions, the nodes of three links and more, counted from the graph at every look, show one? Has the share of the moves taken changed by more than half? If the answer is no to each, it has settled: it shakes about one level, or goes back and
forth between states. Two more ends need no independent samples: no move taken for as long as it had run before and 1,000 sweeps at the least (`quiet`), and standing on the lowest energy any graph can have under its law
(`degree_screen.floor_per_node`) for a fifth of its run and 1,000 sweeps at the least, with no trend in the rest of what is watched in that time (`lowest`); such a run ends `frozen`. The older end by two looks with next to no change
(`equilibration.frozen_twice`) counts only where nothing is still changing.
Each look says in words what still moves (`certificate.settled` in the run's record). A run that asks for it looks once a doubling.

## Films as queued work (`operations/films.py`, 1117, `gsd-films-3` from 1122, `gsd-films-4` after 1139, `gsd-films-6` from 1145)

A film is asked for one law, size, start and seed of the folder's own runs (`films.ask`); the record is the folder's chain row
(`operations/rows.chain_runs`), the seed with the longest run there unless one is named. It is refused before anything runs where there
is no such run, where `film.refusal` says the record cannot be filmed (moves not whole sweeps, ended at the cap), and where its price does
not fit the host's room. **The price** (`films.price`): memory, the larger of the seed's own peak (its attempts' PSS, else USS, else RSS)
and the layout's arrays, 40 bytes a pair of nodes (`LAYOUT_BYTES_PER_NODE_PAIR`, measured at 1122 as the process's own memory over
`film.layouts`: 36 at 1,024 nodes, 27 at 4,096; 89 to 1121; 0.6 GiB at 4,096, 10 GiB at 16,384, 160 GiB at 65,536), plus every stage's
edges held at once; the room is the host's ceiling as admission reads it (`memory.admission_headroom`, `ceiling_bytes`: its memory less
its floor), and a refusal says the room it would need and the largest size of the ladder that fits. **The time** (`films.expected`, 1122): the
record's own seconds for the chains a replay runs (the chain from empty, the random start's and the asked one), and what a stage laid out and a
frame drawn took at that size on the newest build that made films here (`films.costs`: medians; a size with no film grows as the two nearest did, the
layout as N cubed where one size is all there is); before a film is made here no time is said. **The queue** is the tree's record of auxiliary work, the
`auxiliary_attempts` table (`work_kind` `film`): asked is `submitted`, then `running`, then `done`, `refused` or `failed`; no schema
change, and telemetry already lists a submitted or running row as active work. A film asked again is one row (`attempt_id`: law, start,
size, seed); one refused or failed may be asked again, and from 1126 one made by an earlier film contract (`film.drawn_as`, `films.drawn_as_now`): its seed is offered
again beside its film, which stays in `video/` until the new one replaces it. **The claim** (`films.claim`, 1122, the operator's word of 2026-12-21 16:27: "movie generation should definitely be able to take up all the slots"):
every slot that is free, whatever the split gave it, first asks for a seed pressed for and then for a film (`executor._asked_for_once`), under the lock
that holds every memory claim; the first film in the order asked that fits the room admission has left (`next_that_fits`) is taken, and its price is held
against every other claim while it is made (`memory.lease_memory_observations`). A film passed by for ten minutes lets no smaller one pass while
seeds run; one that fits not even with nothing running is refused after a minute (`_set_aside`). While a film waits the blind draw starts nothing
(`worker.claim_simulation_for_owner`, `modes.drawn_blind`), so the order is: pressed seeds, films, the pushes and zones, the blind draw. Where a
pressed seed that a worker could take now has waited 3 s with no slot free, the newest film that still runs its seed again gives its place (`films.gives_way`), and gives it again only once a
seed pressed for has started since (`gave_way` in its row, `films.pressed_since`): until 1145 a seed that waited for its own smaller size counted too, and 199's films began and gave way every second for as long as it waited. **It goes on where it was** (1145):
the run is made in pieces of about a second, its state and the stages so far kept in the slot's scratch every half minute and whenever it stops (`film.keep`, `film.taken_up`; another run's, another build's or a broken file is not taken up). A running film whose slot's
process is gone or that has said nothing for an hour goes back too (`films.recover`); one whose process died three times at one place is `failed` and says so. **It can be cancelled** (`films.cancel`, `{do: 'film', cancel: <attempt>}`, or `cancel: true` with `law` and `n` for a
whole size): a waiting one at once, one being made at its next word; its row reads `cancelled` and it can be asked for again. **The making** (`films.make`): `film.film` on the fleet's engine
(`services/worker/engine_rs`, the same chain to the bit as the Python engine that made the record in the test), in the slot's own
process, saying its phase and stage every second (`films.tell`, in the row's metadata, and in the slot's heartbeat as role `film`), stopped
at the fleet's stop and given back whole; its JSON and its last frame are committed to the blob store, their digests in the row, the film itself goes to `video/` (below), and no graph
is written. A film runs no job and writes no chain, reading or attempt, so a study's tables and its reader are as they were. **The
film as a file** (1121, the operator's word of 2026-12-21 13:13): the slot that made it also writes it into the folder's `video/`, beside
`var/` (`films.video_of(var)`), as `C200_f5b0~45b5e5ff~8f3c_N256_fcc_seed15.mp4` (`film.file_name`: the law's name as the film's own title has it, its class
first, `C0` where it had none when the film was made; then the start as the page names it, `random` for `given`), written under a name of its own and renamed into place, so a half-written file is
never seen; the row keeps `film.video` (`video/<name>`), or `film.video_error` where the folder could not be written. Every slot, as it
starts, puts each made film that is not in `video/` yet there and gives one kept under an older name today's (`films.keep_every_film`,
`films.called_as_now`, `executor._films_kept`): 1121's long name, the law's short id with no class before it, `4D` for the tesseract start. What the
operator wrote before a film's name stays before it. `video/` is the folder's own (ignored by git, skipped by the size ratchet) and `main.py reset` leaves it.
**That file is the film** (`gsd-films-4`; the operator, 2026-12-23 17:43: "we want to directly reference the video/data in the /video folder so that we can remove old/stale videos just by
deleting the video in that /video folder without needing to worry about cache somewhere"): the pages play and download it from there (`films.served`), no copy is kept in the blob store, and one that
an earlier build left there is deleted once the film is in `video/`. A film whose file is gone is noticed by the controller's next pass (`films.removed`): its row reads `removed`, its JSON and last
frame are deleted with it, no page lists it, nothing makes it again by itself, and its cell offers the film anew. A film renamed after its own name (`knot_C0_a283~...`) is still found. A `video/` that is not there at all
says nothing of its films. Only where the folder cannot be written does the film stay in the blob store, with `film.video_error`. A backup carries the blob store and so carries no film: copy `video/` beside it.

**A film's picture in a file manager** (1126, 1132). The film carries its last frame as its cover (`film.cover`, an attached picture in the MP4), and `operations/film_thumbnails.py` writes the
same frame as the thumbnail the desktop keeps for that file, which a file manager shows before it makes one: a PNG at each of the store's four sizes in `$XDG_CACHE_HOME/thumbnails` (else
`~/.cache/thumbnails`), named by the MD5 of the file's address and saying the address, the file's time in seconds and its size, all three of which must be the file's (the freedesktop
thumbnail specification; KDE's `ThumbnailCache::matches`). `films.kept_in` writes it for the copy it is about to rename into `video/`, so no open window sees the film without it;
`films.keep_every_film` writes it, when a slot starts, for a film renamed or changed since, and moves that file's time by a second, which is what makes an open window read it again. It is the one
thing the fleet writes outside its folder, and only where the desktop has such a store already (`a_desktop_keeps_them`); a thumbnail that cannot be made is said in the film's row
(`film.thumbnail_error`) and the film kept.

**The videos of a law have a box of their own** (1150, `videosBox` in `candidate.html`; `films.offers`, `films.with_its_files`). What is in it is told by the names of the files in `video/` (`films.told_by_name`), so a file needs no row, and it is played from that file (`/api/focus/film?law=&file=`, only a name the list holds).
`{do: 'film', law, every_seed: true}`, with `n` for one size, asks for each seed with no file, none on its way and no failure (`films.is_owed`); the page's stamp carries a digest of the law's files, so one that comes or goes is seen. A seed whose first run still goes on can be asked for: the film waits (`its_run_ends_first`) and
`films.due` lets it go once the run has settled, or refuses it once the run is ended. More than three seeds of a start without a video are a number to open.

**From 1150 the folder makes by itself only the films of each class's central law, once the dex has confirmed it** (`own_films.confirmed`): one settled seed from every start, at the largest size to N=1,024 where the most starts have settled. The Dex page still lists every even law. What follows is 1145's, for how they are taken and shared.

**The films the folder makes by itself** (`operations/own_films.py`, 1145; the operator, 2026-12-24 03:32: "have these kind of chains show up in my dex and have videos generated for all their starts so we can confirm visually", and 03:43: "only for those that make it into the dex").
A law is *even* at a size where runs of two of its starts or more settled there on one piece in which every node has the same number of links, the same from both, and one of them took a move to get there (`own_films.even`: the links from the run's edge count and largest degree, the one
piece from its compact record). For every even law that is a member of the dex this folder last wrote (`dex_written.members`, so not one of the archive) the controller asks one film of every start that has a settled seed there, also of those that ended otherwise, to N=1,024, the law with
the most even starts first, and no more than 24 waiting at once. They are the last films taken, by no more than their share of the workers (an eighth; `own_films.at_once`), and hold neither the blind draw nor a film asked for. A film takes as long as its run did, so the
shortest goes first, and one that has gone on for ten minutes gives its place to one a third as long or shorter (`films.shorter_waits`). One cancelled or deleted is not made again by itself. The Dex
page's box **Even laws** lists them, plays them and sets the share (`/api/focus/own-films`, `{do: 'own_films', share}`).

**The videos of one law play together** (1147; the operator, 2026-12-24 15:45: "auto start looping them all at the same time"; `system.js`, `playTogether`, `playOn`). Videos that stand side by side (`.cls-films`: a law's row on the Dex page, a class's page, a law on the Custom page) are one group. "show" starts the group, and so does play on any
one of it while none of it plays. Only those in sight run, told by an `IntersectionObserver`; one that comes in while the group plays joins it, one paused by hand stays so until it has left the view.

**On a phone a page plays a small version of each video** (211, 1159, `operations/small_videos.py`; the operator, 2026-12-25 17:56: "the play all button on desktop works flawlessly, on mobile, that takes forever [...] thats way too much data to just pull over the 4g/wifi like that"). A phone lays a law's page out 1,170 pixels wide, so twenty videos are in sight and begin at once, each
1080 by 1350 and 1.2 to 4.5 Mbit a second; and the index of a film made before 1160 stands behind its pictures, so nothing of it shows before the end of the file has come (since 1160 `film.cover` writes it in front). The small version has every frame of the film, is 432 pixels wide, asks for 400 kbit a second at the most and has its index in front.
A thread of the API (`keep_ready`) makes them, one at a time: first those a phone has asked for, at the priority of the runs, since somebody waits for them, then the newest, behind the runs (nice 10); one of these under way is let go when a phone asks for another (1160: at nice 19 one took minutes beside a full fleet). They stand in `var/small_videos`, named by the size and time of the film each was made of, and one whose film is gone or has changed is deleted on the next pass, so deleting a video in `video/` is still all it takes.
`system.js` tells a phone by its pointer (`onAPhone`: it cannot hover and is coarse, so a tablet is one too) and adds `size=small` to the address of the film and of its picture (`videoSize`, on every page that shows videos). `/api/focus/film` then sends the small one in parts of 256 kB: a browser holds six connections to a server at the most, and with parts of 2 MB
the seventh video waits for the first six. While it is still being made the answer is 503 and the page plays the film itself in its place for as long as it is open (`videoItselfInstead`, 1160; in 1159 it asked again every three seconds, so the button flickered and nothing played); a film no small version can be made of is sent as it is. The larger window (⤢) on a phone plays the film itself from its parts, where every other screen fetches it whole first; a download is always the film itself.

**A law's address** (1147; asked on 2026-12-23, 14:58) is `/law/<hash>`, with `campaign`, `tab` and `dex` after it as before (`system.js`, `lawHref`; `services/web/main.py`, `LAW_PAGE`; `LAW_ASKED` in `candidate.html`). `/candidate?candidate=<hash>` still opens it. A file saved from a law's page or the Custom page is named by
`lawFile`: the name the page shows without the class, since a class can change and a law cannot.

**One press for every start of a size** (1135): beside each size of a law's page "+ all" starts a seed of every start there and "▷ all" visualizes one of every start (`data-every-start`, `withEvery` in
`candidate.html`; `{do: 'more_seeds', law, n}` with no `starts`: `push.every_start_at`; `{do: 'film', law, n, every_start: true}`: `films.of_every_start`). To 4,096 a start needs no run at the size below;
above it only the starts that ran the size below are taken, and the answer names the others. Beside it "× end all 22" ends every run of the law at that size that waits, runs or is paused (217; the operator, 2026-12-25 21:26:
"the controls need a 'end all' button"; `{do: 'end_all', law, n}`, `held_runs.end_all`; the number is `unfinished` of the size, from `push.runs`), and is there only where there is one. No press fills a law to 4,096: that is the default of a design (`every_start_to`).
**The controls of a law's page are one panel** (1145; the operator, 2026-12-24 02:44: "1 clear control panel where ALL interaction is, the rest is just different tab selection"). Each start's column begins with its tick, which draws or hides it in every plot
(`startTick`; the key above the plots stands only where the panel is folded or has no table: `has-start-heads`). Each cell has one "+", a seed more, and a button for every seed that ran there (`seedVideo`, from the cell's `each` in `films.offers`): ▷ visualizes it,
◌ is on its way, filled as far as it is, with a × beside it that cancels it ("× all" cancels a size's), ▶ plays it in a window on the page (`filmPlay`) with ⤓ beside it. Past four seeds one stands at a time with a step up and down. A seed being visualized has its bar in the cell beside those that evolve and are probed, in
a colour of its own (`--visual`), with its time left; one that failed says why under the table. "▷ all" takes one seed not visualized yet of every start (`films.next_seen`). **A run that has not settled goes on first** (`films.ask`, `to_the_end.finish`): it is
asked for as a pressed seed with no limit, the film waits for it out of every worker's way (`its_run_ends_first`), and the controller's pass lets it go once the run is in (`films.due`). Customize, the JSON and the pictures stand together beside the law's name;
saving a picture copies nothing, copying it is a button of its own. The film is served
by `GET /api/focus/film?attempt=<id>&part=film|json` (`focus_route.film`, `films.served`) as an attachment named as `video/` keeps it
(`Content-Disposition`, which the web passes on with the ETag: `streaming.PASSED_HEADERS`): only a film this folder made, by its digest in
the blob store (`BlobStore.path_of`), never a path a request names.

**Home's first box is Workers** (1134, `observability/workers_now.py`): one row a law and campaign with work under way, whatever asked for it. `workers_now.laws(repo, making)` reads
every campaign: the leased runs (`running`), the leased probes and the joins of a law's readings (`probing`, a join marked `joins`), and the films being made (`filming`, from
`films.making`). The parts of its rows add up to the header's busy workers, which count the same rows of the same tables (`Repo.slots_at_work`, `Repo.active_analysis_claims`), and a
test holds them equal. The overview of any campaign carries the same `active`, so the box stands while a dex is checked and nothing is drawn. The landscape, the Top 100 and the
fleet ladder under it read the campaign shown, named by its work (`GSD_SYSTEM.campaignName`: the blind draw, the dex, the push, zone neighbours, laws put in by hand). A film's time
left is `films.timed`: for one being made, the current phase's seconds a stage for the stages left in it, then its later phases as priced; for one waiting, when a slot comes free.

## Slots standing free while seeds wait (`observability/fleet_stalls.py`, 1109, `gsd-fleet-stalls-3` from 1116)

The operator heard the fan slow for 10 to 20 s at a time during 195 on 1108 and saw the CPU near 15%. From the bundle
(`tools/fleet_reading.py`): every queued seed stayed claimable by the size rule through each stretch (no smaller size
of its law open), no memory hold ran, and its compute report counts 2,366 claims deferred by the launch ramp
(`scheduling/memory.launch_ramp_state`, `transient_launch_ramp`) at N=256, 1,024 and 4,096, the last at 20:21:55. That does
not yet say what held each stretch, so the telemetry loop records it: at each poll where 4 or more of the slots
stand free (`active_slot_limit` less the runs and analyses in flight) while a seed is queued, `fleet_stalls.observe`
writes a line to `var/fleet_stalls.jsonl` with the database's busy backends (`pg_stat_activity`: process by its
application name, state, wait, seconds in its transaction and its query, the query's head, `pg_blocking_pids`), the
scheduler's split of the slots, the memory hold, each executor slot's heartbeat of the last five minutes, and the
claims deferred for memory in the minute before by reason and size (the last 2,000 events by their key, so the read
stays bounded). Nothing is asked of the database when no slot stands free. The file keeps its newest 3,000 lines;
the study bundle keeps the newest 600 as `fleet_stalls.moments` in `evidence/performance.json`, and `fleet_stalls.summary` names what held a transaction 5 s or more, who waited on
another, how often the scheduler was paused or a hold ran, and the deferrals. It reads in shadow: nothing claims or
schedules by it.

On 1111 two stretches stayed unexplained by that record (2026-12-20 07:19, 89 s, and 07:48, 479 s): every waiting seed claimable
by the size rule, no pause, no hold, no deferral, no busy backend, the slots' heartbeats saying they worked nothing, and all 16
filling at once at 07:56:56. So from 1112 a moment also carries **why each waiting seed was not taken**, fleet-wide, by the first
clause of the claim (`db/repo_jobs.claim_job`) it fails, in the claim's own order: `campaign_inactive`, `workers_target_zero`,
`candidate_terminal`, `next_attempt_future` (a memory backoff), `smaller_size_open` (`SMALLER_SIZES_ENDED`: a smaller size of the
law from its run-length floor still queued or running), else `claimable`. It is the compute report's own check
(`repo_campaigns.queued_simulation_claimability`) made general: with no campaign it reads every campaign, and the report,
which reads one campaign, now tells the last two apart (before 1112 its `claimable` held both). Beside it the fleet's mode
(`operations/modes.here`) and the campaigns the slots are offered (`worker_allocation(claimable=True)`), and in each slot's
heartbeat what it last tried (`tried`): the executor writes there whether it took a seed and how, or why it took nothing (the
scratch short, the N-push leaving no other campaign, no active campaign in the mode, no offer giving a seed with how many offers
and campaigns were tried, deferrals for memory with the size below which none was smaller), from `worker.claim_simulation_for_owner`'s
own exits. A read that fails is kept apart in the moment (`{"unread": ...}`) so the rest of the moment is still written.
`fleet_stalls.summary` counts the moments of each reason with the most seeds under it, what the idle slots last tried, and
the moments recorded before 1112 apart.

What the record named first (195's bundle of 2026-12-20 20:49, on 1115): in the three stretches that were not a restart,
every waiting seed was `claimable` by the clauses and every idle slot's last try was "no offer gave a seed (2 offers, 4
campaigns)". The claim offered the dex's campaign only up to the size the dex was open to (`dex_verifying_to`), which the
clauses' mirror does not read, and all the waiting seeds lay above it. So from 1116 a moment also carries that size
(`offered.dex_open_to`), and `fleet_stalls.claimable_only_above_the_dex_size` marks a moment whose every claimable seed
lies above it; the summary counts them by the size open (`claimable_only_above_the_dex_size`). With the size leading
instead of barring (1116, above), such a moment should hold no idle slot but for a restart.

## Retries (`observability/child_diagnostics.py`)

No count cap: the third failure with the same `error_class` stops the job. `REFUSED_COMPUTE_BUDGET`, which nothing
has written since 782, is still a bucket the reports count (`docs/roadmap/README.md`). `no_space_left` (exit 74) never counts: a simulation's claim goes back
unspent (`repo.finish_job(spent=False)`), retried after a minute, doubling to an hour (`no_space_deferral`); an
analysis's a minute later (`repo.fail_analysis_claim`). The interrupted classes
(`domain/model.INTERRUPTED_ATTEMPT_CLASSES`: a pause, a shutdown, a shed, a lane yield, a full filesystem, a share
taken back, a fenced lease and the like) stay out of the timing statistics and never count toward the three
(`same_reason_exhausted`); the storage's (`STORAGE_ATTEMPT_CLASSES`) do. Since 786 no job is `lost`: an expired lease
puts the seed back from its saved state, its attempt closed as `worker_vanished` (one of the interrupted classes),
after a wait that doubles each time to an hour (`Repo.reclaim_expired`, `domain/model.vanished_wait_seconds`), and
never charges the law. A fleet start closes every attempt never closed and queues again at once every seed the last
fleet still held (`scratch_repair._close_never_closed`); the fleet's stop gives its workers longer than they give their
simulations (`FLEET_STOP_GRACE_SECONDS`). A buy that makes no work is recorded with "decide again"
(`decider._no_work`, `decision_store.record_decision`).

**The console, on disk** (`observability/console_log.py`, the operator's): each service's output goes through a pipe
to a reader that copies it to the terminal and appends it to `var/log/supervisor.log` (`evidence_sources.TeeStdout`);
a failed write is counted, never raised. The services' own logs stay in the scratch (`GSD_RUNTIME_LOG_DIR`).

## The primitives as rows (schema 3, 947; `docs/agent/OVERHAUL.md`)

A folder made on 947 or later reads every primitive of the overhaul as a row. One new table: `seed_chains`, a row a
finished simulate job (its law, N, seed, replicate, sweeps multiplier, execution key and result), written in the
same transaction as the job's result (`repo_jobs.commit_job_result`, `chains`) from the compact evidence the worker's
child already makes (`artifact_store/retention.chain_summaries`: each chain's start, how it began, whether it ran
or ended at the cap, its termination, accepted moves, seconds, final and peak edges, largest degree, mean degree,
energy and work parts; no histogram, no ledger). The rest are views over what the fleet already writes, so they
read the same as the tables they come from by construction: `laws` (`candidate_specs`), `batches` (`campaigns`,
with their role), `batch_laws` (`campaign_candidates`), `chain_runs` (one row a chain of a finished seed),
`seeds` (a law at one N on one seed number under one execution key, with how many runs made it and in which
batches), `readings` (each start's probes of each seed: the chain from empty from a measurement's own fields, read
under each probe's own key since 965, `d_s.d_s`, `d_V.d_V_window`, `d_B.d_B`, `d_w.d_w`, where to 964 no dimension was read; every
other start from its `chain_probes`) and `rung_readings` (each start over a rung's seeds, from `rung_summaries`).
`operations/rows.py` reads them. The old tables stay written as they were, so every frozen reader reads what it
read; `tests/integration/slice_driver.py` (`check_the_rows`) holds the rows of a real run equal to the bundle's chain
table, its measurements and its rung summaries.

## The study's state as rows (950)

**The flag keeps the fleet's steering; the study's readings and records are rows.** The focus state is one dict in
code as before (`focus.load`, `focus.save`), and every page, bundle and dex reads it whole. Underneath, on a database
(`repo.save_study_state`, `repo.study_state`), each key of `focus.ROWS` (the readings: `dex_groups`, `dex_check`,
`regions`, `zones`, `register`, `names`, `universality`, `scouts`; the records: `done`, `events`, `seeded`,
`passed_over`, `zones_chosen`, `pushed`, `pushed_done`, `hits`, `region_of`, `own_kinds`, `class_pushes`, `depths`,
`lists`, `regions_let_go`) is a row of `study_state` (key, its JSON, its sha256, when written), and the flag
`study_focus` keeps the rest (the queue, the zone and push in hand, the contenders, the plan, the lean, the clocks)
with the keys held in rows named under `in_rows`. A save writes, in one transaction under one advisory lock, only the
rows whose digest changed, removes the rows of the keys the state no longer holds (and no other row), then the flag;
so two saves at once end as the last one whole, as one flag did, and a save no longer rewrites the whole state (1.7
MB in 185) when one key moved. A load reads the flag and the rows in one statement, and a flag naming a row the
database does not hold is said, never read as empty. A repo with no rows (the tests' doubles) keeps the whole state in
the flag as before. Views read the rows: `zones` (one row a zone the study searched: its batch, kind, stage, class,
role, central law, centre, the size it holds to) and `zone_edges` (one row an edge of a zone: its parameter, side,
bracket, the laws either side, whether it held), and from the newest dex the folder wrote (`dex.write_folder` keeps
its class block as the row `classes`), `classes`, `law_class` and `outcomes`. `operations/rows.py` reads them.

## The pages on the rows (951)

**A law's page reads its class first.** `law_place.reading` (`gsd-law-place-2`) carries `settled`: the law's class
as the class reader reads it (`classes/reader.py`: the eight settled words, the unsettled named, each start's sub-word,
scheme 916's class as its projection) and each start's anchor (`classes/outcomes.anchor_of` against the table in
force: the lattice it reads like, d1 to d4, or none). `candidate.html` says the class by its words first on the class
line, then the strip of the eight starts, then scheme 916's class as its projection, and the starts' outcomes beside
(`place-settled-name`, `place-outcomes`). **Each start over N beside its control**: `law_place.curves_of` reads the
law's `rung_readings` rows (947) in its campaign, each start's d_s, d_V, d_B and d_w with their standard errors at
each N, beside its own lattice untouched at the nearest size of the calibration table
(`observability/starts_reading.table_references`), the control; the page draws them folded under the class
(`startCurves`). **A law with no class says what it lacks** (1134, `law_place.unclassed_of`, `lacks_of`): C0, then each
start with no reading at N=4,096 or above, with the size it was lost at ("random, square, cubic and tesseract not at rest at N=64"), the
size it was read to, or "not run"; where all eight are read, that the size above has yet to read the same. One line says the
law's one score and why (`scoreLine`). **The Top page reads the classes** (`focus_route.classes_of`, the `classes` and `outcomes` rows of
the newest dex the folder wrote): each class by its words, its laws and zones, 916's classes it projects to, its
outcomes. Since 1012 its board is one row a class (`map.js`, `boardRows`): the class's central law, else its law that
reached the largest size, ranked by that size here, then in the dex; the zones no class holds are one row, not
classed; the Explorer stays a law by its hash in every campaign. **A study bundle carries the rows**
(`reporting/study_tables.row_tables`): `readings`, `rung_readings`,
`zones`, `zone_edges`, `classes`, `law_class` and `outcomes` as gzip NDJSON beside the tables it carried, each named
in `tables/README.json`, read as rows by pandas or duckdb with no nested JSON to undo.

## Each start kept with its rung, the dex's readings, and the starts beside a read-in (956)

**A rung summary keeps each start's numbers** (`observability/rung_starts.py`, contract `rung-starts-1`): beside the
chain from empty's numbers a summary has always held, `empty`, `given` (the first given start) and `more_given` (the
others by name), each quantity of `two_chains.QUANTITIES` its mean, standard error and seeds, read over the rung's
seeds exactly as the class reads them (`two_chains.chains_per_rung`, the best run of each seed). The analyzer writes
them into every summary it rebuilds (`services/analyzer/main._rebuild_candidate`, the campaign's given starts passed
in); a summary written before is filled once where the dex writer already reads a law's chains for its claims
(`dex_claims.probes_of_law`, `filled_starts`; `AnalysisStore.fill_rung_starts`): only a rung whose summary counts the
same seeds, by a compare and set on the row read, no event and no rebuild queued, so nothing it fills reaches a
decision. The view `rung_readings` (947) reads them, so the bundle's
`rung_readings` table holds rows (the law page's table of each start over N went at 1150). `two_chains.py` is frozen and is not edited; the module beside it reads it.

**The dex's readings carry each start** (`reporting/study_tables.rung_row`, `per_start`: start to quantity to
[mean, standard error] for d_s, d_V, d_B, d_w, mean degree, giant fraction and reach, and since 1091 the curvature
`kappa`, the energy, the triangles and the squares a node; a dex written before holds the first seven). The register's reading rows
(`register.reading_rows`) give a reading of the record this folder's numbers when it is the same reading
(`register.same_reading`: the same seeds, recorded on both, and every field the same but where it was made, its chain
count, and `per_start`), and nothing when its seeds were not recorded; a reading carrying its own keeps them, so a
dex read in passes them on. **Since 1102 each start's end is kept beside its cells** (`rung_starts.ends_of`, the field
`start_ends`, a shadow beside `per_start`, which is as it was): `at_cap` its seeds that ended at the mean-degree cap and of how many,
`moved` its accepted moves an edge (none for a refused start: its end is counted, never measured), `refused` why. A start whose every seed
ended at the cap had no cells, or cells at the cap that scheme 916 reads dark; `behaviours.shadow_words` reads it full. Nothing reads the
shadow to decide anything; 195's reader reports both (1106), and the words change only on the operator's word. **Since 1095 a size keeps its run too** (`observability/rung_run.py`, `rung-run-1`, the field
`over_run`): for each seed the sweeps from which each start stayed at rest, every check as the share of its descent the
start that fell most was still falling, and how the seed ended; and the seeds' median of the widest energy gap between
the start from empty and any other, at 37 points on log(1 + sweeps). It is written as `per_start` is (the analyzer at a
rebuild, `fill_rung_starts` under its own contract for sizes measured before), and an imported reading that lacks a
number takes it from the same reading made here, its own kept (`register.shared`, `lacks`). The law page's dex tab (`dex_law.of_law`, `gsd-dex-law-3`, `starts_to_n`; `candidate.html`,
`dexChart`, `dexStartTables`) draws a line a start, this folder solid and the dex dashed, at each size the reading
with the most seeds, the chain from empty from its own fields where no start is kept, to the deepest size the dex
holds. The Top page's links open it there (`?tab=dex`). **Since 1081 the page has no dex tab**: the dex's readings this
folder did not run are dotted lines among the chains over N, where its own are solid (`tcDexLines`, `tcAcross`), their
tables folded under the plots (`dexFold`, `#lawDex`); `?tab=dex` opens the chains with that fold open. A law never run
here keeps the dex's own view (`dexOnlyView`). **Since 1095 all sixteen plots draw from a dex**, the run's three too
(`tcDexRuns`), with no seed run here; the share of its start a chain keeps is read from its reach (`dex_law.kept_shares`).

**No law is named by a hash.** `register.hashed_only` is a law whose every code is a campaign and a hash (a law
whose origin campaign gave it no graph number); `dex.own_part` gives it the code this folder gave it where it ran it,
so the dex carries it on; `register.first_named` is the code a dex seeding a study names a law by, a zone name kept.

**The starts beside a read-in** (956 to 961) and **the one recompute** (957 to 961) were dropped at 962 (the
operator, 2026-12-05 12:17): the ladder and the ring added almost nothing to a class (960's notes), and the recompute
was never pressed. A start of the registry runs where a study's design names it, as any other start.

## The second size on the record's length (957)

**The second size reads the record's length** (`dex_groups.longer_first`, `recorded_chains`). Once a law's run at the
second size is whole, before its conditions there are read, `dex_check.longer_owed` on the record's chains (the dexes
read in) and this folder's chain runs at that size: where the record ran a seed both ran at a longer length, it is run
once more at it (`dex_check.buy_longer`, by "the second size"), the law's wait restarted, and its reading is the
longest run of each seed, as at the read-in (955). Each law is asked once (`held["longer"]`).

## The seed policy and the registry of starts (948)

**Tied or islands.** A campaign's `sampling_contract.seed_policy` names how a seed's chains run
(`scheduling/job_creation.seed_policy_of`). **Tied**, the default and every campaign before 948, is the path as it
was, the policy not even named in the job's execution so no execution key moves: the chains run one after another
in one job (to 1122; a job runs one start since 1123, so neither policy bears on a run any more), and when both twins reach the mean-degree cap, or the chain from empty ends for any other reason, the
chains after them are skipped (`engine/chains.run_chains`). **Islands** (`one_shot["seed_policy"] = "islands"`,
passed by `scaleflow/one_shot.run_one_shot` to the engine's `run_simulation(seed_policy=...)` and on to
`run_chains(islands=True)`): every chain runs to its own end under the same rules, the cap ending only the chain
that reaches it. What still ties them under islands: the work budget is counted over the seed's chains together and
the certificate decides the seed's sweeps multiplier for every chain at once (`docs/agent/OVERHAUL.md`). The random
streams are keyed by start as before, so a chain no coupling touched gives the same bits either way: on 60 of 185's
2,819 seeds to 1,024 whose lattice chains were skipped, run again in the sandbox, every seed tied is its record to
the bit, and as islands its two twins are the same and all 360 skipped chains run
(`graph_scale_dynamics/resources/readings/islands_effect_1.json`, its tool archived at 1131).

**The registry of starts** (`operations/start_registry.py`, `gsd-start-registry-1`): every start past the eight is
registered once, under a hash of its name, builder, degree and dimension, with what it is (dimension, degree, local
structure) and whether it is on by default: ring, ladder, honeycomb and diamond on; four four-cycles on for laws that
make a line; the Laves net and the random 3-regular graph registered and off. A campaign names one in
`sampling_contract.given_starts` as `{"name": "ladder", "family": "registry:ladder"}`; `job_creation.given_starts`
checks it can be built at the size and `one_shot.starts_of_the_chunk` builds it (`one_shot.edges_of_a_family`).
The diamond and the Laves net are built in a periodic box of cells as near a cube as the size allows, so they reach
every size of the ladder; a start whose every node is not at its degree is not built. A start switched on later
for laws already run is filled in by running their seeds again as islands with it on: no recorded chain moves.

## The class reader (`classes/`, 949, `gsd-classes-1`)

Read up from below, on reading B's answer (`docs/readings/class_reading_1_judged.md`). **A law's class is its eight
settled words** (`classes/reader.settled_words`): the word each start ends as where it is the same at the size read
and the size above, `unsettled` where it is not; scheme 916's class is its projection, so no class holds two of
916's (`reader.projection`). Each start's sub-word is how it got there (`did`: untouched, thinned, thickened,
rewired, breaking, in pieces; for the twins nothing, a graph, the wanted degree). **Beside the class, each start that
reads a dimension and holds has an outcome** (`classes/outcomes.py`): anchored at d1 to d4 where each probe it reads
lies within the instrument's margin of the table's ring, square, cubic or 4D lattice at the nearest size, the nearest
first; the rest grouped by complete linkage at the same margin, apart by word and by which probes read; order-free,
and named by what it is ("kept d2", "a line d1", "another unanchored xx- 3"). On the table's own known graphs from
4,096 (`graph_scale_dynamics/resources/readings/class_anchors_1_judged.json`, its criterion first) every lattice anchors at its dimension but 14 of
720 cells (12 of D4, one of A4, one honeycomb, unanchored, none at another dimension), and no random graph, tree,
fractal or hyperbolic graph anchors. **A dex is classed when it is written** (`dex.classes_now`): `classes.found`
(the outcomes and zone classes of `operations/universality.py`, as before, its names given once a pass so no two
outcomes share one, `names.outcome_name(..., taken_now)`) and `classes.read` (this reader) are recomputed from the
register's zones and the folder's table, never carried from an older step. Nothing acts on either: parking, the
zones' order and the push read scheme 916.

## The score read from every start (`observability/law_score.py`, gsd-law-score-9)

The board's and the law page's number, 0 to 100 (the operator, 2026-10-09: 100 only for a law that builds geometry
from empty and holds at 4 million N; 2026-11-11 05:07: every probe that settles adds to it; 2026-11-15 13:52: a reading
under 4,096 is pilot data, and converging earns extra points): 100 times who times depth times points over fifteen, the
best of every chain and size. **Readings**: from 4,096 only, and only where the chain's largest component holds 4,096
nodes or more and half the graph (`piece_holds`, `CONNECTED_AT_LEAST`, the decision engine's own floor, 848); a reading
is the fleet's, more than half of all its seeds read, and since 989 it exists only where every seed of it is
certified (`scaleflow/certified.py`: the run ended `completed` or `frozen`, or that chain was frozen at the seed's
last two checks); otherwise the start is refused at that size and nothing of it is read or counted. Since 1010
every failure of the certificate names its chain (`chains`); a start's own verdict is its own run's (1123), and in a record of before the
seed's last two checks as they name it (`certified.chain_alone`), and a bundle's chain row says which start held its seed back (`held_back`,
`held_by`, from 1017's records on, whose compact terminal keeps each failure's chains)
(`two_chains.side_of`, `refused_rung`; `docs/agent/CERTIFIED_READINGS.md`). **Since 1018, in the blind draw, each
start is read on its own verdict** (`Policy.blind_draw`): a seed is read as each start alone (`certified.read_alone`:
the seed's terminal and checks as that start sees them, `completed` or `frozen` where it is certified on its own),
the analyzer reads the rung's chain from empty so (`analyzer.read_as_the_draw_reads`) and every start's block beside
it (`rung_starts.of_measurements(..., alone=True)`), the decision store reads the chain from empty's state so, and
each other start's cell is built from its own seeds read alone with its own state (`every_chain.chain_cells`,
`own_state`). A start refused at N has no cell at N or above, takes no part in its law's decision there, and the law
climbs on its chain from empty, or, where its design sets `any_start_climbs` (1095) and empty is refused after its longer run,
on the first start at rest. Class work, the push and
the dex check read as before: a rung only where every seed is certified. **Scale** (848, `scale_at`,
`scale_kept`): a step from a to b settles only where the graph's reach grows as the dimension the probes read at b,
|ln(r_b / r_a) - ln(b / a) / d_b| within q ln(b / a) / d_b, half a hop at each end and two standard errors (q = 0.2,
twice the widest excess of the calibration table's lattices, in `score_margins.json`), and only where the chain's next
step does not break it; a probe read at both sizes still earns its 1. A strip or a tube settles only as the line it is
at the size read, and a tree of long paths settles at d 1.1 to 1.4, a known limit (a random tree's spectral dimension
is 4/3; `docs/readings/score_known_answers_5_judged.md`). **Points**: along a chain's
sizes from 4,096, each step the larger at least three times the smaller (4,096 to 16,384, then 65,536), each probe
earns 1 when it reads at both sizes of a step, 2 when it settles there (its relative step within its margin at the
larger size), 3 when it settles again at the next step; the Einstein relation (d_s within tau of 2 d_V / d_w and of
2 d_B / d_w) is the fifth item, 1 when it can be read at both sizes, 2 when it holds at both, 3 at three in a row: 15 at
most (`items_along`). **Who**: the twin starts count 1, a lattice start whose fate is anything but `holds` or
`unmoved` 0.6, one that kept its shape or whose fate was not read 0.3; a lattice start whose fate is `unmoved` (no
edge changed: the law froze and the start went on existing) is `frozen` and the law it leads scores 1, the lowest
score there is (841, contract `gsd-law-score-6`; the operator, 2026-11-21 19:54 and 20:02). A lattice chain `still` at
a size (856, `still_at`, the catalogue's rule: its mean degree within 5% of its lattice's, most seeds not at the cap,
the median over its seeds of its accepted moves an edge at most 0.05) scores 1 the same way, as
`still_lattice_criterion_1.json`, passed at 854, said it would. The moves come from each seed's move accounting
(`two_chains.accepted_moves_of`, the snapshot keeping only their sum as `accepted_moves`), summed per chain over the
final edges, the median over seeds in `moved`. A chain with no
moves read is never still, so every structure of the score's known answers reads as 8 read it. **Depth**: a seventh a size from 1,024 to
4,194,304. The margins by probe and size and tau are `resources/calibration/score_margins.json`, made by
`tools/score_known_answers.py --write` from the calibration seed's exact lattices and fractals (twice the widest
training step, on a grid) and judged on structures the table never measured, read by the final probes
(`docs/readings/score_known_answers_3_judged.md`, 817).
**Judged twice before it was put in force** (846; criteria `score_known_answers_criterion_4.json` and `_5.json`, each
committed before its structures were read): criterion 5 held everywhere but on trees of long paths, which the score
before it settled alike, and the operator put the rules in force at 848 (2026-11-23 15:45).
The score is read beside a decision, never in it, kept per campaign in a control flag (`observability/score_board.py`,
which a new contract rescans; since 857 it keeps every scanned law's catalogue kind beside it, scored or not, and the
landscape marks each point with its kind, group, batch and region for Home's filters, `landscape_worker.marked`, each
start's point as well as its law's since 859) and read by the landscape and `/api/structure`; `compact`
carries each part's items so the landscape can band a law by its twins alone or by every start.

The Top 100 (`landscape_worker.top_candidates_of`) ranks the laws by their score, then (since 860) the campaign's
number and the graph's, in one order the server and the page share (`services/api/law_order.law_rank`, the page's
`lawOrder`, filtered or not): every law the chain from empty read, and every law it did not that scores above zero.
Since 859 the places left empty are given to the laws that read nothing from empty and score 0, the deepest first, so
a campaign of fewer than a hundred laws lists every one (the standing controls' five, their two negatives last).

**The study now, one bar** (865, `resources/ui/app.js`, `renderStudyNow`): the overview's campaigns split by laws into
blind (design kind `blind`, or a study batch with no kind) and zoned (seeded, the focus's neighbours, seeds and depth,
a map), each side its share, laws, graphs (bought and done), scoring laws (`high_score.scoring`, from the campaign's
cached landscape), what runs, is queued and is left; the standing controls (`campaign-standing-controls`) a tick with
their verdict. A click reads every blind batch in the panels below; one batch alone is read by choosing it on the
Campaigns page (1008 took Home's filter panel out).

**How old Home's numbers may be** (`services/api/freshness.py`, 860). The overview is rebuilt in the API every refresh
period (`PAGE_SECONDS`, a quarter of a second) while a page follows it, as a snapshot on its shelf
(`services/api/snapshots.py`, 1036), and rests four times what its builds took: with 100 laws a snapshot comes every second or two, with
10,126 laws every three (15 s before the kept parts, "Four times a second", below); a
campaign whose overview shows nothing leased, running or queued, or that is paused, is due again only after 10
minutes, its landscape too, and is queued only while a rebuild's turn is free (`study_scope.busy`, 1037: study 192
had 366 campaigns); the study's view is merged once a change and answers with the campaigns it has, naming the
rest (`waiting_for`); the study's view answers with the oldest of its batches' snapshots, each
rebuilt alone, through the API's database slots. The answer carries the age (`source_age_ms`), shown in the FRESHNESS
tile, and the age past which the page shows the orange banner (`stale_after_ms`): twice one round of the refreshes by
their own measured build time (`build_ms` less `read_once_ms`), the refresh period, the page's poll (a second each at the least, `LOOK_SECONDS`) and the slowest rebuild times the
waves the batches need through the slots; never under three refresh periods nor over a minute. A rebuild waits 16 s
for a slot; a batch whose rebuild failed is named in the study's answer (`last_refresh_error`, `refresh_errors`;
while the view is still pending too, `study_scope.failures`, 1035), and a failure shows the banner whatever the age.

The landscape's bands (`services/api/landscape_worker.band_of_items`, since 784) are the score's: how many of the four
probes settled (2 points or more) on the part the law is read by, 1 to 4, and the 5th band, `einstein`, four settled
and the Einstein relation held at two sizes. `landscape_band` is the twins' (the chain from empty and the random start),
`landscape_band_with_lattices` every start's; the page's one toggle, "include lattice starts", chooses, and draws the
law at its scoring start's readings, whichever of the score's lattice names set it (changed, kept, frozen or still:
the landscape's `lattice_who`, read from the score's own list since 860). The stability blocks of the base rungs no
longer band a law.

## The catalogue of behaviours (`observability/catalogue.py`, gsd-catalogue-2)

Every kind of behaviour the survey has seen, kept as data in `resources/catalogue/catalogue.json` (850; the operator,
2026-11-24 10:22): for each kind, what it is, how a law is placed in it at a size, and how it scores. At a size each
chain reads its d (the median of its probes), its mean degree, its giant piece, its accepted moves per edge (the median
over its seeds) and whether most seeds ended at the degree cap; the law's kind there is the first that applies:
`grown` (any probe on the empty or random start steps within the score's margin at three sizes in a row from 4,096,
by its value alone; the operator, 2026-11-24 10:43), `small_world` (856: starts agree, and every agreeing chain read at
the size and a quarter of it reads at both a reach at most twice ln(N/2)/ln(k) + 0.63, a random graph's of its own mean
degree k, and a d that rises by a tenth: `rule.small_world`, its random reach read on the random start), `made` (two starts or more agree on d and mean degree within a
tenth, d at least 1.5), `ring` (the same below 1.5: told from made by the d they agree on, not the mean degree),
`empty`, `full`, `frozen` (a lattice chain at its own degree, within 5%, that accepted no move), `still` (the same
with at most 0.05 accepted moves an edge, some), `rewired` (at its own degree, moving more), `moved` (lattice chains
off their degree), `broken`, `apart`, `unread`. The stream and the tree of long paths are listed but read elsewhere. Nothing decides by it. `observability/law_kind.py` reads the same kinds from a law's rungs in a live folder, for the map. A new kind is
a new entry; a changed rule is a new criterion (`small_world_criterion_1.json`, committed at 856).

## The map of the best and the work groups (`operations/study_map.py`, `scheduling/work_groups.py`, 856)

A study's campaigns carry a group (`study_design.group`): in study 176, A the blind draw and B the map. **The
split**: the flag `work_groups` gives each group a share (A and B half each by default, `main.py workload --split`);
a worker claims from the group furthest below its share of the simulations running, among the groups with work
queued, and inside it as before (`in_shares`, then `allowed_campaigns`), so a group with nothing queued leaves its
slots to the others. **The system's CPUs**: the flag `system_cores` (btop's numbers); the worker and the analyzer pin
themselves to the other CPUs just before each child starts (`pin_to_work`), and the child inherits it; with none
named every CPU is the children's. **The map**: its state is the flag `study_map`. It begins from a list of
holders its design names, each with its points: the holder run again, each real parameter moved alone
a step up and down (`research/neighbourhood.alone`), and the midpoint of a line toward its partner, the nearest law of
the same terms whose kind at 4,096 differs and at least 0.001 away. At the end of every controller pass, at most once a
minute (`step`), a point decided is read for its kinds (`law_kind`), a line is halved on the side where the kind flips
until its halvings are spent, and a region whose points are all decided and whose lines are done is marked known:
its kind, the smallest of 1,024 and 4,096 at which every point of that kind already reads it, its boundaries and its
points' kinds. Every law's place on the map is read by `regions_of_laws` for the landscape's points (857). Free places
among the ten go to the best laws of the study by the score boards, above 1 and in no
region; a law of another campaign is not run again, its points are run in B. The bundle carries the state as
`map.json`.

## The focus (`operations/focus.py`, `resources/readings/focus_plan_1.json`, 861)

The study's best laws by the folder's score, one at a time, inside the study's own folder and beside its blind draw.
`main.py focus --study` makes three campaigns once, each of the study's own design, its laws chosen (a hand search
policy) and outside the let-through ledger and the gates' learning batches: **N**, each law's neighbours (rings of
1e-9 to 0.4, every parameter moved at once, `research/perturb.variants`) to 16,384; **S**, the law itself on twice the
design's seeds to 16,384, each seed read alone (`seed_kinds`) beside its own campaign's; **D**, the law in focus and the
study's best five to 262,144, its learning gates recording only. N and S are work group N, D group D, beside A, the
blind draw (an ungrouped campaign is A when the shares name A). What each holds now: since 893 D takes no law, the
N-push running depth in a campaign of its own (P); since 910 S runs the law on the design's seeds, and only a law the
focus took outside a zone, so a study whose focus takes zones only (186) leaves it empty; N holds the neighbours of
such a law and a zone's central law where the search moves it off the zone's centre (`zone_search._central`). The
Campaigns page says each campaign's part under its id and why one is empty (954, `app.js`, `campaignRoleHtml`). Its state is the flag `study_focus` and, from 950,
the rows of `study_state` ("The study's state as rows"). At the end of every
controller pass, at most once a minute (`step`): the rings' tallies at 16,384 against the law's kind, the law's
sensitivity (its seeds, its exact parameters, or robust), D's kinds against the law's own campaign's at each whole
size; then confirmed (two thirds of the ring of 0.1) or ended unconfirmed, rings outward to 0.8 or lines halved four
times toward each neighbour of another kind from 0.01 out, D reading another kind ending it invalidated; an ended law's
summary kept in `done`, and the next law by score begun, passing over one inside a mapped region or skipped. The bundle
carries the state as `focus.json`.

**The Map page** (862, `resources/ui/map.js`, `services/api/focus_route.py`): one line at its top says what the focus
does and why (`focus.doing_of`, 871), and the page reads itself every 4 s; `GET /api/focus` answers the focus's
state as read (one flag), the folder's studies and the work groups; `POST /api/focus`, behind the admin capability,
takes `do`: start (or start again after a stop), law (focus one now, by label or id), skip, back (put back), stop
(pause the three campaigns), settings (the next law's rings, confirming share, deep laws, widest ring and inside
share, checked by `focus.settled` and applied by `start_next`), split (the work groups' shares). **GG numbers**
(`operations/focus_regions.py`): a law is a point on one axis a term (its coupling, 0 where it lacks the term; a term
with a parameter an axis a value) and the dynamics' axes; a law mapped gives a region of itself and every neighbour or
line point that read its kind, its ranges each axis's least and greatest; it takes the next number unless a region of
the same kind overlaps it on every axis, which it then joins.

**A study seeded from bundles** (865, `operations/study_seed.py`): a design with `"focus": true` begins the focus at
its start, and a campaign of kind `seed` (hand policy, empty, its gates recording `starts_alike` and `nothing_read`)
outside the let-through ledger and the learning batches (`db/decision_store.OUTSIDE_THE_LEDGER`, `_study_place`). The
Map page's "seed from a bundle" (`do: seed`) reads a bundle's `study.json`, laws table and `focus.json` (a `.zip`
or a folder), refuses another science hash, puts every law the bundle scores into the seeded
campaign by its spec, and joins its GG regions to the focus's state (`seeded_from`, the holder recorded as mapped); a
region from a newer bundle of the same study widens the one it gave, a taken number from another study moves to the
next. The records are the state's `seeded`, on the page and in the bundle's `focus.json`.

**The seeds as a selection, and a seeded law on its bundle's score** (871). A seed record is one per bundle
(`study_seed.records` merges any written twice) and holds each scoring law's bundle score and code (`laws`), the laws
table's sha256 and whether it is ticked (`selected`). `focus.best` takes a ticked bundle's law on its bundle's score
(`origin`, `standing: bundle`) until the seeded campaign holds a decision on it at the plan's `read_n` or past
(`focus.read_here`), then on the folder's own score, and leaves out a law whose every bundle is unticked
(`study_seed.let_go`). A law in focus without its own kind at `read_n` waits for it before its neighbours are judged,
and `depth_of` compares only the sizes its own campaign read, or every size once it is decided. A seed is refused when
the bundle is ticked already, when a ticked bundle has the same laws table, or when it adds no law and no region.
Since 1070 nothing is ticked: `imports.settle`, called by the controller's dex pass and at a study's start, reads
the import folder by itself. It takes a file once its stamp (size and time) has stood one pass, lets go of a bundle
whose file left the folder after the folder saw it there (`import_seen`; `study_seed.release`: out of the focus's
lists and the depth seeker, the law in focus set aside, each region that names it alone in `sources` and that no law
mapped here joined moved to `regions_let_go`), takes again one put back (`study_seed.choose`, which brings its regions
back), lets go and reads again one replaced under its name by another laws table, says once a file it cannot read,
and reads every other new file (`dex.absorb`, dexes one at a time as before, study bundles beside them). A study
bundle's laws that scored nothing come in too (`laws_only`), and a dex this folder wrote is refused
(`study_seed.own_dex`). A let-go law stays in the seeded campaign with its readings, and since 1146 its waiting runs are cancelled and a running one stops within seconds (`study_seed._runs_off`); put back, they wait again.

**Since 967 no depth campaign is made.** What follows, to "A law pushed to the N limit", is how the depth campaign
worked from 873 to 966; of it today: the spec (the ladder open to 4,194,304, the memory share) is the push's own
campaign's (`push_ladder`, from `focus.campaign_specs`' entry D), `focus.depth_of` is a law's depth on more seeds
(read from the seeds campaign), `focus.push_step` is the push's step, and the state's keys `depth_now` (the law pushed
now), `depths` and `contenders` keep their names because bundles carry them. The renewal, the tidying, the memory
ceilings of `operations/depth_reach.py` and the depth list's hand order are gone (967's notes).

**The depth seeker's reach** (873). The focus's depth campaign climbs a ladder open to 4,194,304
(`focus_plan_1.json`'s `depth.beyond`; `focus.renew_depth` moves an older focus to a new depth campaign once, the old
paused). At each step `focus.depth_ceilings` asks `operations/depth_reach.py` to price each contender's next size from
its own peaks there (`peaks`, the attempts' `peak_rss_bytes` by size; `price`, the growth between its two largest
sizes as a power of N between 1 and 2, times 1.1) and to write the ones past `memory_hold.reach`'s `reach_bytes` into
the flag `memory_ceiling` (`decisions/memory_ceiling.py`, contract `gsd-memory-ceiling-1`), once a law. The decider
reads the entries for its campaign (`DecisionStore.memory_ceilings`), records the one it applies in the decision's
inputs, and `memory_ceiling.settle` turns a decision buying that size or past it into `stop memory_ceiling`
(`PARKING_RULES`, an operational gate, not salted); `decisions/replay.py` applies it from the inputs. A saved seed
(`artifact_store/resume_state.py`) writes every list of 4,096 or more whole numbers or pairs of them packed
(`packed`, `unpacked`: base64 of a 32- or 64-bit array inside the gzip JSON, marked `__gsd_packed__`); read back,
a pair is a tuple as the engine keeps it (901; 873 to 900 read it back as a list).

**One depth worker, and a step that cannot fail unseen** (881; the depth worker's own law retired at 893, when a law
goes deeper only on the push list, "A law pushed to the N limit" below). The depth campaign held one law at a time
(`focus.depth_next`; its `depth_line`, called by nothing since 893, removed at 912): the law in focus first, then the depth list in its order; the contenders are only
the laws it will take. The next enters once the decider ends the last (`study_map.decided`: done, stopped or parked),
recorded in the state's `depth_now` and `depth_done`; its one worker (`DEPTH_WORKERS`) runs one seed at a time, a
size's three seeds in turn (three is the fewest `scheduling/base_block.py` lets a campaign measure a size on). The
plan's `depth.memory_share` (0.5) is copied into the depth campaign's spec (`study_design.focus.memory_share`); its
room is that share of the host's total memory (`depth_reach.room_for`, `room_of_share`: reach the share, the rest kept
free), and `DecisionStore.memory_ceilings` prices the campaign's laws (`depth_reach.refresh`) before the decider reads
the flag, so the price is never a step behind. A renewal adopts a depth campaign of the focus that already fits the
plan (`depth_fits`: ladder top, seeds, share) before it makes one and saves at once; `tidy_depth` pauses every other
active depth campaign of the focus. `focus.step` runs `_step` and, on any exception, writes the flag
`study_focus_failed` (`since`, `last`, `times`, `error`, and since 927 `where`) before it raises; a step that passes
clears it into `study_focus_failed_before`, and `focus.reading` puts it first in the Map page's line.
`focus.verdict` reads a law's kind at `read_n` once its campaign has decided at `read_n` or past (`decided_past`),
not only once it has ended it; a law stopped with no size, as the engine stops one it refuses, reads
"stopped: invalid_spec" (`stopped_words`, 927: study 183's step failed there on every pass).

**The step, part by part** (927, `operations/focus_step.py`, `operations/step_parts.py`, contract
`gsd-step-parts-1`). `focus._step` is `focus_step.run`. Its parts are tried apart: each search aside
(`the search of <label>`), the search in focus, the ending of one, `choosing the next law`, `the start of <label>`,
and `what the pages read` (depths, lists, needs, waits, names, typical times). `step_parts.guarded` takes the
state as JSON before a part, and if the part raises it rolls an open transaction back, puts the state back as it
was, and notes under `state["parts_failing"][part]` when it first and last failed, how often, the error and the
last line of this tree the error went through (`place_of`); the next part runs (on study 183's state, 1.8 MB, a
snapshot takes 19 ms in the sandbox, five or so a step). `state["parts_failed"]` counts
every such failure for good, so a bundle shows one that came and went. A part that passes is cleared. The
database being away is not a part's failure and passes through to the controller. A zone that ends is saved at
once (`_checkpoint`), before the next is chosen. A search that fails on every step for the plan's `wait_hours` is
ended as unconfirmed with the reason (`_end_failing`); a zone or a law that cannot be started in three tries is
passed over (`dex_check.not_begun`, or `skipped` with its reason). **Since 1081 each law of the push is a part too**
(`push_ladder._stepped`, `the push of <label>`): until then one law's error in the push's ladder was the whole
step's, and on 2026-12-14 16:48 a KeyError there failed 193's every step, the fleet idle from the blind draw's last
law at 04:48 the next morning. A law whose push fails three times is ended as failed with the error (`_let_go`), the
next law leads, and the folder's own push leaves it standing; the operator's push asks for it again. **A size short of
the design's six** (`push_ladder.owed`) is owed the design's seeds it has not run there, its own and those kept in
another campaign counted, never the seeds it ran again and never a seventh for one that failed. Outside the parts (the
depth's renewal, the ranking, the contenders, `zone_first`) a failure is the whole step's, as before. The parts failing are also kept
in the flag `study_focus_parts_failing`, which the overview reads for the alert `FOCUS_STEP_FAILING`
(`lifecycle_recovery.focus_failing_alerts`, drawn above every other alert on Home); a bundle's `focus.json`
carries `failing`, `failed_before`, `parts_failing` and `parts_failed`.

**A law this folder cannot run, and the end of the zoning** (927). `dex_check.cannot_run` validates every law the
check holds as the engine would (`dsl.validate` on the dex campaign's budget and whitelist), once for a given set
of laws, into `state["cannot_run"]`. Such a law is left out by `dex_check.choose` and `searched`, by the focus's
free laws, and is placed by `zoning.of_laws` as `cannot run here`, a placed status: it does not hold `done` back
(on study 183 one such law, "not read", would have). With a dex read in, the focus takes zones only
(`dex_check.zones_only`): when no zone is taken and none stands aside, `_chosen` returns nothing and the focus's
list is empty; a plan's `search.after_zones: "score"` asks for the best free scoring law as before 927. Then
`modes.zone_work` is none and the push runs beside the blind draw.

**Every archive is a .zip** (1136, `infrastructure/archives.py`): bundles, dexes and builds, deflated, plain files only, the same bytes each
time from the same members. It is the one place that opens or writes one (`entries`, `read`, `write`, `unpack`, `stem`); what a file is, its
first bytes say, not its name. An older `.tar.zst` reads through the same functions where the host has the `zstd` program, and says what to do
where it has not. On dex 195 a zip is 0.7% larger than the `.tar.zst` it replaces, since the tables inside are compressed already.

**The dex** (882, `operations/dex.py`, contract `gsd-dex-1`; since 918 written as `gsd-dex-2`, "The register of
zones" below, and this form still read). The data a study hands to the next, with no report in
it: a `dex_<study>_<utc>.zip` holding `dex.json` (every law that scores, best first: its spec, whose fingerprint
is its id; every code it was known by; every reading of its score as `seen`, each with its source, study and science;
its `score` under the dex's own science, null where no part of that science read it; the sizes its chains reach; its
`verified` checks), `chains.ndjson.gz` (per law, size, seed and start: the moves, accepted moves, edges, largest degree
and work a run again on the same science must reproduce, with its seconds and peak memory) and `rungs.ndjson.gz`.
`read_part` reads a dex or an old study bundle alike (a bundle's scoring laws, and the earlier studies' laws its
`focus.json` records as seeded, with their codes and scores); `merge` joins parts by fingerprint, `ranked` orders
them by the score under the dex's science, then the best score anywhere; `top` is the first hundred that score.
A folder's dex (`of_folder`) is its own scoring laws from every campaign of the study, every seed record's laws, the
focus's regions and the chains of those laws from the blob store (`study_tables.chain_rows(..., laws=...)`), merged
with every ticked part still in `import/`; `verify` compares each of its chains with a recorded chain of the same
law, size, seed and start under the same science, and files the count that agree and differ under the law. The
controller's pass (`controller.dex_pass`) reads in any dex newly put into `import/` (`absorb`, through
`study_seed.seed`) and writes the folder's dex into `export/` when it changes (`keep`, the flag `dex_written`;
once an hour before 918); the Map
page's "write the dex now" (`do: dex`) writes one at once. `study_seed.read` takes a dex as a seed (`dex.seeding`):
its laws scored under the folder's science stand on that score until read here, as a bundle's do; a dex or bundle of
another science brings its laws alone (`laws_only` in the seed record), each run here from nothing, no score or region
carried, and is no longer refused.

**How each chain was run, and the zoning as a benchmark** (934, `operations/zone_bench.py`). Since 934 a folder's
dex holds `executions.ndjson.gz`: a row per way a run was made, keyed by the blake2b of its content
(`zone_bench.key_of`): the job's `execution` as the controller wrote it into `jobs.spec_json` (its one-shot policy
with its budget, given starts and work weights, its sweeps multiplier and proposal locality), its record points and
the engine's version. `own_part` reads them for the folder's laws (`zone_bench.executions_of`, paged by job id) and
each chain row names its run (`run`); `merge` unions them, and a chain held twice keeps the run of either; `document`
leaves them out of `dex.json`. With them a chain can be run again from the dex alone: `spec_of` takes a zone's laws,
a class's (its zones as the register finds them) or one law, and the runs the dex records of them, each with the
digest it must reproduce (`DIGEST`) and the seconds it took; `run_job` runs one through `scaleflow.run_one_shot` as
a worker runs a job, on the engine named (`engine_registry.simulate_of`), and reads it back through the folder's own
compaction (`compact_raw_envelope`, `study_tables.chain_work`), so a difference is the engine's, never the reader's.
For a dex written before 934, `rebuilt` makes a run's execution again from its study's design in the tree
(`campaign_spec_of`: the design's campaign by its number, the dex campaign laddered to its verify level), and the
reading checks the rebuild. Nothing here is read by the score, a gate or a decision.

**Past chains replayed onto a time grid** (1023, `research/replay_grid.py`, `gsd-replay-grid-1`). A run the dex
records is run again from its seed as the record ran it (`replay_job`, on a zone benchmark's spec: its one-shot
policy's given starts, mean-degree cap and seed policy, its record points, proposal locality and engine version) and
stopped on a grid of its own length (`grid`): a quarter, a half and three quarters of the law's declared sweeps, the
declared sweeps, then each doubling of them to the record's own length (the longest chain's moves over N,
`zone_bench.recorded_length`), each stop resumed from the last one's checkpoint, which every engine resumes to the
bit. At each stop every chain still running is measured by every registered probe group
(`probe_groups.current_fingerprints`: the geometry and each appended group of `probes/`), each reading filed under its
group's fingerprint with the processor seconds the group took on that chain (`stop_record`), and the seconds summed
per group over the runs (`priced`). The replay's end is compared with the record by the zone benchmark's digest
(`zone_bench.apart_of`, the one comparison `run_job` and `branch_job` read too): a replay that ends where the record
ended ran the record's own chains, so what was measured on the way is what the record passed through. A record that
ended inside a chunk has no whole length and is counted apart (`cut`), not replayed; a chain cut at its own room
(1017) is replayed without its room and reads apart. Nothing here is read by the score, a gate or a decision: it is
the recording along the run made general, for any group a criterion may later name, at the price the replay says.

**A first seed** (935). A design may name the first seed its chains run from (`ladder.first_seed`, 0 when absent).
`study_design.campaign_spec` writes it into every campaign the design makes but the dex's (`first_seed_of`: the
dex's campaign verifies the record on the record's own seeds), as `study_design.first_seed`, and
`decision_store.enqueue_seeds` numbers a rung's seeds from it (`job_creation.seeds_of`); the decision engine counts
seeds and never numbers them, so nothing frozen moves. When the edges' campaign runs on other seeds, the dex's sample
of one reading a zone is bought in a campaign of its own on the record's seeds (`zone_search.verify_campaign`, the
focus's campaign `V`, made from the edges' spec without the first seed; `register.bought_again`), and a zone's centre
read at 4,096 is not compared with the record's print (`zone_search.on_the_record_s_seeds`).

**A dex verified first, then the first zone** (887, `operations/dex_check.py`, `operations/zone_choice.py`). A study
whose design carries a `dex` entry with `verified_first` (178) makes no seeded campaign in advance: the first dex or
bundle read in makes the dex campaign (`study_design.dex_campaign`, kind `seed`, so the Dex step of the fleet's order;
its index one past the batches, `study_design.entry_of`). Its focus (`dex_first`, set by `focus.begin` from the
design) takes no law (and, before 893, gave the depth worker none) while a dex is read again (`dex_check.waiting`: a dex in the map
and no zone chosen). Since 918 which laws run at all is decided when the dex is read in ("How a dex read in is
taken" below); what follows is the path of a law that runs. The controller's dex pass runs `dex_check.keep` once a minute: each law the dex campaign has
decided (`study_map.decided`) is checked chain by chain against the dex in `import/` (`dex.verify`, like for like:
law, size, seed, start, start graph and length; `dex_check.judged`) and filed in the state's `dex_check` as
confirmed (some chains agree, none differs), denied (one differs, its first difference kept) or unmatched (nothing to
compare: another length, or another science). Once every law of the dex campaign has its verdict, `zone_choice.first`
chooses the first zone from the confirmed laws, the dex's standing controls never: grouped by signature
(`neighbourhood.signature`: the term set and its parameters, the dynamics), each group's centre the law with the most
others within the focus's confirm radius, then the smallest mean distance. Since 903 each centre is read on paper
first (`research/degree_screen.screen` at N=4,096, below) and the groups are ranked by it (`degree_screen.RANKS`):
shaped, loose or with no degree term first, then set by degree, then on a tie; within a rank the group with the most
laws within the radius of its centre, then the larger group, then the smaller mean distance. A group whose centre is
forced on paper is never chosen: it is filed under `paper` with its degree edges, written down and not run; one law
alone is a zone. Before any group, `dex_check.known_first` chooses each label of `zone_choice.KNOWN_FIRST` (P1, the
lattice control, of `standing_controls`) not yet zoned: its spec put into the focus's seeds campaign (S), the zone's
`campaign`, so it runs under the study's own design, and its steps checked against its own terms and budget
(`zone_search.step_problem`: the study's budget or the centre's complexity, whichever is larger, the whitelist with
the centre's own terms, the blind sampler's coefficient bound only where the centre keeps it). With no group left
none is chosen, and the focus goes on as before.

**The paper screen** (903, `research/degree_screen.py`, contract `gsd-paper-screen-1`). A law's terms that read each
node's degree alone (`degree_anchor` (d-k)^2, `degree_anchor_abs` |d-k|, `degree_square_sum`, `degree_cube_sum`,
`degree_fourth_sum`, `edge_count` d/2 and `wedge_count` d(d-1)/2 a node, each with its coefficient at N) give a
regular graph of degree d an energy a node; the degree they give every node is its smallest over d from 0 to 64, and
the gap the next degree's excess. The triangle and square terms (`triangle_count`, `triangle_edge_overlap`,
`square_count`, `square_edge_overlap`, `induced_square_count`, `ollivier_curvature`) weigh the sum of their
coefficients' sizes against that gap (`shape_against_degree`). The verdict: on a tie where two degrees are equal;
loose where a finite beta times the gap is below 1; shaped where the triangles and squares weigh at least
`SHAPE_COMPETES` (0.1) of the gap; else forced where the degree is 0 (empty), 1 (pairs), 2 (rings: a graph of degree 2
everywhere is a set of cycles, d = 1 whatever else) or past the campaign's cap (16), and set by degree otherwise. For
forced and set by degree laws each degree term's edges are solved exactly: the factor on its coefficient down and up
to which the degree holds, and which degree takes over. It is a filter, not a verdict on the law's structure: it reads
energies, not the dynamics (zone 1's centre is shaped on paper and its lattice starts are frozen at zero temperature).
At zero temperature only the ratios of the couplings count, and the screen reads the same when they all scale. The law
page said it until 217. The choice is filed as `zone_chosen` with its line (`why`) and the first
groups; the focus's next step takes its centre into focus (`chosen_by` zone, `focus.zone_entry`; before 893 the
depth worker began with it, since 893 its central law is pushed once its zone is mapped). A dex let go while it is read again ends the wait. The Map page's Seeds panel lists the dex's laws as
they read again and the zone with its line (`focus.reading`'s `dex_check`); `tools/dex.py zones` reads the rule on a
dex on a disk.

**A dex read again: its level, law by law, from the start** (888). The import folder ships in the tree
(`import/README.md`), and the controller makes it at its start and the study's start too (`study.make_import_folder`); a dex in it when a study starts is read in
by the start (`study.read_in_at_start`), before the fleet's first pass. The dex campaign's ladder stops at its level
(`study_design.verify_level`, `ladder_to`): the ladder's base, N=4,096, unless the design's `dex` entry or the dex's
own `verify_to` (`tools/dex.py make --verify-to`, carried through `dex.merge`) asks for more, never past the design's
top; the level is filed as `study_design.verify_to`. `dex_check.read_to_level` judges a law once every seed has run at
every size to the level, or once it is decided, so a campaign made before 888 with a deeper ladder is judged at 4,096
too. **Since 955 a law runs the record's longer chain before it is judged** (`dex_check.longer_owed`,
`buy_longer`): at each size to the level where the dex in `import/` holds the law's chains at a longer length
(`sweeps_multiplier`) than the dex campaign ran, on seeds the campaign ran, the law (decided `ladder_complete`, or still
running) is taken up again through the store (`set_law_state(done_ok=True)`, `EXTENDING`, rule `longer_chain`) and
that rung bought once more at the record's length on those seeds, through the store's own longer chain
(`DecisionStore.enqueue_seeds(longer_to=)`, stage `longer`, at the engine's price for the law's rung,
`engine.longer_chain_scale` on `DecisionStore.rung_of`, since 1009); the state's `dex_check.longer` keeps what was bought, and the law is judged once those
seeds have run, on both lengths, its reading taking each seed's longest run (`select_best_runs`). Before 955 the dex
campaign's last rung closed a law before the engine's longer-chain rule was reached, and 186 read 107 of 185's laws on
shorter chains than 185 had. In a study that verifies its dex first its laws are read in term set by term set, the largest first
(`study_seed.reading_order`), and the Dex step of the fleet's order claims `by_law` (`work_groups.claim_bounds`):
`ORDER BY` the job's rank, the law's admission, its size, first with `max_n` the level (4,096), then without, so every
law reads to 4,096 before any law goes deeper. "Working now" groups the runs under way by law (`zone_live.law_rows`):
its runs done of those planned (seeds times sizes, to the level for a Dex law), what runs now, and its progress; its
count line names each run's part: confirming, classing, scouting, pushing (the push and a depth campaign), the
standing controls (`zone_live.CONTROLS`, taken in by name though they belong to no study), and other campaigns only
when one runs (962). The
folder's dex is written every hour, and between the hours when `dex.news` finds what the last one lacks (a law scoring
here not in it, a zone mapped since, more of the dex verified here), looked at once a minute and never two within ten
minutes; the `dex_written` flag keeps why, and the ids of the laws it held.

**The fleet's three modes** (893, `operations/modes.py`, the flag `fleet_mode`; 903, contract `gsd-fleet-mode-2`).
The fleet is always in exactly one mode: **the N-push** while the Top page's push list holds a law, and since 903 the
zone search, or with no zone at work the blind ladder, beside it (`beside`); else **the zone search** while a zone has
work (`modes.zone_work`: the dex read in being checked, a law in focus not ended, a zone chosen and not yet taken),
else **the blind ladder** with its gates. `modes.compute` names the mode, why, and the campaigns it runs: for the
N-push the push campaign first (`modes.push_campaign`) and the campaigns of the mode beside it after it; a worker
claims the pushed law's seeds first (`worker.claim_depth_for_owner`) and only then a run of the campaigns beside it,
the push campaign itself left out there, its seeds kept in the push's own order, and a pushed seed that memory does
not admit yet holds its memory (`memory_hold`) against the runs beside it; the focus's parts N, S and E and the Dex campaign for the zone search; every
other active campaign (the blind batches, the standing controls) for the blind ladder (`modes.kind_of`, by each
campaign's design). `modes.keep` writes the flag at every focus step, every ladder tick and every change of the push
list, keeping `since` while the mode holds. Every claim keeps to it: a run is claimed only from the mode's campaigns
(`worker.claim_simulation_for_owner`, `worker.in_mode`), a probe likewise (`analyzer.claim_analysis_for_owner`,
`repo.claim_analysis_job(campaigns=)`), and a run under way of another mode is stopped within two seconds, its seed
saved, and given back to the queue (`lane_yield.mode_yield_reason`, class `preempted_fleet_mode`), to go on when its
mode comes back. Within a mode the fleet's order (`work_groups.ordered`) still decides which campaign's run goes first,
and the executor's split of its slots between runs and probes reads the mode's own work (896,
`repo.mode_campaigns`: `simulation_work_counts` and `analysis_backlog_tiers` take the mode's campaigns, so a waiting
mode's queue does not take the probes' slots; in the N-push the push's tier is first, so the split follows its own
runs and probes, `allocation.first_work`). Beside the split, every slot not given to probes first takes what was asked for (`executor._takes_what_is_asked`, 1122): a seed pressed for in any
campaign, then a film; so a slot the mode leaves resting is never idle while either waits (on 195's folder on 2026-12-21 three pressed seeds and two films
waited with all 16 slots idle; 1120 counted them into the split, which 1122 no longer needs). Since 903 a run under way of the zone search goes on when a law is pushed,
and the zone's look-ahead runs beside the push too (`modes.zone_beside`).
**Since 998 (contract `gsd-fleet-mode-3`) a mode leads and no longer bars the blind ladder.** In the zone search, and
in the N-push with the zone beside it, the mode's campaigns are the zone's (its `first`, `modes.first_campaigns`) and
then every blind one: the work groups' own order puts the zone's runs and probes first and the blind draw after
(nothing new in the claim: `offers` already ranked the zone tier first, only the mode's filter had left the blind
campaigns out), the analyzer claims the zone's probes before the rest, and where a run of the zone has waited three
seconds with no worker free the newest running blind run gives its slot, its seed saved (`pressed.makes_room`,
the press's rule made general: a press takes from any run but the push's first law, a zone's run from the blind draw
alone; `room_reason` says which, `YIELD_REASON` or `MODE_YIELD_REASON`). 188 stopped on the rule before: a law in
focus, its zone with nothing it could run (its last neighbour left live with no work, the engine blind to a refused
rung above 4,096), held the fleet in the zone search and barred 337 queued blind runs; 180 and 183 had met the same
bar. The focus's own words (`focus.waits_words`) now take `modes.zone_work` as their judge, so the page and the mode
cannot disagree, and say what the law in focus waits on.
**Since 1065 a run is owed a slot only where a freed worker would take it first** (`pressed.waiting`): its campaign
active and with workers, its law not in an end state, its next attempt due, and a zone's run not set behind
(`focus._behind` raises a left law's runs by `work_groups.BEHIND`, and a claim takes those only after the blind draw).
192 gave 42,326 blind slots back in eight hours, a median 2.8 s after each began, the freed worker taking the blind
draw again each time (1065's notes).
**Since 1151 what the operator starts goes before all else, the newest first** (`pressed.order`, `PressTimes`; the operator, 2026-12-24 18:07 and 19:19): a press, a law they push, a file they put into `import/`. With no worker free, what they did not start gives its slot first, then the oldest of what they did; each is saved and goes on later, and
none gives way to a run started before it. The runs of one press take turns of fifteen minutes (`pressed.TURN_SECONDS`; `GSD_PRESS_TURN_SECONDS`): one that has had its place that long gives it to one that has not had a turn, or whose last one is longest ago. The runs that look for how far a file's law can go count as that file's (`law_edges.mother_of`) and go before its other runs.
**One run can be paused, gone on with or ended by hand** (`operations/held_runs.py`; "stop", "start" and "put to the front" on its page, "× end all" on its law's), and a paused one stays paused over a stop. **A run ended by hand stays ended until a press asks for it** (217): what the study queues by itself (the decider, the push's ladder, a run taken on to its end) leaves it as it is
(`requeue_cancelled_job`, `by`), where before, a law whose runs were all ended had them queued again at the decider's next pass. The law then rests at that size and its page says what it waits for (`held_runs.waits_said`); a push says so on its line. "+" and "+ all" take a seed that waits first, then one ended by hand, which goes on from what
was saved of it (`push.ended_seeds`), and only then a new one. The search for a law's edges asks for other seeds in place of ended ones, as before. Where the paragraphs below say otherwise of a press or a push, this stands.
**The blob** (1151, `operations/blob.py`): at every stop of the fleet and every pause, `export/blob_<study>_<time>.zip` holds the unfinished runs, each with who asked for it and the state it goes on from. Put into another folder's `import/`, each goes on from its very move and ends as the run never moved; a state no engine there can take up is said by name and its run
begins again. The dex says what is known of the laws, the log how the fleet worked, the blob what is unfinished. How far a law can go is not in it: the search begins again there, and counts the blob's runs.
**Since 1068 the operator's push makes room as a press does** (`pressed.pushed_waiting`, `modes.pressed_push`,
`gsd-pressed-3`, `gsd-fleet-mode-4`; the operator, 2026-12-12 10:24). **Since 1081 a central law's reading keeps its
slot against the mode** (`pressed.one_unit`: a job asked by `central_work.BY`): its replay is one unit of work that
starts over when it is cut, so the mode's yield leaves it running, and a press takes its slot last. While the law first on the push list is one the
operator pushed (its list entry `by` the operator), the mode carries `pressed`: the law and how many of its seeds fit
at once (`at_once`, kept on the push's `depth_now` when its ladder queues a rung, the plan's count by memory, three at
most). Its queued seeds in the push's campaign, three seconds old and as many as fit beside its running ones, are
asked for in `makes_room` beside the presses: the newest run of what the operator did not start gives its slot up first, its seed saved, the
zone's and the dex's work included, and the freed worker's claim takes the push's seed first
(`claim_depth_for_owner`). A push the folder made (a scout, a zone's central law, a class's) still waits for a free
worker. A seed the push counts from another campaign (a twin, `kept_runs`) is claimed first but makes no room. **And a
law the push ended is reopened when it is pushed again** (`push_ladder._held`, `ended_by_the_push`): the push writes
its law done or stopped in its own campaign when it ends (`_end`), and a worker takes no seed of a law in an end state
there (`runnable_candidate_sql`); pushed again, by the operator or by a surprise one size deeper, the law stayed so
until 1068, and its new seeds stood queued with no worker allowed to take them. Only a state the push itself wrote is
undone (its reason begins `decision engine: the push:`), through `DecisionStore.set_law_state` (`stopped_ok`). More seeds pressed at a size the push ran go to the push's
campaign (`push.ran_in`, `press_campaign`), never refused for the law's home.
**The fleet's order, said once and read from its runs** (1005, `observability/fleet_order.py`, `gsd-fleet-order-2`
since 1068; the operator, 2026-12-07 16:57). `fleet_order.SAID` and `ORDER` say it first to last: a press of the
operator's and, since 1068, the seeds of a law the operator pushed while it leads the list, the push's first law, class work (the dex read again, the zones searched, the law in focus and its seeds, a hand-fed law),
the blind draw on what the rest leaves free; the rules are 998's (`pressed.makes_room`, `modes`), not new. Every bundle
carries every simulation's attempts (`tables/runs.ndjson.gz`, `rows.runs`: the job's campaign, law, size, seed, who
asked and when, and each attempt's start, end, wall and processor seconds and `error_class`), and the order is read
from them: a run's part (`part_of`: a press by its `requested_by`, else its campaign's kind, the push by its focus part
P), the core-seconds each part held over an hour (`reading`), the runs that gave their slot up by their class
(`GAVE`: the fleet's mode or a press, a lane, the worker cap, the memory floor) and their wall seconds, the most the
preemption lost since each saves its seed when it yields, the runs stopped by a pause (`STOPPED`), and the minutes with
a run queued and none running (`idle_minutes`, from each job's queue and run intervals), hour by hour (`by_hour`).
Since 1006 an idle minute is a whole minute in one stretch with a run queued and none running (`idle_spans`, a sweep
over the queue and run intervals), and `idle_seconds` adds up every such stretch: 1005 read one instant a minute, which
with runs of a few seconds landed in the second a worker takes to lease its next run. Where a bundle holds no runs
table (998's and before), `quiet_stretches` reads its seeds' end times (each chain row's `recorded_utc`): the longest
stretch with no seed ending and how many reach five minutes (1007).

**A study is a number** (1007). A design's id is digits (`study_design.study_order` refuses any other,
`designed_studies` lists only numbered designs, `design_for` finds none for another id) and a folder is refused a
`--study` that is not one (`operations/study.py`); a folder started with no design keeps the record's own kinds
(default, spec). The heal of dex 187, written as 187h at 1002, was study 191 until 1026, which made 191 the merge
(the heal's design never started).
In the zone search the slots its work leaves free (`zone_search.free_runs`: the worker count less the mode's queued and
running runs) run its lines ahead (`zone_search._look_ahead`, `ahead`): while a line's step is read, the two points it
may need next are made (marked `ahead`), three runs a point, and the line reads the one it comes to without a new law
(`_put`, `_take`; its last step out counted by the steps read).
While a dex is checked its laws run first to the level it is verified at (`dex_check.keep` keeps
`dex_verifying_to`, `work_groups.verifying`); since 908 the bound is lifted once every chain is compared, for the
claims below. From 1116 the level leads and never bars: a slot that finds nothing at or below it, and nothing in any
listed campaign, takes the dex's smallest size above it (`work_groups.above_the_open_size`, the claim's order
`smallest_first`, offered by `worker.offers` before the blind draw from 1145, last of all until then).

**Every claim says where it can be read again** (908, 909, `operations/dex_claims.py`, `gsd-dex-claims-3`). A law's score
is a claim about the sizes it was read at, and the score's first pair is 4,096 and 16,384 (`law_score.pairs`), so a dex
read to 4,096 can confirm every chain and reproduce no score. `dex.merge` gives every law its `claim`
(`dex_claims.claim_of`): `n`, the smallest size a score above zero was recorded at under the dex's science, the
`scores` recorded there, the `deepest`, and `probes_from`, each probe's first size and start (`probes_from` on
`two_chains.chains_per_rung`, read from the folder's own measurements by `dex.own_part`, the smallest carried through
every merge); each zone its `verify_to`, the larger of its `held_to` and its centre's claim. The record stays; 908's
pass that read every score again in a campaign of its claim's size is removed at 909 (the operator, 2026-11-28 19:48:
zones first, a law pushed in N only to confirm a zone).

**The dex's recorded scores, shown** (911, `dex_check.scores_of`, `note_scores`, `scores_recorded`; the flag
`dex_scores`). A score's first point needs a reading at two sizes from 4,096, so a folder that reads a dex to 4,096
scores none of it. The controller's dex pass keeps in `dex_scores` every law a dex read in records a score for, from
the focus's seeded records (so from the reading in, before any run), with the check's verdict and the size read to as
they come; the landscape's build reads it (`landscape_worker`, a watched flag of `landscape_inputs`,
`gsd-landscape-inputs-4`), gives each row its `recorded`, and ranks by a score read here, then the recorded one
(`law_order.law_rank`, `top_candidates_of`). The card shows it as the dex's, ticked once confirmed. The dex's laws
are put in to be run again by recorded score, best first (`study_seed.reading_order`; 887 to 910 took the largest
term set first: in study 180 the two laws of 38 were laws 168 and 169 of 231). The Dex page's order line says a blind
draw next in line is held while the fleet is in the zone search (`zone_live.order`, from `modes.here`).

**A law's fingerprint, and the dex consolidated** (909, 910; `observability/fingerprint.py`, `gsd-fingerprint-2`;
`operations/dex_groups.py`, `gsd-dex-groups-2`). A law's fingerprint is what its chart shows over its three highest
sizes, to N=4,096 for the dex (`fingerprint.of_chains(chains, at_n)` on `two_chains.chains_per_rung`; `POINTS` 3): for
each of its eight starts how its chain ended at the top size (`state_of`: `cap` where most seeds ended at the cap,
`empty` under a mean degree of 0.05, `unmoved` a lattice start with no accepted move, else `moved`), its mean degree,
and for each of the four probes its trend (`trend_of`; a reading is one most seeds gave, `law_score.reading`):
`steady` where every step between the three sizes is within the probe's margin, `rising` or `falling` where they
move one way, `turning` where they disagree, each named only where all three sizes read; `appears` where it reads at
the top on fewer; `lost` where it read below and not at the top; `none`. Beside the trend: the level at the top
(`at`), the three `values`, how many read (`points`) and, where steady, `since`, the lowest size of the whole ladder
from which no step has moved (`steady_from`). 909 read the levels at 4,096 alone and left the random start out; the
operator, 2026-11-28 21:37: a trend over three confirmed points, each start its own identity. Two laws are alike
(`fingerprint.alike`) when they were read to the same size and, on every start both have, the chain ended in the same
state, each probe keeps the same trend and, where it reads, a level within the probe's margin (`tolerance`: the
score's margin at its first level, the widest step the table's exact lattices take from 4,096: d_s 6%, d_V 15%, d_B
8%, d_w 5%). The end state is kept beside the probes because a probe that reads nothing says so for three reasons
(empty, at the cap, a graph it refused) that are not one behaviour.
`fingerprint.consolidated` gathers alike laws by single linkage: within one term set (`neighbourhood.signature`) a
**candidate zone**, over all term sets a **class**. The controller's dex pass (`dex_groups.keep`, once a minute,
after `dex_check.keep`) gives every law the check has confirmed or left unmatched its fingerprint from the dex
campaign's own measurements (`print_of`; kept in the flag `dex_prints`, a law read once), groups again when a law is
added, and keeps the grouping in the focus's `dex_groups` (the three `sizes`; each zone's laws, codes, terms, class,
the dex's best score, and its first law's fingerprint as a strip for the page, a cell a trend and a level); a law
stopped by a rule below 4,096 has no fingerprint and is listed `unread`; where the dex read in carries a law's
fingerprint under the same contract (`recorded`), the two are compared cell by cell (`fingerprint.differs`) and
listed under `differs`. No run is made for any of it. `dex.own_part` writes each law's fingerprint into the dex, so a
folder reading that dex in can group before it runs and compare after. `dex_groups.reading` adds where each candidate
zone stands (`searched` when a zone mapped in this study has its centre among its laws, `searching` when the law in
focus is one of them); `dex_groups.zone_of` gives each law its candidate zone, which the zone choice reads (below);
`dex_groups.sync` is the Dex page's sync: the check (laws compared, hours spent, each size's seeds done, running,
queued and time left) and the grouping. On study 179's bundle of 2026-11-28 20:22Z: 230 laws, 113 candidate zones
(51, 28, 11, 8, 7, then 4 and fewer; 98 of one law), 92 classes; of the 1,286 readings at 4,096, 433 have three sizes
behind them, 690 two and 163 one (910's notes). **Drawn by size too** (911; the operator,
2026-11-28 23:03): a fingerprint also keeps, judging nothing, its `ladder` (the four highest sizes, `LADDER_SHOWN`) and
for each start `lit`, how many of the four probes read at each of them, and `readout`: the middle of d_s, d_V and d_B
at the top (`SPACE_PROBES`; d_w is the walk's own exponent, 2 on any ordinary space, and is left out), its `step`
(`quarter`: a whole number within 0.25 of it, else the two it lies between) or, where the three are more than a
quarter apart, `apart` and no step. `dex_groups.bar` carries them to the page beside `strip`; a zone searched says
its `central` law and how many of its laws read `alike` to its centre (`standing`). 

**The condition of every start, a law's class, and parking** (913, `observability/conditions.py`,
`gsd-conditions-1`; `operations/dex_groups.py`, `gsd-dex-groups-3`). The fingerprint above says what each probe read
and how it trended; it does not say what the law did to the start, and by it 99 of study 181's 112 candidate zones
were a single law, most of them a lattice left as it was. A condition is read per start and size from the chain's own
numbers, with no run: **what was done** to it (a lattice start: `untouched`, no accepted move on any seed; `thinned`,
`thickened` or `rewired`, its mean degree below, above or within the catalogue's 5% of the lattice's; `breaking` or
`in pieces`, its giant piece under 0.9 or under half; `emptied`; `full`, at the cap on half its seeds; the empty and
random starts: `nothing`, `a graph`, `a graph at the wanted degree` of the paper screen, `in pieces`, `full`);
**what it reads** (`its own`: every one of d_s, d_V and d_B it reads is within a quarter of what the calibration
table reads on the untouched lattice at that size, `starts_reading.table_references`, the lattice's whole dimension
standing in below 1,024; `a line`: their middle at most 1.5; `another`; `nothing`; d_w, the walk's own exponent, is
never in it); three **flags** that judge nothing (`apart`: d_s and d_V more than a half apart; `rising`: the middle
up by more than a quarter over the last size; `early`: untouched at 1,024); and from those the one word that is
judged, the start's **state**: `full`, `empty`, `kept` (a lattice untouched or reading its own), `a line`,
`another`, `dark`. Two laws are alike when every start read on both is in the same state (`alike`, `differing`).
A law's **class** is what its states add up to and of which lattices (`role`, `class_of`, `class_name`): it reads
above a line from empty or random; it changes a lattice, which then reads another dimension ("changes tesseract,
keeps bcc"); it turns a lattice into a line; it makes a line from empty or random; it keeps a lattice; or no start
reads. `consolidated` makes the dex's candidate zones, one class inside one term set, in the order they are
searched: the first role first, the changers from sound to those whose probes are apart to those breaking, then by
size and recorded score. **Parking**: a class that keeps a lattice, or of which no start reads, is parked whole; of
a class of lines the first zone is offered and the rest parked under it. A parked zone is not drawn among the zones
offered, its laws are left out of the choice (`dex_check.choose`), no search takes one as its centre and so no
central law of one joins the push list; the ring method takes no law the dex's zones hold (`focus._chosen`). Parking
is a label in the focus state (`dex_groups.parked`), read again from the check's own readings whenever the dex is
grouped, and deletes nothing. `dex_groups.group` classes the dex inside the check's own pass before the first zone is
chosen, and `dex_groups.keep` every minute for the page; each law's conditions are kept under the flag
`dex_conditions` and written into the dex beside its fingerprint.

**One reading of a law at a size** (961, `dex_groups.ONE_READING`). A campaign reads a law at a size from the seeds
it ran there, each seed from its longest run among the campaigns of the same study and the very same starts
(`dex_groups.alike`, kept a minute), its own run on a tie: `dex_groups.rows_of` gathers the rows, another campaign's
only at a size and seed the campaign holds, and `select_best_runs` picks. A seed is the same draw in every campaign
(`derive_seed` of the law, size and seed), so a longer run of it elsewhere is the same chain run longer. Every reader
of a law's conditions reads through it: `chains_of`, `conditions_of` and `print_of`, so the classes, the dex and the
zone judge; `dex_claims.probes_of_law`; the focus's kinds and types (`focus._rows`); `study_map.kinds_of`; the scouts;
the push ladder. The kept conditions carry their basis (`BASIS`: the count of rows at the campaign's own sizes and
seeds across the campaigns alike, from `measurement_keys`) and are read again when it changes (`stale`). A longer run
is bought only where the study holds none: `longer_first` and `dex_check.chains_here` count the runs of the campaigns
alike at the campaign's own sizes and seeds (`at_own_pairs`). The decider reads its own campaign's runs, since it
decides what that campaign runs next, and the analyzer fills a campaign's per-start blocks (`rung_summaries`) from its
own; the law page's readings and the every-chain report's scores move to the rule at 962.

**A search judged by all eight starts** (913, `operations/zone_search.py`, `gsd-zone-search-5`; the plan's `search`).
To 912 a step was alike when its kind and the curves of its chain from empty matched the centre's
(`likeness.alike`); on study 181's steps that judge said alike on 111 of 552 where a lattice or the random start had
changed its state, and other on 67 where none had. Since 913 `judged` asks the conditions first (`by_conditions`):
alike when every start is in the centre's state, the reason naming the start that is not; the curves judge only
where no condition is read (a point stopped before its size). Each step keeps the curves' verdict beside
(`curves`: alike, why, and which judge decided) and the fingerprint's (`light`); a zone's `judges` count how often
they part. An edge is read again at the confirm size by the same judge (the inside like the centre, the outside
not), with `changed` (a state still differs across it) and `curves` (what the curves alone would have said). The
centre's class is read with its first reading (`class_of_centre`); a centre of a parked class ends the search as
`parked` before any step is bought, with no campaign of steps, no region and no push: the lattice control does. A
zone's own laws are judged against its centre from the conditions the check kept, with no run. `lines_for` steps
the couplings only when the plan's `search.kinetic_lines` is false (beta, locality and the swap share neither
stepped nor switched off); the path stays for a plan that turns it on.

**A start that cannot move, on paper** (913, made general at 1128; `research/frozen_paper.py`, `gsd-frozen-on-paper-2`). At zero temperature
a move is taken when the energy does not rise. A lattice start is the same at every node, so all its moves come down to a short list: what one
delete, add or swap does to each of the nine counts the terms are made of (at most about 150 different moves a lattice; the empty graph has one).
`resources/readings/moves_of_the_starts.json` holds that list for the empty start and the six lattices, worked out with the engine's own counts to
N=65,536 and kept to the size from which it no longer changes; the tool that made it left the tree (`docs/agent/TOOLS_ARCHIVED.md`). A law's energy change for a move is its
coefficients times the move's counts, plus what the degree terms give, so `reading(spec, start, n)` is a sum over the list and no lattice is built.
It says one of seven things: `cannot move` (every move raises the energy: the run ends as it began), `a move is taken`, `on the edge of zero` (the
least change is zero to rounding), `a finite temperature`, `its nodes differ` (the random start), `a term with no count here`, `a size with no
list`. At a finite temperature nothing is certain; `odds` bounds from above the chance that any move is taken in a run's own number of moves.

**What is told of a run before it runs** (1129, `research/run_forecast.py`, `gsd-run-forecast-1`). From the certified runs of the same start at smaller
sizes: its length (the most moves a node any of them needed, and no less than a run of its size can end at), its time (the typical length at the size
below, times the nodes, times the price of a move there, grown as other laws' graphs of the same density did: the folder's last 101, or study 195's
in `resources/readings/price_of_a_move.json` until twenty have ended), and when its graph stops changing (`course.settled`, told only where a look
at twice that length still agreed). Where it cannot: its first size, no smaller size certified, none timed.

**How a law ends, told before it runs** (1140, `research/ends_told.py`; nothing is decided by it). At zero temperature a start every single move of which costs energy stays as it is: certain. For every other start a
law is a row of numbers worked out from its terms (what one link more costs a node of degree 0, 1 and 2 and of the degree where its energy is least; that degree; the cheapest addition, removal and swap from that
start; its temperature against those costs; which shapes its terms cost or pay for), and the nine classed laws nearest to it are looked up: the word most of them ended as is told, with their share. The locality and
the share of swaps were tried among the numbers and told nothing more, so they are not in. Each time a folder writes its dex, `operations/ends_shadow.py` tells the laws classed since the last one by the laws that one
held, and counts: that is the shadow, kept in `study_state` under `ends_told` with the rows, shown under the classes on the Dex page. A law's page has it in the row "told", the last of its sizes. A start that was not read
tells nothing and is not judged.

**A class as a region of the weights** (1141, `classes/regions.py`; `gsd-class-regions-2` since 1143). At zero temperature some things of a law are known without a run: which starts no single move can leave, each of them a set of
inequalities of the weights; what the degree at which a node's energy is least comes to (nothing, pieces, strings, a web, the cap); where that is nothing, whether a small knot of links stands by itself; and whether nearly
every move stays near by (95% or more). The laws of which all of these are the same are a region. A class's page names the region most of its laws lie in, how many do, and which other classes lie there; the Dex page lists
the regions. The lock itself is worked out in one place, `class_limits.locked`, for the regions, the limits and the told ends.

**A knot that stands by itself** (1143, `research/knots.py`, `gsd-knots-1`). A law whose energy a node is least at no link should empty. It does unless a small graph can stand alone: a knot stands where taking away any one of its links
costs energy, which is an inequality of the weights (a triangle stands while -6 w(degree_square_sum) - w(triangle_count) > 0). Every connected graph of up to four links is tried, ten of them, then cliques, pairs of sides, stars
and rings of up to twelve nodes. It is used in the regions, in the told ends (`ends_told`, `gsd-ends-told-2`), and on a law's and a class's page. `tools/knots_test.py` is its test on laws drawn after its criterion was committed. Two of its three bars
held (`knots_judged.json`): with no knot 838 of 839 starts emptied, with one of up to four links 781 of 836 did not; with only a larger one 218 of 557 did not, where at most 30% was asked, so nothing is told from a larger knot.

**Which terms make a class** (1140, `classes/links.py`). A term is named with its side: it costs (weight above zero) or pays. What is counted is sets of such terms, not laws, since the laws of one set are often near
copies. A term makes an end where the sets that reached it hold it more often than a blind draw of as many sets would (hypergeometric), and never makes it where none holds it though a blind draw would; the bar is one in
twenty for the whole table at once. What a class's sets do not hold and chance may explain is listed apart. On each class's page, and for every term under the classes.

**The shadow of both** (`operations/told_ahead.py`, `gsd-told-ahead-2` from 1130; the paper's alone at 1128): every finished run is read once from its own row
(`seed_chains.chains_json`), two minutes after it was committed, a bounded number a pass, and set beside what the paper says of its start and beside
the forecast made from the runs that had ended when it began. The tallies, every wrong call and the prices learned are one flag, `told_ahead`; the
page of the dex's work draws it, the law page prices sizes not run by it. `tools/told_ahead.py` replays a bundle by the same code.

**A run may end as told** (1130, `scheduling/told_ends.py`, `gsd-told-ends-1`, `limits.runs_end_as_told`). At zero temperature, once a run is twice as long as its
start took to stop changing at smaller sizes, its own looks over the last fourfold of its length agree (`run_forecast.may_end`) and its certificate
passes. Where a design asks, `worker.keep_the_floor` writes the told length beside the floor while `told_ahead.trusted` holds (a thousand runs that
went on, a hundred at the size, no wrong call at any), but for one job in ten; in the child `told_ends.Watched` looks at each chunk's graph before
the loop asks its floor and answers for it: end, or go on, until the floor itself is reached. Every run that went on is counted by whether it
could have ended (`told_ahead.of_the_end`). No design asks yet; 196's bar Q2 rules it out there.

**The proof's use** (`scheduling/proved_starts.py`, `limits.proved_starts_run_short`): where a design asks, the job of a start that cannot move begins at the
shortest length instead of its size's own. The loop already ends a run that took no move over two chunks in a row, so it ends at twice the
shortest length, those moves are the check, and a run that moved after all goes on as any other: a wrong call costs nothing. 197 asks (1135).

**Zones side by side, and a search that buys at once** (914, `operations/zone_search.py`, `gsd-zone-search-6`;
`operations/focus.py`; the plan's `search.side_by_side`, `ahead_depth`, `confirm_to`). Study 182's first zone used
54% of the core-hours its minutes offered: the focus stepped once a minute outside two stages, each stage bought its
runs only when the one before was read, and nothing else ran while nine laws were read at 16,384. Since 914:
`focus.searching` is true from a zone chosen and not yet taken through every stage and while any search stands
aside, and the focus then steps every `SEARCHING_INTERVAL_SECONDS` (5; `rest_of` lengthens the rest to five times
the last step's own time). On entering its stepping stage a search buys its centre beside its steps and every term
switched off in one pass (`_off_put`); on workers the mode leaves free (`free_runs`, three seeds a point) it buys
each line's first step (`_first_ahead`) and then each line's possible next points to `ahead_depth` verdicts on,
breadth first (`ahead(line, depth)`, `_look_ahead`); every such step carries `ahead`. `essential` closes the line
of a term that reads alike switched off unless a step of it was read or bought in its turn. When every run of its
confirm is bought (`may_step_aside`: its centre and both laws of every edge at `confirm_n`), `step_aside` moves the
search to `state["aside"]`, calls `dex_check.next_zone`, and the same focus step begins the next zone; each step
advances every search aside (`focus._step`) and ends it as any search ends (`focus._finish`, which clears
`state["current"]` only for the law in focus; `zone_search.ended`, which chooses no zone a second time for a search
that stepped aside). At most `side_by_side` searches stand aside; 0 is one zone at a time. `dex_check.searched`
passes over the laws of a zone being read, `focus._chosen` gives the ring method no law while a search is aside,
`modes.zone_work` counts a search aside. A central law joins the push list with `until` = `confirm_to` (65,536):
`push.ceiling_of` returns it unless the law was pushed past, and the ladder ends it there by its ceiling rule.

**What the fleet waits on** (914, `zone_search.awaited`, `waits_on`; `focus.waits_of`, `state["waits"]`). For the
zone in focus and each search aside, `awaited` lists the laws a stage waits for with the size and the part (its own
reading, a law of its zone, its centre beside its steps, a term switched off, a step, an edge, its centre at the
confirm size); `waits_on` counts their seeds running and queued and says so in words, or that every seed has run
and its probes are being read. The Map page draws the line under the law in focus with the searches aside.

**The law a row shows, the place of the law in focus, and a law's place** (914, `dex_groups.shown`,
`focus.placed`, `operations/law_place.py`, `gsd-law-place-1`, 2 from 951, 3 from 954, 7 from 1134, `/api/focus/law`). A zone's and a class's law to show
is the centre a search stood or stands on (`centres_of`), then the law read to the largest size (`depths_known`: the
check's sizes and the depths), then the best score, with the reason; the reading computes it, the kept state is not
written on. The law in focus carries `place`: its candidate zone's number, its class and the region of the study it
is searched again from. `law_place.reading` gives the law page a law's class (from the dex's conditions, or read
from its own runs), every mapped zone it is the centre of, the central law of, a law of or inside the edges of
(`zone_search.within`), each parameter's range in its own numbers and which edges held, where its push stands, and
`push.cost`: since 938 every rung, `push.RUNGS`, the base block (`push.BASE`, 64 to 4,096, run for every law unless a
gate stops it, marked `automatic`) then the sizes a push buys (`push.LADDER`, from 16,384): a size run here with its
measured time a seed, peak and core-hours spent, one not run priced from the law's own runs at the two sizes below it,
each with how its time and its memory grew from the size below (`time_growth`, `memory_growth`, the exponent of N).
`push_core_hours` is what a push to a size spends in all: the push runs its ladder again from N=64 in its own
campaign, so every rung up to the size not yet whole there (`law_place.climbed_of`); a push never skips a rung.
**Since 954 every row carries `seed`, a seed's window** (`push.seed_windows`, `gsd-seed-window-1`): a seed from its
start until its probes have read it, its run (every attempt of the job) and its probes' read (its own, or the size's
price while it waits) together; at a size the law ran, from its fastest whole seed to its slowest; above, priced from
every size it ran, its fastest at the largest such size grown by the least its time grew between any two of them,
its slowest by the most, each step held between N and N cubed (`TIME_LEAST`, `TIME_MOST`), a typical seed by the
last step, its run's share of the typical kept from that size. The page's *time a seed* and its growth read it, the
progress column counts down from it (`push.runs(windows=)`: each live seed's `window_left`, the size's `left_window`
and `ends_window_utc`), and the Top page's rung table shows the same numbers.
**Since 1009 the push climbs only on a size read** (C7; `push_ladder.read_at`): a size's seeds are read where they
ran, its own rung and each campaign's whose seeds it keeps; at its own refused size it orders the engine's longer
chain through the decider (`_held_at`, recorded in its campaign's trail), and at a size refused where it kept its
seeds, or after its longer chain, it ends there with the refusal's words, its law's state ended with it (`_end`).
A seed queued or running elsewhere under the same chains is taken (`kept_runs.elsewhere(in_flight=True)`): the push
lets its own queued copy go and waits for it. Since 1061 a twin only queued in a campaign the fleet's mode serves no
run of is not taken (`kept_runs.served`): the push queues its own, and the twin is kept from it by the sweep; and a
seed the push waits on is a worker's first claim wherever it is queued (`services/worker/main.py`,
`pushed_seed_queued`). Since 1062 a zone campaign with a run or a probe reading left queued is in the mode whatever it
is, before the blind ladder (`modes.compute`, `modes.waiting_in`), so no queued run waits on a mode that serves no
one; it leaves the list once nothing waits there. What it waits on is said as it is (`push_ladder.seeds_said`): queued or running, how many, in
which campaign, and the list carries since when (`push.listing`, `waits_since`).
**Since 960 every column of a row reads the same seeds** (`push.counted`, `push.COUNTED_WORDS`): where the push
climbs, its own campaign's seeds and those another campaign ran under the same execution, which it keeps
(`kept_runs.elsewhere`, matched by `job_id`); elsewhere every seed of the law, one run a seed, the furthest on.
`law_place.reading` and `push_ladder.forecast` hand those rows to `seed_windows`, and `push.runs(kept=)` counts the
same ones, each seed marked `kept`. A window carries `memory` too (`push.memory_windows`, `push.MEMORY_WORDS`): each
seed's peak is the largest its attempts held (`run_rows`' `peak`); at a size the law ran, from its smallest seed to its
largest; above, priced as its time is, each step held between N and N squared (`MEMORY_LEAST`, `MEMORY_MOST`); a size
that ran with no peak recorded has none and is not priced over. With windows, `push.cost` reads every row from them
(`seconds` its typical, `peak_bytes` the largest, `typical_bytes`, `runs` its seeds, `core_hours_spent` their sum), so
the table has no second count beside it; called without windows it reads `push.sizes` as before. The page writes
both as lowest to highest on every row (`placeSpan`, `placeBytesSpan`), one more decimal where the two ends would
print alike, never "about". **Since 963 a seed's memory has one price** (`push.seed_memory`, `push.ONE_PRICE`):
where the seeds a push row counts (`push.seed_peaks`) ran a size, their lowest to their highest peak; where none did,
the window of the largest size they ran, grown by the steps below it (the typical seed's growth, clamped between N and
its square; the lowest by the least step, the highest by the most); the push asks the window's highest, and a tenth
more (`depth_reach.SAFETY`) where the size has not run. The table's column (`seed_windows`), the reach (`push_reach.needs`,
`largest`, the refusal's words, the law page's line) and the ladder (`push_ladder.price`, `pushed_ask`, the forecast's
limit) all read it, so the line under the table names the column's top and a tenth, and the forecast stops where the
reach breaks. **One push list** (963, `push.listing`, contract `gsd-push-list-1`): what the push holds in its order,
the law it pushes now and the last 20 that ended; `push.reading` is built on it, `/api/focus` serves it as `push`,
and the Dex page draws it in its box The push (the list, and the pushes ended behind a fold), where it drew the
depth worker's two panels.

**What a dex adds** (914, `operations/dex_changes.py`, `gsd-dex-changes-1`). `view` reduces a dex to its laws
(code, deepest size run, verifications that agree, class, fingerprint), zones and the bytes of each part;
`view_of_parts` the same for the dexes and bundles read in; `between` compares two views. `dex.of_folder` puts the
comparison into every dex written (`changes`), `dex.written` its lines on the page.

**Schemes: every way of reading a law a named part** (915, `observability/schemes.py`, `gsd-schemes-1`; the plan's
`search.scheme`; `tools/schemes_compared.py`). A part is a function registered under a kind and a name with what it
does in words (`part`); the kinds are reader (the rule by which a lattice start reads its own, handed to
`conditions.of_chains` as its `given`), steadier (how a law read again is classed against the reading recorded),
shaper (a word for a start's shape), classer (a law's class key, handed to `conditions.consolidated` as `key_of`),
judge (two readings to a verdict and its reason), zoner (conditions, term sets and best scores to candidate zones),
scorer (a law to a score with its parts) and forecaster (a start's readings by size to its state at the next). A
scheme names one of each; `in_force(state)` reads the plan and answers 913's where none is named; `keep(repo,
state)`, called by `focus.save` and `dex_groups.group`, writes it to the flag `scheme_in_force`; `here(repo)` reads
it. A reading is `enriched`: the conditions of `conditions.py` with `numbers` (for every start, the mean and the
standard error over seeds of the mean degree, the largest piece, the four probes, the reach, the curvature and the
triangles a node), `shapes`, `below` (each start's state at the size below) and the scheme's name;
`dex_groups.conditions_of` returns it, the flag `dex_conditions` and the dex carry it, and
`zone_search.with_numbers` puts the numbers and the scheme's name on every reading a search makes.
`zone_search.judged(centre, other)` asks the registry for the judge of the scheme the centre's reading names.
`judge_by_margin`: a start differs where its state differs and `apart` finds a number both read whose gap exceeds
`margin_of` (three standard errors, or the floor); it falls back to `judge_by_conditions` where numbers are missing,
which falls back to the curves where no condition is read, as 913 did. `steady_by_margin` gives a start the
recorded cell where the new numbers are inside their margins of the recorded ones (`dex_groups.recorded_conditions`
reads them from the dex read in). `score_makes` reads only the enriched conditions. The registry is the one place a
way of reading is wired: a new judge, reader or score is one function and one line of `SCHEMES`.

**The zoning's state, and what is kept beside its runs** (916, `operations/zoning.py`, `gsd-zoning-1`;
`zone_search.told_before`, `_follow`; `push_ladder.surprise`).
`zoning.of_laws(state)` gives every law the check holds one of six states from `dex_groups.reading`'s zones (a
parked zone's laws parked; a waiting or searching zone's left; a searched zone's mapped where its stage is mapped,
else alone), the term sets the choice wrote on paper, and not read for the rest; `reading` counts them, lists the
zones left, prices them at the zones searched an hour since the check ended, and says done when the check has
ended, no zone is left, nothing stands aside and only what the check denied is unread; `keep`, called by
`focus._step`, stamps `done_utc` once and writes the event. In
`zone_search._confirm` an edge is created with `forecast` (`told_before` of each of its two laws at the judge
size: the states and the numbers), and once read carries `told` (`told_after`: right, late where `schemes.apart`
finds the numbers apart, or in word only); `summary` drops the forecast's numbers and keeps the tally. An edge not
held is followed (`_follow`): both sides alike, the next step outward the line ran is bought at the confirm size;
the inside other, the nearest step inward that read alike; `moved_to` words where the edge then is (`at_confirm`),
and `followed` holds the search open until the followed step is read. `push_ladder.step`, when a law listed with
`until` ends by its ceiling, asks `surprise` (the margin judge between its two largest sizes in the push campaign)
and, where it was not as told and the next size is within the plan's `search.surprise_to`, adds it again with
`until` one size up. `push.toggle` and `push.to` put a law pushed by hand at the front (`BY_THE_OPERATOR`).
`focus.recoded` looks up again every label that still carries a law's hex (the push list, its done list, the
contenders, the depths, the N-push's law, every zone's central law) and writes its G code once a run has numbered
it.

**The class that holds, and what keeps the fleet busy** (916). `schemes.settled(found)` is a view of a law's
conditions in which a start whose state differs from `found["above"]["states"]` reads `unsettled`; the classer
`settled` gives the key [role, what the twins make, the lattices kept, what the rest end as] and
`schemes.class_name` words a key of four parts by `settled_name`; the zoner `settled-class-in-term-set` hands it to
`conditions.consolidated`, whose parking and one-zone-a-class-of-lines rules are unchanged. `above` is put there by
`dex_groups.second_size`: for each law not parked by its plain words it calls `zone_search.bought(repo, E, spec,
second_n, seeds=second_seeds)` once, then `above_of` (run whole at that size, `conditions_of` there) each pass, and
after `second_wait_hours` writes an unread `above` with `zone_search.why_not_whole`; the conditions flag is saved
and `group` regroups when the count of laws with `above` changes. `dex_check.keep` chooses no zone while
`second_size` reports laws waiting; `dex_groups.keep` calls it with `keepers=True` once a zone was chosen, and
calls `dex_check.next_zone` when a regrouping offers a zone and nothing is in focus. A design's `focus_plan` is
merged over the plan file by `focus.plan_for` when a study's state is made. `zone_search.stalled` times a search
whose awaited laws (`awaited`) have no simulate job queued or leased; `give_up`, called first in `advance`, closes
after `wait_hours`: a step unread takes the verdict `not read` and its line is done, a term switched off unread is
kept as essential, an edge unread is not held and carries `unread`, a centre unread ends the search unconfirmed.
`zone_search.named` walks a search (terms off, steps by line and place, edges, a followed step) and gives each law
not yet named the next number of the centre's candidate zone in `state["names"]`; `_central` names the central law
G0; `focus.recoded` writes a name over any label of that law. `push_ladder.step` takes `beside(repo, state)`, the
first law and as many more as `at_once` allows, runs `_step_law` for each (only the first sets the N-push and may
queue above `side_to`), and keeps the others in `state["push_side"]`; `modes.compute` lists them and `side_to`, and
the worker's `claim_depth_for_owner` lets a law beside the first claim sizes up to it; since 927 the claim and the
stop a running seed checks (`db/lane_yield.mode_yield_reason`) ask one rule, `modes.pushed_may_run` (on study 183
the stop still said "below 16,384" and every law beside the first was claimed and stopped in turn), and a seed
that gave its slot to the mode rests 60 s before it is claimed again (`release_defer_seconds`). `scouts.tick`, in the
controller's pass every thirty seconds, reads up to 24 laws a pass that it has not seen (flag `scouts_seen`):
laws of searches at the size they were judged, blind laws with a decision at 4,096 or above (since 959 never a
campaign of known answers, `scouts.known_answers`: the standing controls' twin starts at its own answer, and three
controls went onto 186's push list as hits); `note_hit` lists and
pushes a law whose twin start reads another; `look` buys a blind law whose settled role is not parked at the second
size, `rise` reads it and pushes it to `scout_to` if its role is still not parked; then `universality.keep` reads
each zone's central law at its deepest size (the push's campaign, else its own) into a card of states and
(d_s, d_V, d_w), and groups the cards greedily by `alike`. `kappa_seconds.scan` reads each measurement's
`health.rung_terminal.work.units` beside the curvature's seconds and keeps the largest a size.

**Every law classed, the class table and each law's trail** (1002, `dex.with_trails`, `dex.with_classes`). A dex
classes every law of its register by its eight settled words (`names.numbered_laws`, the C of the law's name): from
the folder's own class reading where it read the law (`dex_groups`, a dex read in), else from the law's recorded
readings at N=4,096 and N=16,384 (`dex_groups.read_from_readings`: each start's numbers as the dex keeps them,
`per_start`, made back into the class reader's shape by `rung_starts.sides_of_per_start`, the conditions at 4,096 and
the states at 16,384 as `above`, both said `from: its recorded readings`). The document's `classes` holds, beside the
outcome classes the instrument's tolerance finds (`found`) and the numbers, a `table` (`gsd-class-table-2`): a row a
class, its words, its members, the regions its members' zones mapped and the outcomes they reach; since 1126 the laws that
are `waiting`, grouped by their words (every start run, one or more not read: refused or unread), which until then made
104 of 195's 182 classes; and the laws `not classed` (not read at both sizes from every start), the class a law begins in. Each law entry holds its `trail`
(`gsd-law-trail-1`: at each size its seeds and how many are certified, refused by name or unjudged, the first and last
UTC a run of it was recorded, the sources) and its `classes` over time, a line when its class changes (number, words,
the dex's time, the folder), carried from dex to dex by `merge` (`register.LAW_KEPT`). `tools/dex.py make` writes both;
`tools/dex.py classes <dex>` reads any dex so. Before 1002 a blind study classed none of its own laws: the grouping
acts only on laws read in from a dex.

**The dispute protocol and the heal reading** (1003, `dex.with_decisions`, `operations/heal.py`). One rule for any
reading read in from a dex (`dex.DECISION_RULE`): it is **kept** where its runs here are the record's to the bit
(`dex_check` confirmed) or where the folder took the dex as recorded and did not run it again (carried), **healed** where it carried no verdict and a run here read it again (the reading
here replaces it; `dex_check` read, a prior dex, 997), **invalidated** where a run here at the record's own length
differs from it (denied), **run again** where the record holds no chain to compare (unmatched), and **owed** until its
law has read here. The folder writes each decision into the law's trail at every write of its dex
(`trail.read_again`: the record, the decision, the verdict, the chains agreeing and differing, the sizes, whether the
record was prior). `tools/dex.py heal <record> <healed>` reads a record against the dex of a folder that read it again,
seed by seed (`gsd-heal-reading-1`): verified, healed (certified here at another length), differs (at the record's
own length, a counter apart), refused, unread; by size, the zero-temperature seeds healed longer, the classes that
change, and the rest priced. A design that draws no law (`law_budget` 0, no campaigns, a dex entry: the heal designed at 1002, 187h until 1007
and study 191 until 1026) begins its
focus from the dex's entry (`focus.draws_none`), and `study_design.start` names the focus's campaign at N as the
study's own.

**The heal applied, and a merge's classes with their centres** (1024, `heal.applied`, `gsd-heal-applied-1`;
`dex.with_centres`). `tools/dex.py make <parts> --heal <record> <the dex of the folder that read it again>` merges the
record healed by that folder after the parts named: the folder's own rows and readings (`part_here`), each row with its
seed's verdict (`heal`) and whether its reading is taken (`taken`); the record's rows beside them, each with its
verdict and never taken (unverified prior); a law every seed of which is verified or healed takes its readings here, a
law with a seed that differs takes none until it is read again (its rungs dropped, its entry stripped as prior), a law
with a seed refused or unread takes what the folder read where its own seeds are certified (`APPLIED_RULE`); the log
(by size, by law, the law verdicts of `heal.law_verdict`, the laws denied) is the dex's `heals`. A dex's class register
(`kept_names`) comes back with its part (`part_of_dex`), so the parts named keep their class numbers in the order
named and the healed record's classes are matched to them by their words (`names.merged`); the tool says how many
matched and how many are new. Every class row of a dex's table now holds its `centre` and its `groups`
(`dex.class_groups`, `CENTRE_RULE`): its laws by signature, in each the zone choice's centre over the focus plan's
confirm radius, the laws near it, the mean and widest distance, and each parameter's least and greatest; the class's
centre is its largest group's. Merging dex 190 with 187 healed in study 191's folder is this command until 1028 makes one
merge rule (`docs/agent/past/PLAN_1026.md`); it classes a prior record's laws on their readings, which a folder never does.

**The dex's contracts, one home** (1020, `operations/dex_contracts.py`): `gsd-dex-1` (its laws first) and
`gsd-dex-2` (one document of laws, zones and chain runs, `operations/dex.py`), `gsd-dex-3` (a folder of tables) and
the rooted 3, `gsd-dex-3-rooted` (972, `dex3.ROOTED`: the same archive with its root hash over the whole manifest,
written only by `tools/dex.py convert --to 3r`); a rooted dex written as `gsd-dex-4` before 1020 is read as it was
(`dex_contracts.ROOTED_UNTIL_1020`, `is_rooted`). **The dex of each start**, `gsd-dex-4` (1021,
`dex_contracts.EACH_START`, `tools/dex.py convert --to 4`): the rooted 3 with one more table, `starts.ndjson.gz`
(`dex3.STARTS`, `starts_rows`), a row a law, size and start: its seeds, those certified on its own and the refusal most
of the rest ended in (`refused`, with every one counted in `ends`), read from each chain run's own verdict
(`refused_alone`, kept with `held_back` and `held_by` since 1021, `dex.EACH_START_KEPT`; a run recorded before 1020 by
its seed's). A manifest that says `gsd-dex-4` and names that table is a dex of each start; one that names none is the
rooted 3 of before 1020 (`dex_contracts.each_start`). The one reader gives the table back as `starts.ndjson.gz`.
One reader takes every contract (`dex.files`), and a folder is written in `gsd-dex-3` or its rooted form alone
(`dex3.WRITTEN`).

**The dex of contract 3** (946, `operations/dex3.py`, `gsd-dex-3`). A folder writes its dex in
contract 3 (in it and the rooted 3 a table whose rows, columns or absent places are not the manifest's is refused);
every
reader still goes through `dex.files`, which reads a contract-3 dex, folder or archive, back into the files of
`gsd-dex-2` (`dex3.unpack`, checked first against every table's sha256 and the manifest's root hash), so nothing
past it knows which it read. The archive holds `manifest.json` (the contract, who made it, the science, the
register's own fields as `document`, the calibration table it carries with its sha256, its cells hash as the science
names it and a second hash over the cells' science fields alone, and every table's rows, columns, layout and
sha256 of its uncompressed rows, with one root hash over them), `zones` and `laws` (a row a zone, a row a law in a
zone), `readings` (one row a distinct reading) and `reading_rows` (where each reading the register lists was made,
pointing at its row), `chain_runs` and `readings` by column (one line a column, its rows where it is absent named),
`executions`, and `calibration/probe_calibration.json.gz`, the table byte for byte. A folder with no table of its own
installs the table a contract-3 dex in its `import/` carries when its cells hash is the one the dex's science names
(`operations/dex_table.py`, before the tree's seed): with no cell measured when the dex was made on this host model
(`made_by.host` against `operations/hosts.py`), else with the seed's spot check. `tools/dex.py convert` writes either
contract from any.

**The register of zones** (918, `operations/register.py`, `gsd-register-1`; the file `gsd-dex-2`). `dex.merge`
still joins parts into laws, chains, rungs, regions and lucky hits in memory; what is written is `register.of(dex,
state, carried)`. `plans` puts every law into exactly one zone, by the first that holds it: the folder's own
grouping (`state["dex_groups"]["zones"]`, a class in a term set); a zone record an imported register drew
(`zones_read_in`); a mapped region's holders; else alone. `with_their_central_laws` moves a search's central law
into the zone of its centre unless the folder's own grouping holds it elsewhere. A zone record: `status` (mapped:
a search of one of its laws ended mapped; parked: its class is; one reading: one law; else not mapped), `class`
(the scheme's), `found` (the class found, below), `terms`, `dynamics`, `centre`, `central`, `box`, `held_to`,
`edges` by size (`edges_by_size`: found at the size judged, read and held at `confirm_n`), `verified`
(`verified_of`: a note of `state["register"]["verified"]`, or a check by this folder with chains that agree and
none that differ), `sizes` (readings, here, imported, the most seeds, by size), `laws` (each entry of the merged
dex with its `role`), and `region` and `lucky` where it has them. `reading_rows` makes `readings.ndjson.gz`: one
row a law, size, source, campaign and folder, a rung's summary where there is one, with the seeds, starts, hosts
and count of its chains; `here` by `ran_here`: the source is this folder's name and, where both carry one, its
`folder` is this folder's id (`repo.research_instance_id()`), else it came by no file. `merge` marks an imported
row `via` the file it came in by, and where a chain run here has the same bits as one recorded keeps the one row
and names the run under `again`, so the reading is still counted here. `part_of` and `rung_of` give
`dex.part_of_dex` the laws, regions, lucky hits and rungs back; a register read in by a folder that has grouped
nothing carries its zones on. `dex.keep` writes on `news` (a law scoring here the last dex lacks, or any of
`WATCHED` grown: zones mapped, pushes ended, classes, laws or zones verified, lucky hits), at most every ten
minutes, else once a day; `prune` then keeps this study's copies by `kept_of`: the newest of each of the last 24
hours and 7 days that hold one, and of the month before the newest.

**How a dex read in is taken** (918, `register.mode_for`, `study_seed.seed`, `dex_check.keep`). `dex.seeding`
hands the seed the dex's `hosts` and `recorded`, the laws whose entry holds `conditions` with `numbers` and a
`fingerprint`. `mode_for` gives **as recorded** (the same science, the hosts named exactly this one,
`hosts.host_id(hosts.descriptor())`, something recorded), **one reading a zone** (the same science, another host
or none named) or **every law** (another science, or nothing recorded); the plan's `search.check` asks for one.
A recorded reading no number of which carries a standard error was made from one seed (`register.one_seed`;
`dex.seeding` lists them): where the dex's campaign runs more than one seed its law is not held but inserted like
a law with no reading, run again and read whole, and `state["register"]["one_seed"]` names it.
Unless every law runs, each recorded law is put into the dex's campaign by `register.hold`: inserted in the
state `DONE`, which the controller's pass never admits (it admits `PROPOSED` and `VALIDATING`, and decides only
live states), listed in `state["register"]["held_laws"]`, its verdict in `state["dex_check"]["laws"]` `carried`
(`zone_choice.CARRIED`, counted with the confirmed for a zone's choice). No law's state is set outside the
engine's path (`tests/contract/test_one_decision_mechanism.py`): a held law stays held. `dex_groups.group` takes a
carried law's fingerprint and conditions from the dex in `import/` and marks them `taken`. `verify_again` buys
one carried law of every zone that has no reading made here (`one_of_each`) whole in the edges' campaign
(`register.bought_again`, by `zone_search.bought`: every size to the check's, on every seed, as a zone's steps are
bought) and lists it under `verifying` with that campaign, where `dex_check.to_judge` finds it even after a zone
was chosen and `modes.zone_work` keeps the zone mode for it; for as recorded and for one reading a zone it is called
once the dex is grouped (931: `register.SAMPLED`, `state["register"]["sample"]` owed from the read in), a law the
folder cannot run left out of it (`dex_check.cannot`), and no zone is chosen and nothing bought one size up until
those are judged. The Dex page's verify phase counts them from the read in (`register.to_read_again`: the laws
being read and the owed sample's), priced from the record's timings before a seed of them runs. A sample whose
chains differ is filed `otherwise` and its law stays `carried`, never denied: the zone is searched as the rest.
**A dex whose runs carry no verdict, read in as unverified prior** (997, `operations/prior.py`, `gsd-prior-1`). A
run in a dex carries its verdict since 994 (`certified`, `certified_under`); one that carries none is prior
(`prior.verdict`), and a law with a reading (conditions, a fingerprint, scores, a sighting's score) and no run with a
verdict is a prior law (`prior.laws_of`); a law's rank is the dex's order, not a reading (1034: dex 191 ranks a law
it never ran, which made the whole dex prior). The folder reads every dex through `dex.read_in`, which is
`prior.kept_apart` of `dex.read_part`: the export's own filter (`dex_export.kept_part`) keeps the other laws whole,
and each prior law keeps only its name (spec, codes, its sightings with the score moved to `prior_score`), none of
its runs, readings, zones, regions or lucky hits, and every prior run of a law read since is dropped beside it; the
part says what it kept apart (`prior`, `prior_laws`). `read_in` is the door for the seeding view
(`study_seed.read`), the dex the folder writes (`dex.imported_parts`) and the record's conditions and prints the
grouping takes (`dex_groups.recorded_conditions`, `recorded`); `read_part` stays the record whole, for the heal and
the benchmark. With a prior law in it, `register.mode_for(prior=)` gives the fourth mode, **unverified prior**,
whatever the plan asks: every law run here again (`register.runs_every_law`), none held. `dex_check.keep` files a
law of a prior record `read` (`zone_choice.READ`, standing as a confirmed law stands) or `confirmed` where its runs
here are the record's to the bit, never denied, its comparison kept for the heal; no longer chain is bought to match
a prior run (`longer_owed` and `dex_groups.recorded_chains` read only runs with a verdict). A study bundle made
before 994, whose laws table carries no run, seeds its laws alone in the order of their prior scores
(`prior.bundle_seeding`). The dex the folder writes says in its changes how much it kept apart (`prior.total`,
`prior.words`): nothing of a prior record crosses into it, and a law of it is written once read here.
**Several dexes in one folder, each its own read-in; a dex uploaded; a dex's laws on its record's seeds** (1026).
`register.begin` keeps one read-in a dex under `state["register"]["reads"]`, keyed by its bundle: its mode, why, host
and hosts, when, the laws it held and those read from one seed; a folder written before keeps its one read-in as the
first (`register.reads` reads the old fields). `register.modes` gives each dex's mode, `register.sampled` whether any
owes a sample, `register.progress_of` a dex's laws judged; `dex_check.prior_laws` reads a law's prior flag from its
own record's mode, and `dex.with_decisions` writes it so; `dex_check.keep` judges the laws of a dex read in after a
zone was chosen before it returns. `register.check_of` is the dex document's `check`: the latest read-in, its mode
only where every dex read in has the same, and `reads` where there are several. A dex whose laws carry no reading of
their starts (`register.has_reading`; a dex of 1006 carries none) gives `recorded` 0 and is read as every law on any
host. **No upload** (1109): a dex or a study bundle reaches the folder only by being put into its `import/`; the
page's upload, `focus_route.upload`, `imports.receive` and the web front's streamed body (1026) are gone, as are the
buttons that opened the folder or copied its path. A folder of before keeps the `uploads` its focus noted, which the
readers of 191 and 192 read. The import list
(`imports.listing`) carries each dex's `price` (`imports.price_of`: the record's chain seconds by size) and `recorded`,
from which the Dex page prices reading it again to the study's level on the folder's workers. **A dex's laws on its
record's own seeds** (`operations/recorded_seeds.py`, the flag `dex_recorded_seeds`, `gsd-recorded-seeds-1`):
`study_seed.seed` notes for each law it inserts the seeds the record ran it on at each size (`recorded_seeds.of_chains`);
`DecisionStore.seeds_for` gives a law of the dex campaign or the verify (`recorded_seeds.reads_a_record`) those seeds,
lowest first, at a size the record never ran the seeds it ran at most sizes, filled from the campaign's own
(`job_creation.seeds_of`) where the record ran fewer.
**How few rules tell the classes** (1032, `research/compression.py`). `compression.reading` takes a dex's classed
laws (`rows_of`, from `dex.with_classes`'s table; `one_a_zone` keeps one law of each zone, its central law where
classed, `zones_of` over `dex.registered`), their numbers (`class_prediction.law_numbers`, the 945 reading's), and
grows a tree best leaf first (`grow`, Gini, `LEAST_LAWS` 2, up to `MOST_RULES` 48), checked on five folds held out
(`curve`, `class_prediction.folds_of`); `needed` reads the rules a share needs, `branches` the leaves by laws a
condition, `by_class` each class's laws per rule; the same for each start's word. `dex._write_folder` keeps it in
`dex_written` (`dex.compression_of`, `compression.of_dex`: the laws with each start, the zones without; a reading that
cannot be made is said, never raised), drawn by the register panel (`compressionBlock`).
Since 1043 it holds the classes out **by zone** too (`zone_folds`: whole zones, the largest placed first into the
fold with fewest laws) and merges them into **behaviours** (`behaviours`: classes that agree on every start both read,
`unsettled` and `refused` agreeing with any word, the largest first into the first behaviour they agree with), each
with its curve held out both ways; the page draws the zone's row of the curve and the behaviours' table.
**The early gate, measured** (1033, `research/early_gate.py`). `early_gate.replay` takes laws in the order their
4,096 reading came, each with its words at 256, 1,024 and 4,096 and its term set (`terms_of`), and reads a pattern
(`pattern_of`, one of `KEYS`); once a pattern has `hits` laws let on, `agree` of them alike, it would hold a law of it
unless the one die lets it through (`let_through`: `gates.die`, gate `early_word`, at `gates.TESTING_SHARE`, or
`CONFIRMED_SHARE` after `CONFIRM_AFTER` let on read as told, `share_of`); it learns from laws let on alone, and counts
the held laws that read otherwise (misses) and the 4,096 words only held laws show (hidden). `reading` replays
`SETTINGS` for each key; `CHOSEN` is the setting that missed nothing on 190 and 191. `rows_of_dex` reads a dex's own
readings (`dex_groups.readings_by_law`, `schemes.conditions` at each size), `rows_of_bundle` every law of a bundle
(`class_prediction.words_of_bundle`, `tables/runs.ndjson.gz`). `dex._write_folder` keeps it in `dex_written`
(`dex.early_gate_of`), drawn by the register panel (`earlyGateBlock`). Measured only: nothing the fleet runs reads it.
**The dex's keys** (1074, `early_gate.dex_reading`, `gsd-dex-gates-1`) are read through the same `replay`, a key's
target its own (`target_of`: the twin key judges the twin starts' words alone) and a key acting only where its
pattern foretells quiet twins (`acts_on`); they are not among `KEYS`, so the early gate a dex writes and E7 keep their
settings, and only `tools/early_gate.py` reads them, against `study_193_dex_gates_criterion.json`. Since 1076
`gate_rows` gives the laws a key holds and those its let-through runs on, `held_rows` its first part; `twin_patterns`
and `kept_stays_kept` count a key's patterns and a dex's kept lattices, and `dex_verdicts` reads the second
commitment's kinds (`count`, `none_grew`, `paper` with `otherwise_at_most_laws`, `kept_stays_kept`) beside the first's.
**A start's time and memory by size** (1079, `operations/start_costs.py`, `gsd-start-costs-7`): each start's median seconds a seed by size, a seed run
more than once counted once with its seconds summed (`one_a_seed`), a run with no time recorded said so (`untimed`); a size it has not run is told as
every run is (`run_forecast.tell`, 1129; to 1128 a line through the logarithms of its times). Since 1091 a run's time is its whole one, every stretch
of it summed (`whole_seconds`), and one run two campaigns both hold is counted once. **The law's page draws one table**
(`candidate.html`, `#sizeTable`; a block a whole seed and a block a start beside it from 1081 to 1090): a row a size,
its columns N, the seeds (`seedsCell`), one a start, then progress (1092; progress stood second, with
the count and a **+** of its own, at 1091). Each start's word on paper was its last row from 1128 to 217. The seeds column counts the runs of every start kept at the
size, their sum (1122, and since 1123 each a job of its own; `start_costs.rungs`). A start's cell (`startCell`)
holds its time a seed and its own counter, "3 seeds" (`size-seeds`; in brackets to 1120), with any of its own under way,
the memory it would hold, and a **+**: one more run of
that start and of no other, to one size past the deepest that start ran (`push.one_past`). Progress (`rungProgress`) holds one bar a seed of every start not yet read, a seed of some starts having its bar in each of their columns (1094), its clock and bar moving every second (`pushTick`); the whole seed's time and memory are in its
mouse-over. No press on the page asks for a seed of every start; `do: more_seeds` with no starts still does. Under the table the time and the memory over N as two charts
(`sizesCharts`). The machine's other load is no longer read (`load_of` removed). A start unticked in the chains' key leaves the
plots and keeps its column in the table (1121: the style rule that hides it, `.starts-off-<start>`, skips `.size-table`; to 1120 it
hid the column too, and 195's law page lost its empty column that way).
**A study that lists its laws** (1092; `study_design.LISTED`, a campaign of kind `listed`): its laws are read from the
file its design names (`listed.source`, each law's fingerprint and the list's hash checked), no proposer, all put in at
the start. In group A each start climbs on its own certified seeds, as in the blind draw. `focus_plan.search.by_hand`
(`focus.by_hand`) keeps the focus to what is pressed: no zone taken (`focus._chosen`), no class push
(`class_pushes.keep`), no scout and no lucky hit (`scouts.plan_of`), no central law's reading (`central_work.tick`);
presses run as ever. **The list of behaviours** (`operations/behaviour_list.py`, the controller's tick, every two
minutes, flag `behaviour_list`) reads the listed campaign's rungs through `research/behaviours.py`: the Dex page
shows the words by size, the skip rule's calls and its wrong
ones, and the classes under it (`behavioursBlock`). A listed law is a law of the dex the folder writes (`dex.own_part`).
**A dex beside the list** (1093): such a design may carry a `dex` entry too. `focus_plan.search.check: "every law"` takes
none of its laws as recorded (`register.mode_for`); its campaign in group A with the list's gates lets each start climb on
its own certified seeds, where one start not at rest refused a size for all eight (a start not certified still has no
reading). Under `by_hand` the check ends in no zone (`dex_check.keep`, `CHECK_ENDED`): no zone's sample, no reading one
size up (`dex_groups.keep`), no second run on the record's longest chain, and the fleet's mode goes to the list. `dex_check.matched_to` counts the confirmed laws by the
largest size whose chains matched, shown on the check's card. The list of behaviours takes the dex's laws in
(`behaviour_list.dex_laws`) and judges the skip rule only on laws not read at 65,536 before (`new_in_the_dex`, from the
list's file). **A reading cut short**
(`dex_readings.floor_from`, `register.on_the_floor`): a reading read in whose run was shorter, in moves a node, than the
shortest run certified for the same start at a smaller size gives way where this folder read the law at that size itself on a run at least as long,
and is kept and marked `cut_short` where it did not; the law's page names the sizes.
**The dex from the smallest size up** (1094, `operations/bottom_up.py`, flag `dex_bottom_up`, every pass of the
controller while `by_hand` holds and the dex's check is open): `turn` finds the smallest size that still holds a law, by a run
queued, under way or being probed at it or below, by a comparison owed (ten minutes at most) or by a next size not bought yet
(two), and writes it to `work_groups.VERIFYING_FLAG`, which leads every claim of the dex's campaign: its seeds at or below
that size first, then the listed laws, then the dex's smallest size above it (1116), and the blind draw where the dex has nothing to give (1145: in 198 one law's two chains at N=64 held 5,544 runs at N=256 behind the blind draw for two and a half hours).
**What a run gives its slot for** (`pressed.makes_room`) must be something a freed worker takes: the same clauses as the claim's (`SMALLER_SIZES_ENDED` too, 1145), and no more slots than were not given in the last minute already (`resting`).
**Longer chains** (`scheduling/longer_runs.py`, 1145), those the decision engine buys for a cut seed and those carried on, run no more at a time than `to_the_end.at_once`, while anything else can be claimed. Until 1116 the size barred the dex's claims above it, and one law
going back to a smaller size for late seeds held the whole fleet: in 195's bundle of 2026-12-20 20:49, law ea12fa5d4993's
two seeds at 16,384 held 1,014 seeds at 65,536 for 431 s with up to 12 of the 16 slots free, and 13 of them started 36 s
after its second seed ended. `admits` opens all its laws, where the campaign's `max_active_candidates` would open 48.
`dex_check.compare_so_far` compares each law at each size it finishes. `shown` gives the page each size's laws, end and the
time expected of it when it opened; `late` and `quiet` are the two warnings. **The time left** (`operations/eta.py`): the runs left
at a size, times a run's mean time here once 15 have run there; a run under way that is past that mean counts in it, told to go on as long again as it has gone (`operations/run_times.py`, 1145), and no size ends before its longest run. A run is one start of one seed, and so is the time read of a record (`dex_check.seconds_of`;
until 1133 a record's time was its eight starts' together, eight times too long for a size not timed here yet). Every told time has a **range**
(`eta.spread`): for a size timed here by how few laws are through or left, for one ahead 1.6 times either way, three where only sizes under 1,024 have been timed.
**The dex to 4,096, and further when it is pressed** (1133, `operations/dex_level.py`, flag `dex_level`, in a study whose focus is by hand). The campaign keeps its whole
ladder; the flag holds the size it is checked to, 4,096 until a press. A purchase of the decider above it makes no run (`DecisionStore.enqueue_seeds`), the law counted as at work, so it is neither
parked nor decided again, nor called stranded (`stranded_laws.lasting`); a push or a seed pressed for on a law's page is not held. Every reader of the level asks `dex_level.spec_of`. `keep`, before
`bottom_up.keep` in each pass, sets the flag for a folder that has none and cancels what the decider had queued above it and no worker had begun; what runs goes on. `press` (`POST /api/focus`
`{"do": "dex_level", "n": 16384}`) raises it: the laws that waited are marked to be decided again, their verdicts opened again at the new size with what was compared so far kept, and
`bottom_up` opens the larger size once every law is through the one below; a smaller size pressed lets the queued runs go again. **Several dexes are one pool** there: one is read in
a pass whether another is being checked or not (`dex_check.in_hand` holds a second one back only where zones are searched), a law two of them hold is put in once and judged against every record,
and one judged before a dex that holds it came is judged again with no run. `operations/dex_progress.py` is what the page's box says (`GET /api/focus/dex-progress`): it never reads
an archive itself, so a dex not read yet is said to be being read in. **A start drawn on its own seeds** (`observability/start_by_start.py`):
in group A the law page's chains take, at a size one start refused, every start certified on its own
(`certified.chain_alone`); the score, the class and the starts' reading still ask for every start. The strip of a listed study is
`behaviour_list.strip`: the import, the re-run, the listed laws.
**A dex write keeps what it read** (1081, `operations/dex_kept.py`, `gsd-dex-kept-1`): each law's probes' first sizes,
each run's evidence rows and each job's seconds, in `var/dex_kept/kept.json.gz` under the build and the science, so the
next write reads only what changed (`dex.kept_by_the_last_write`; the manifest's `took.kept` says how much it spared). **What a choice saves** (1078, `research/range_edges.py`): a study's hours split by the part of the focus a campaign
serves and by size, and each choice about the edge search priced against all of them; read by
`tools/range_edges_reading.py`, acting nowhere. **The floor by its order** (1077): `repo_jobs.SMALLER_SIZES_ENDED` is a clause of every claim, so a job whose design
arms the floor from N is not taken while a job of its law, kind and campaign at a size from N up to its own is queued
or running (a job the operator pressed for waits only for those running or pressed for too); across campaigns, where a fleet mode takes from its own campaigns only, a run reads its floor before its
first chunk (`one_shot.run_one_shot`) and doubles while a smaller size of its law runs anywhere. The bundle's chains
table keeps the floor each run read. **The Dex page's payload** (1076, `operations/focus_folds.py`): `focus_route.slim_answer` is `/api/focus`, every
fold's rows left out and counted under `folded`; `focus_route.fold_of` is `/api/focus/fold?name=`, routed through
`readings_route.py` like every `/api/focus` path (`docs/agent/DEX_PAGE.md`).
**The dex kept small** (1137, `gsd-dex-5`, `dex_contracts.SMALL`; the operator, 2026-12-22 12:09). `dex_small.small` chooses what is written, `dex_leaves` how, and `dex.members` calls both; a reader
gets the same rows back through `dex.files`.
* **A run is kept once**: of the runs of one law, size, seed, start and science the longest, and the longest that came to rest where the longest did not. A reading goes with its runs, unless it is the only
  one of its law a space probe read at N=4,096 or above: without that, tidying a law would send it to the archive.
* **A law of the archive** (`retired`) keeps its make-up, its word, what was read of it from 4,096 up and its runs' check numbers (`dex_small.CHECKED`: what a run again is compared by), not its probes, its
  census or its course.
* **A law with a note is kept whole wherever it is** (`operations/law_notes.py`): `notes` on its entry, each what is odd, what was seen, whether it was explained and who says so. The 220 outliers of the study of
  dex 195 are in the tree (`dex_195_notes.json`) and put on their laws at every write; a law's page shows them, but for "never at rest" (`LEFT_OFF_PAGES`, 217): it was seen in runs of 30,000 sweeps, and what the law's own runs do stands beside it.
* **A law kept as one line** is in the document's `lines`: its make-up and class. The compact dex of the study of dex 195 brings 810.
* **A table is written by its leaves**: a column that holds a record is split into the record's parts, a list of records too, a value that repeats is written with its count, and a value the same row holds
  elsewhere is not written again (`SAME`). `work_parts` is not kept: a run again counts it.
* Dex 195 written so is 16.9 MB against 34.8, 188,857 runs of 217,165, and every law's class, score, archive mark and note read back the same.
**How far a law can go in each parameter** (1138; the operator, 2026-12-22 20:03: "is the zoning/classing already scanning for where the boundaries are of the central law?").
* **Worked out** (`research/class_limits.py`, `gsd-class-limits-1`): at zero temperature a start is locked where every single move from it raises the energy, and each move's rise is a sum of the law's weights times
  whole numbers that hang on the start alone. So the edge of a lock in one weight, the others held, is where the first of those sums is zero, and it is an inequality of the weights: fcc stays while
  7825 w(degree_fourth_sum) + 12 w(square_count) > 0. For a start that is free, what it comes to turns where the degree at which a node's energy is least does (`least_degree`: 0 empty, 1 pieces, 2 strings, 3 and
  more a web, 32 the cap); that one is a rule of thumb, right for 78% of the laws of dex 195. The heat that takes a locked start apart: the temperature at which one move in 100 million is taken (`heat`).
* **Run** (`research/limit_sweep.py`, `gsd-class-limits-run-1`): every start at N=1,024 for 1,000 sweeps with one parameter changed, each weight both ways, the temperature, the locality and the share of swaps;
  stepped out until a start's word is another, then halved, and both sides once more on another seed. A start that cannot move is not run.
* **A run answers for the values beside its own** (1142, `research/watched_runs.py`): at zero temperature a run takes or refuses each move by the sign of what it changes in the energy, and the law enters nowhere else. So a run
  says of each weight between which values it would be the same run to the bit. Every run of a sweep has the law's own random numbers; a value inside the range of an earlier run of that start and seed is not run, and an
  edge is closed in from both sides to the last value of the one run and the first of the other. The range is drawn in by a billionth, so what lies on the bound itself is run.
* **As drawn, on five seeds** (1142): the reading's `seeds` counts each start's words on two seeds and three more, and decides nothing.
* **By the fleet** (`operations/limit_sweeps.py`): where a study's `limits.limit_sweeps_share` says so, no more than that share of the workers sweeps one law each, the centre of every class first, then every other law
  with a class that is not archived, each once. It is extra work (`auxiliary_attempts`, `work_kind` limits), never a run of the dex. A sweep that is stopped goes on from its words. A law's `limits` travel in the dex, and a
  folder that reads them in runs none again.
* **Laws put in by hand by the study itself** (1139): a design's `focus_plan.search.hand_fed` names files of `resources/hand_fed/`; the controller's pass over `import/` puts each in once (`hand_fed.given_by_the_design`),
  and one taken out by hand stays out.
* A class's page shows its centre's, a law's page its own: what was run, and beside it the edge worked out where the two fall together. A law at a finite temperature that was not run so has neither, and no section that says it has none (217).
**A law's temperature** (1163, #207, `research/temperature_profile.py`, `research/temperature_search.py`). Which temperature, steady or changing along the run, brings a law soonest to its lowest energy and holds it there; the next runs are worked out from those that
ended, and a changing one is taken only where it is surely faster on fresh seeds. The runs are made by `research/cooled_moves.py`, which makes no refused move and is the law's own at every stage. First read for `a283415b` (`docs/readings/temperature_1_judged.md`).
* **By the fleet** (#224, `operations/temperature_profiles.py`): where a study's `limits.temperature_share` says so, no more than that share of the workers takes a batch of about a minute of a law's next runs: a law asked for by hand first, then the laws of `import/`,
  the centre of every class, then every other law with a class, each once. A seed pressed for goes before it. It is extra work (`auxiliary_attempts`, `work_kind` temperature), never a run of the dex, and a stop loses the run under way and nothing else.
* What is found stands beside the law in the dex (`temperature`) and travels with it: a folder that reads it in runs none of it again. It changes no run of the law, since a law at another temperature is another law here.
* Left alone, and it says why: a law at zero temperature, one with a term no quick engine counts, one whose lowest energy is not known. No study of 1163 or before asks for it.
**A law at the degree cap and the archive** (`operations/cap_trials.py`, `cap_trials.json`): a law with nothing left to read, a start of which hit the cap at 4,096, goes to the archive only where a trial at N=1,024
with the cap at 96 ends the same: every such start reaches 96, none on a node joined to two fifths of the graph. With no trial it stays. `tools/cap_trial.py` makes the trials a dex still owes.

**Every dex in contract 4; the heal said whole** (1031; contract 5 since 1137). `dex.write` writes `dex.WRITTEN_AS` unless a contract is named, so a folder's dex at every write and every press
carry each start's verdict; every reader took contract 4 since 1021. `dex.healed_at_write` reads the read-in's bounds
(`dex.read_in_bounds`: the size the dex campaign reads to, its seeds, the laws ended there) and `heal.at_write` adds
`unread`: each unread seed of the record by why (`heal.unread_why`): above the size its law stopped at here, above
the size the read-in reads to, beyond the seeds a read-in takes, its law not run here, or to come. `dex_written`
carries each log in short (`dex.heal_said`), drawn by the register panel (`map.js`, `healBlock`). Up to 1108 an upload was noted in
the focus's `uploads` beside its events, which keep only their last 200.
**A seed runs once, whichever campaign asks** (1030, the push's counting of 944 made general). Runs are made in one
place, `job_creation.enqueue_simulation_rung`; before a run is made there, `kept_runs.keep` looks for its twin, the
same law, size, seed and replicate run in another campaign on the same chains (`kept_runs.chains_key`: the law's spec,
the engine's version, the execution with its multiplier and run policy, the record points), found through the seeds'
chains (`seed_chains`, its identity index). A twin done and measured at the analysis version is written into the
campaign that asks as its own (`JobStore.keep_job`, one transaction): the job done with the twin's artifact, its spec
naming `kept_from`, the artifact's simulation producer, its chains, its measurement, its evidence audit, its analysis
done and its evidence rebuild queued; no engine runs and the analysis is not run again (the analyzer evicts a run's raw
body once it is measured). A kept run counts as made, so the decider goes on. A run asked for while its twin is in
flight is queued and waits for it (`kept_runs.asked`, `JobStore.wait_for_twin`: its `next_attempt_utc` ten minutes
ahead) while the twin runs or awaits its measurement, and, of two twins only queued, the one the fleet's order serves
later waits (`kept_runs.served_first` on `modes.here`'s campaigns, then the older), for at most two hours; the
controller's tick "the kept runs" (`kept_runs.sweep`, once a minute, `ticks.KEPT`) keeps every queued run whose twin
is now measured and renews the waits, finding twins in flight through the queued and leased jobs and the analysis
queue alone (`keep_job` and `wait_for_twin` change only a queued job). How often each seed ran: `kept_runs.runs_of` (its jobs, its runs by a successful attempt, those kept,
the campaigns that asked). A law is put into a campaign one way (`campaign_laws.put`: its normalized spec under its
fingerprint, in the state named): `register.hold`, `standing_controls`, `push_ladder._held`, `study_design` and
`study_map._insert`; the proposer admits the laws it draws as drawn, with their lineage and audit sample.
**The Dex page is the register; the press on the page** (1029). `operations/dex_press.py` is the one press:
`press` reads each part with `D.read_in`, merges by `D.merge`, keeps prior apart (`prior.total`), classes with centres
(`with_classes`), writes the dex and says it (`gsd-dex-press-1`: laws, classes, the parts, each later part's classes
matched by their words to those before it, `matching`); `tools/dex.py make` calls it. The page's own merge (`do: merge`), which no
page called since 1070, went at 1127 with its flags and its process. Each write of the folder's dex keeps its class
table for the page (`dex.class_rows`: each class's words, laws, centre with its code, and its three largest
signatures with their bounds) in `dex_written`'s `class_table`. The first box of the page of the work (`map.js`, `doingRows`) draws
what the register is doing from the sync, the import listing and the zoning. `dex_groups.timeline` says each dex read in (`dexes_of`, `register.progress_of`'s `ended_utc`) under
the read and verify phases; the class phase begins where the first verify ended or the second size began and ends no
earlier than the last dex's check, the zone phase where the first zone was chosen, so a dex read in later no longer
returns them to not begun.
**One merge rule; a class's push waits** (1028). `tools/dex.py make` reads each part with `D.read_in`
(`prior.kept_apart`), as `imported_parts` does for the folder's writer, and writes `held_back.prior` and its words;
`--heal` merges `heal.applied`, the rule `heal.at_write` keeps at each write. `class_pushes.waiting` holds the laws a
class put on the push list (`class_pushes.is_class_push`) while `dex_check.unjudged` is not empty; `push.listed` and
`push_ladder.beside` pass them over, `push.listing` marks them `waits`.
**A dex read in later keeps its workers, and goes first; the heal at every write** (1027, 1153). `dex_check.unjudged`
counts, from the focus state alone, each selected dex's laws without a verdict (laws let go and laws that cannot run
here apart); while any is owed, `modes.zone_work` says the zone has work, so `modes.compute` keeps every zone-kind
campaign, the dex campaign among them, in the fleet's mode and first; on 1026 a dex read in after the zones were
searched left the mode the N-push or the blind draw alone and its runs queued unclaimed. `dex_check.in_hand` names the
newest dex being verified, classed and its first zone chosen, or sampled. A dex put in meanwhile is read in at once and its laws go first, the newest file before the older (1153, the operator's answer of 2026-12-25 01:05, in place of one dex at a time);
the one before it goes on after, and the first zone is chosen once all are checked. The Dex page's register says so (`im.in_hand`, the row "import"). `dex.healed_at_write`, in `of_folder_and_export`, reads each record taken as
unverified prior again seed by seed against the folder's own part (`heal.at_write`, the reading `tools/dex.py heal`
prints), writes the logs under `heals` and a line in `changes`, and adds the laws with a seed that differs to those
held back, the folder's own part of them too (`dex_export.kept_part`). The Dex page prices a dex by
`dex_groups.wall_ratios` (`focus_route.run_ratios_of`, read once a minute): at each size the median over the dex's
laws run here of a seed's wall seconds against the seconds its record gives a seed (`dex_check.seconds_recorded`),
once `RATIO_FROM` laws have run there. Home's Top 100 reads `blind_top_candidates`, the blind batches' own rows ranked
before any cut (`study_scope.merge_landscapes`), not the study's hundred.
**Every first chunk priced** (933, `operations/first_chunks.py`, the operator's option C of 2026-12-02 10:08). Before
the push's ladder (`push_ladder._step_law`) or the zone search (`zone_search.bought`, which `register.bought_again`
uses too) queues a size for a law, `first_chunks.priced` builds the law's rungs in that campaign from its seeds' work
(`DecisionStore.seed_rows`: each seed's first chunk's units, moves and multiplier) and asks the decision engine's own
`first_chunk_prediction` (read, not edited) against `Policy.from_spec` of the campaign. A size priced over its budget
is not started and is listed in the flag `first_chunks_refused` (the bundle's `focus.json`, `first_chunks`): the push
ends at the size below under the rule "first chunk over its budget", and the zone search skips the size, now and when
the point is bought again, and reads the point without it (`run_whole` and `why_not_whole` pass a refused size with no
run). A size with nothing below it starts unpriced. **One central law a class to its limit** (933,
`operations/class_pushes.py`, a part of the focus's step after the zoning's count): once the zoning is done, each
found class's central law, the one already read deepest among its mapped zones and then the first zone, goes on the
push list to `push.CEILING` in the classes' order; one listed at 65,536 has its `until` lifted, one whose push ended
leaves `pushed_done` and is taken up again; `state["class_pushes"]` holds each class pushed, once.
**The controller's other ticks** (931, `operations/ticks.py`): the push's ladder, the paper's shadow, the scouts
and the dex pass each run through `ticks.run`, which files a failure under the flag `controller_ticks_failing`
with its count, error and place (the last line of the tree outside `ticks.py` it went through), keeps a count of
every failure in `controller_ticks_failed`, clears a tick when it passes, and lets the others run; Home shows it
(`CONTROLLER_TICK_FAILING`, `lifecycle_recovery.ticks_failing_alerts`) and the bundle carries it in `focus.json`'s
`ticks`. `dex_check.read_again`
judges such a law once its run there is whole (`zone_search.run_whole`): its chains against the record's, and
`register.note` files how it reads against the record (`reads_as`: a start's word, and each probe's value within
`fingerprint.tolerance`): to the bit where its chains agree, within the probes' tolerances, or otherwise (also
where no reading could be set beside the record). A law confirmed so keeps where it was read (`read_in`), and
`group` reads it there. `zone_search.advance` takes a carried centre's reading from the record (`as_recorded`) where it
has no run in the dex's campaign, and once the centre is read in the edges' campaign notes it the same way. The
central laws of the zones a register brought (`register.central_laws`) are left out of the grouping and of the
zone's choice, and the zoning counts them `central`.

**What the pages read of the register** (919). `dex_check.note_seconds` keeps, once a dex is read in, the record's
seconds for every law at every size (a seed's chains summed, averaged over seeds and sources) in the flag
`dex_seconds`; `dex_groups._by_size` prices a seed left to run from it, times `wall_ratio` (the median of this
folder's wall time over the record's at that size, from five laws on, else one), and falls back to the folder's
own median, then to a guess it marks. Since 1075 the phases are named as the Dex page's steps (import, re-run,
classify, bounds, push; their keys `read`, `verify`, `class`, `zone`, `push` kept), and `operations/dex_strip.py` draws
them with a step for each register entry of central laws (`central_work.held_laws`, what each tick finds held) and
dex written into one strip (`/api/focus`'s `strip`; since 1081, `gsd-dex-strip-2`, the strip ends at the last register
entry: a dex written is no step of the progress, and the page says when the last was written beside its button). Since 929 `dex_groups.timeline` gives the Dex page five phases, every one from
the first minute, in order (`PHASES`): **read in** (every law of the dex taken, with the mode and how many are
trusted as recorded, to run here and cannot run here), **verify** (the laws run here again and judged, from the
check's start to the last of them; a law trusted as recorded is not run and not counted as verified; a law the
folder cannot run, `dex_check.cannot`, is neither run nor owed, so its seeds are never priced as left), **class**
(the laws classed at N=4,096, then the second size read on one seed: two steps of one phase, its share the mean of
the two), **zone** (zones dealt with, searched or passed over, of zones offered, with the zones searched now and
their place among those offered, from `zoning`'s ledger) and **push** (the central laws the zoning put on the push
list, pushed of listed, `zone_pushes`; it runs beside the zoning). Each carries `state` (not begun, under way,
done), its own `share`, `elapsed_seconds` and `left_seconds`; `phase_now` is the first not done, and nothing blends
two phases into one share. A phase not begun has no share (938), and since 939 the class phase counts only its own
work, the laws not parked read again at 16,384 (`done`, `of`), its first size, classed from the readings in as the
verify goes, said in its note; its second size says its laws are chosen once the verify ends (`steps[1].chosen`).
Every phase carries its `unit` (`dex_groups.UNITS`) and a line of what it does (`WHAT`), both on the page.
Since 954 the page draws the phases' table alone: no share in large type and no line beside it (the table says the
same), the machine the times are taken on on the *time* column's mouse-over, and a read in that took under a second
left out, so the phases number from the verify (`map.js`, `shownPhases`). The header's clock is the server's
time on its last answer (`showClock`), never one of the page's elapsed clocks (`updateLiveClocks` ticks only a
`.live-clock` that carries its own start). `zoning.reading` is the one ledger the page's lines read: every law under one word,
summing to the dex's laws, and every zone offered searched, passed over or left, with the searching ones' places
(`now`). `dex_check.read_behind` reads the chains behind a zone the search verified by its print alone
(`zone_search.advance` notes a recorded centre's reading with no chain check): once the dex pass finds its chains
here, the zone is to the bit where they agree with the record and read otherwise where one differs. `register.top` reads the register's document into what the Top page lists
(each zone's law shown, terms and couplings, the largest size imported and run here, verified and read
otherwise, box and edges), written to the flag `dex_register_top` by `dex.write_folder` and served by
`/api/focus/top`. `observability/kappa_seconds.py` keeps a sample of every seed's work beside the most
(`work_band`: 5%, median, 95%) and, since 929, each seed against its own budget as its work record has it
(`rung_terminal.work.budget`): the heaviest share of it, the budgets seen at the size (a longer chain or a law bought
on merit has a larger one than the size's), and how many seeds passed theirs, in a first chunk or after it. The
fleet ladder marks ▲ where a seed was cut by its budget (`budget_ended_seeds`: stopped before a chunk that would not
fit, so under its limit) and ↑ where one passed its own budget (`work_past_own`); the study view sums both. The rows of `zone_live.reading` and `law_place.reading` carry the law's `terms`,
so a page can draw the chip of "term 2".

**A push followed on the law's page** (920). `push.run_rows` reads every simulation job of a law in any campaign
with its finished attempts (how many, their seconds summed) and the start of an attempt still open; `push.runs`
gives each (size, seed) one state by `state_of` (done: whole; leased: running, or taking up its saved state while
an attempt after an earlier one is under fifteen seconds old; queued after an attempt: stored; queued: waiting;
failed or lost: failed), the furthest where a seed ran in two campaigns, its seconds so far, and for each size
the median, least and most of its whole seeds, or the price `push.cost` gives, and what is left.
`law_place.reading` carries it as `runs`; the page reads it again when the law's stamp moved (below, "The law's stamp"). Since 938 a size
the law's push has reached in the push campaign shows that campaign's seeds alone (`push.runs(prefer=)`, `climbing`),
so a climb is followed seed by seed through rungs its own campaign already ran. Since 939 a seed whose chains have
ended is not whole until its probes have read it: `push.run_rows` reads each simulation's probe from
`analysis_queue` (`probe_status`, `probe_wall`, `probe_since`) and `push.probe_state` makes it *probing* (leased)
or *to probe* (queued); its bar fills blue while it evolves (orange before 954) and again green while it is probed, each against the
size's typical time (a probe's from the law's own seeds, else every law's at the size, else priced from the sizes
below, `push.probe_prices`); each seed carries what is left of its run and its probe, and the size the most left and
an end (`ends_utc`). **Three more seeds** (939, `push.more_seeds`, `do: more_seeds` on `/api/focus`): a size the law
ran gets three new seeds, numbered after every seed it has there, refused where one would not fit the host with both
reserves kept and where the size has not run (a push, which climbs every rung below, is the way there). Since 1091 the
law's page asks for one seed a press (`count: 1`), and a press may name the size one past the deepest the law ran whole
(`push.opened_at`, `push.next_seeds`: the seeds already done at the size below come first, so a seed climbs rather than a
new one starting in the middle); a size further up is refused with the deepest one named. **Since 944 a
press runs first** (`scheduling/pressed.py`): its seeds go to the push's campaign when it runs the same chains as the
law's own (`push.press_campaign`; else to the law's own, refused there if the law has ended in it), marked
`requested_by` "on the operator's press"; any worker takes them before anything else, whatever the fleet's mode, and
they never yield to it; with no worker free, the newest run beside them that is not the push's first law gives its
slot up (`pressed.room_reason` through `lane_yield.mode_yield_reason`, saved and given back a minute later); the push's
own runs only when the operator said so (`do: let_press_pause`), which the page asks when every worker runs the push
(`pressed.blocked_by_the_push`). A push to a size asks first when it would pause another law's seeds above what a law
beside the first may run (`push.pauses`, `confirmed`). The page joins a size's seeds from every campaign that ran the
same chains (`law_elsewhere.measurements`), so they join its plots once read. **Since 942** the table is N (the four automatic rungs marked *auto* until 954), time a
seed and memory a seed (each with its N^x), seeds (read so far, and those queued beside them in small), progress (a
bar a seed, blue while it evolves (orange before 954), green while it is probed and when it is read, the time left the only words) and
one button: more seeds, as many as fit side by side in memory with both reserves kept, three at most
(`push.side_by_side`, the reach's `at_once`; the page sends `count`, `more_seeds` takes one to three and defaults to
that), else the push to a size not run. A press shows its seeds queued at once (`PUSH_PENDING`, until the size holds
them). When the seeds read grow the page asks for its law again (`LAW_NOW.refresh`), so the plots gain them. The class
box folds to its class and a line of what runs (`place-folded`, remembered), and the last rung carries a button that
saves a PNG of the page from its name to A16 of the tab shown (`snapshotLaw`: the page cloned, cut after that plot,
drawn with the page's own styles in an SVG image and painted on a canvas). **Since 944** the class is one line in the
identity card (its long words on its name, for a pointer resting there), and the table is the **controls**, a panel of
its own that folds (`#lawControls`): N, time a seed, its growth, memory a seed, its growth, seeds (read, queued, paused
with their state saved), progress (a bar only for a seed evolving or probed now, at most three sharing the width, each
with a clock of its time so far drawn on the page's tick, `pushTick`) and one button. (since 1091 one table with
the starts': "A start's time over N" above.) The picture button stands beside
the repro buttons and copies the PNG to the clipboard and saves it at once (`pictureLaw`; the clipboard takes a
picture only on https or the machine itself). The legend gives each start its dimension and mean degree at the start,
the random start its own draw for the law (`startGeometry`), ordered by dimension and then degree; so does the head of each
start's column in the controls (the random start's from `law_place.reading`, `given_start`) and the head of a film (`film.start_said`).
**What a start is**: empty is 0D at mean degree 0. A lattice has one degree at every node and size: square 4, triangular 6, cubic 6, bcc 8,
fcc 12, tesseract 8. The tesseract start is not one tesseract, which is 16 nodes of degree 4, but tesseracts packed side by side in four
directions and closed on themselves, as the cubic start packs cubes: two neighbours a direction, so 8. The random start has no dimension;
its mean degree is drawn once a law, evenly between 0 and the top of the campaign's mean-degree window (32), from the law's own id
(`random_starts.drawn_degree`), so it is the same at every size and seed, and each seed joins that many pairs of nodes at random.

**The law page's tabs** (921, regrouped at 938). Above the tabs, on every one, the law: its code, its card,
class, zone and push table. Its formula and its dynamics stood beside the card in words until 217; the whole of them is in its JSON. Then seven tabs, each a mode, what each holds on its button's title (a line under the bar until 944):
*the chains over N* (sixteen plots across N, four rows of four, the table of every value they draw, the starts read
against each other, the explanation folded last; since 1091 every one spans the dex's sizes, and a
quantity the dex never kept above this folder's sizes is shaded and said so, `tcDexLacks`); *trends, flow and score* (sixteen trends, the flow of every start,
the score); *the probes' curves* (the four curves the probes fitted at one size, the largest first, any size on a
press or every size stacked, the largest on top; only the sizes shown are asked for, `renderCurves`); *over the run*
(one size inside its run, `renderRunTab`: sixteen plots in four rows of four, `RUN_ROWS`: the course of each chain
(energy, mean degree, triangles, largest component), each chain's own count at every check (effective samples, late
drift, late changes a node, late edge overlap), the chains against each other (the twins' z in energy and degree, the
widest gap of any pair, the widest structural gap over its limit) and rest and pace (the late descent share at zero
temperature, the wall clock, the multiplier, the checks passed in a row), then each seed's end and every check; all
read from what the run records, no probe being read before the final graph); *sizes and graphs*; *the run's record*;
*in the dex*. The size chosen in the curves and in the run is kept while the page is patched (`LAW_NOW`).

**A law read whole** (918, `dex_groups.busy`). A law's readings are whole when nothing of it is queued or leased
in `analysis_queue` or `candidate_evidence_rebuilds` for its campaign. `dex_check.keep` judges only such a law
and `group` reads only such a law, marking its conditions `whole`; conditions without the mark are read again,
keeping `above`. Before 918 the reading was taken with the judgement, on the seeds whose probes had ended.

**Classes found** (918, `universality.found`, `gsd-classes-found-1`;
`resources/readings/classes_found_criterion.json`). `observations` reads a law's conditions into one reading a
start: its word, [mean, standard error] of d_s, d_V and d_w from `numbers`, and whether its word is the same at
the second size of `settling_pair` (the size above where `above` was read, else the size below). `outcomes_of`
sorts the settled readings and puts each into the first outcome whose first reading is the `same_outcome`: the
same word and, for kept, another and a line, each exponent read on both or neither and within
`schemes.margin_of`. `found` names the class of each zone by the outcomes its first law's settled starts reach
and counts what a class by start would give (`by_start`). `group` keeps it under `state["dex_groups"]["found"]`.
It reads nothing but the conditions and decides nothing.

**Names that do not move** (932, `operations/names.py`, `gsd-names-1`, the flag `kept_names`). A class is the unit of
the result, so its name must not change as the dex grows: before 932 an outcome was O and its rank, a class K and its
rank by laws, and a candidate zone its place in the search's order, so K11 became K12 when a larger class appeared.
The registry keeps three maps: a zone's key (its class's words by the scheme in force, its terms and its dynamics; a
region by its centre; a law alone by its id) to the number it was first given; each outcome's first reading and
name; each class's outcomes to its name. A new outcome is named `O` and six hex characters of a hash of its word and
(d_s, d_V, d_w) to one decimal, a new class `K` and a hash of its outcomes, so two folders that find the same
outcomes give them the same names; a new zone takes the next number. `universality.found` names from it when given
one; `dex_groups.group` numbers its zones from it (`numbered`), keeps the search's order apart as each zone's `rank`
(`order_of` reads the rank), seeds it once from the dex read in (`registry_of`), and saves it merged with what another
writer saved (`names.save`: a key kept, a number taken twice moved). `register.of` numbers the register's zones from
it (`numbers_of`; a grouped zone by its group's number), `dex.of_folder` hands it to the dex and `write_folder` saves
what the dex added, and the dex carries it (`kept_names`), so a study that reads the dex in keeps its names. Since
1015 a class new to the register takes its number in the order its laws were first found (`names.first_known`: the
earliest study, campaign and graph number of the codes a dex records a law under), and `dex_groups.numbers_of`
numbers a record's certified classes before the laws read here; a record of unverified prior numbers nothing. The
Top page reads the register by class (`register.by_class`, `gsd-register-top-2`) and, since 938, lists every zone in
one table, a leaderboard (`boardRows` in `map.js`): a row a zone, its class's code and words in a column of their
own, sorted by *dex* (the largest size in the dex, the global record), then *verified up to* (the largest this
folder ran itself), then the zone's number; a press on a heading sorts by it, the
other way on a second press, and a field under each heading keeps the rows whose column holds what is typed, every
field together (`board`, `boardShown`; the body alone is patched while one types, so the field keeps its focus). A
law is shown by a whole code where it has one (`register.shown_name`): a label of the form `C<n>-G<k>` is kept, a
hashed one gives way to the name this folder gave it in its zone (`S<study>-Z<zone>-G<k>`, the focus state's `names`),
then to any whole code among the law's codes in the dex; `register.named_now` applies the names given since the dex
was written when `/api/focus/top` is read.

**The Dex page is a list of classes** (1126, `classes/pages.py`, contract `gsd-class-pages-2`, `resources/ui/classes.js`), under a box that says how far the check of
the dex is (1133, `renderProgress`; "The dex to 4,096" above). Its tables sort by their column headers (`CLASS_COLS`, `LAW_COLS`). When the
folder writes its dex, `pages.kept` makes the list and one page a class from it and keeps each as a row of `study_state`
(`class_list`, `class_page:<n>`), a class that is gone losing its row; the page asks every second with the digest it holds
(`GET /api/focus/classes?since=`, `GET /api/focus/class?number=&since=`) and is answered `unchanged` until the next dex. A **class** is whole:
`names.numbered_laws` numbers a law only where all eight starts were read (`reader.whole`), so a start that was refused or not read
makes none. A law with such a start **waits**, listed by its words beside the classes that agree with every start it read
(`fits`); one that fits none is said to be something not yet seen whole. A row of the list holds the class's words, its laws, what
each start ends as at the largest size at least half its laws were read to (`ends_of`: degree, d_s where half of them read one,
and the share in one piece where it is under a half), the terms every law shares or the three most common, its best score and how
many of its laws stand apart. A class's page (`/class/<n>`) holds each start by size, the middle law's value with the least and the most of
every quantity and how many laws read it; the laws **apart** (`SAID["far"]`: at a law's largest size from 1,024, a value more than three
widths of the class's middle half outside it and more than three of its own errors, eight laws or more read there; from 1127 one row a law, the
farthest first); its laws; its terms with their weights; its centre, bounds, zones, tags and what the register holds of the centre. The page that was the
Dex page, what the folder does with its dex, is at `/dex/work`, without its two tables of classes. The shell names its files from the
home address (`__GSD_HOME_HREF__`, `_home_href` in `services/web/main.py`): `--base-path` where it was given, and otherwise the way back from the page asked
for (`./`, `../`, `../../`), so every page loads at any address, behind a proxy that takes its prefix away and was never told to the server too. A link of the
shell that stays while the address changes (`data-gsd-route`) is written again by `system.js` from the address its own file came from.
From 1127 (`gsd-class-pages-2`) the page also sets the class beside its **nearest** (`classes/nearest.py`): the three classes of five laws or more whose words differ in the fewest
starts, and for each the number of a law and the threshold that best part the two (`told_by`; told apart at 90% against 10%), and it names the smaller classes one start away. Its laws' films
come live (`GET /api/focus/class-films?number=`, `films.of_laws`), each by its last frame, which `films.make` keeps as a blob beside the film (part `cover` of `/api/focus/film`). The law page's
class line links the number and says its words; no page names a class by the grouping's numbers, K codes or scheme 916 any more.

**The timings of every campaign** (918). `kappa_seconds.scan` was called only from `run_engine_campaign`; the
controller's loop skips the push campaign and the edges' campaign before it, so their sizes had no curvature
timing and no most work on the fleet ladder. `controller.timings_of_a_campaign_no_engine_pass_reads` scans them.

**A timing's machine** (908, `operations/hosts.py`, `gsd-host-1`). The controller's dex pass notes the host (CPU
model from `/proc/cpuinfo`, logical CPUs, physical cores, memory, machine, system, kernel, Python) in the flag
`hosts_seen` when it differs from the last, at most every ten minutes; its id is a hash of what names the machine.
`dex.own_part` gives every chain of the folder its `host` by when its run finished (`hosts.at`; a run before the first
note, the first machine) and the dex its `hosts`, carried through every merge. Never science: no score, check, merge
key (`dex.like`) or science hash reads it; it is a benchmark of the machine, the ground for pricing a seed from the
timings of the same CPU model.

**One start's seeds** (1123; a start list on a seed's job from 986 to 1122, `operations/chosen_starts.py`, gone). A law's page has a box for
each start; the boxes hide a start's lines in the plots (a class `starts-off-<key>` on the page, the charts' groups carrying
`data-start`). The **+** under a start asks `push.more_seeds(starts=[that start])`: one job of that start, on that start's own next seed
number (`push.next_seeds`, counted over every campaign of the study), in the push's own campaign, first in the queue. A press that names no
start asks every start for its own next seed. A start goes one size past the deepest it ran itself, whatever the others did
(`push.one_past`). **The decider asks the same way**: in the blind draw a law's next size is bought for the starts still climbing alone
(`every_chain.climbing`, empty among them only while it climbs), each a job of its own; a longer run is asked of the starts not yet certified,
or of the starts a dex's record ran longer (`dex_check.longer_owed`), each on its own seeds. `scheduling/run_length_floor.py` keeps a floor a
start; `start_costs` a start's time and memory.

**A law pushed to the N limit** (889, `operations/push.py`; its own ladder, 893, `operations/push_ladder.py`). The
focus state's `pushed` is the operator's queue: a law pushed from its page or the Top page joins the end, as does a
zone's central law when its zone is mapped (`zone_search._central`, `push.add`); the law the depth worker held when
892 came in was put first once (`push.adopt_now`, `push_list_adopted`). The first law of the list that has not
reached its limit (`push.ahead`) is pushed; taken off (`unpush`, kept in `let_go`, not taken again until pushed
again) or moved below another (`push_move`), its runs under way stop at once, saved, and the next law is pushed; a
law moved down keeps its runs and goes on where it was when it is first again. **The push ladder** runs in a
campaign of its own, part P (`push_ladder.campaign`, a copy of the focus's depth spec, its ladder from 64 to
4,194,304), which the controller's decision engine leaves alone (`push_ladder.is_push`): the ladder buys its own
rungs. `push_ladder.step`, every 5 seconds in the controller (`push_ladder.tick`) and at every focus step
(`focus.depth_next`), holds the law in the campaign (`EXTENDING`, "pushed to the N limit") and climbs its ladder
from N=64, **counting the seeds the law already ran** in any other campaign on the same chains (944,
`operations/kept_runs.py`: the same law, engine, seed, start multiplier, run policy and budget, compared on the jobs'
specs; a rung short of three gets only the seeds it lacks, numbered past those, and a queued seed it already ran is let
go, never one the operator pressed for): a rung's seeds are bought once the rung below has a finished run, each priced from the law's own
peaks below (`push.seed_memory` since 963) against the host's reach (`push_ladder.reach`, `depth_reach.room_now`), by
`push_ladder.plan`: `SEEDS` (3) a rung, as every law's ladder runs (900; the operator, 2026-11-27 19:52: "might as well
stick to the usual 3"; 893 to 899 bought as many as there were workers), all at once while they fit, else as many at
once as fit, in passes; a rung that holds more (896's G73 bought 8 at 1,048,576) keeps 3 at the next step, the done and
the running first, its other queued seeds let go (`push_ladder.trim`, status `cancelled`, an event `trimmed`); when
not one seed of the next size fits, the law is done (`push.ended`, `pushed_done`, rule `memory`, or `ladder` at
its top) and the next law is pushed. **A seed is priced as the admission will hold it** (897, `push_ladder.price`):
the peaks are those of whole runs only (exit 0; a run cut short by a restart or a bundle says nothing of a whole run's
peak), a size grown from the sizes below (to 962 by their median whole-run peak, `depth_reach.price`; since 963 the
one price, `push.seed_memory`: the highest peak of the counted seeds grown by the most of their steps, a tenth more,
which also decides whether a size is tried at all); a seed is priced at the larger of that and what the admission asks to start
it (`push_ladder.asked`) and, running, is held at `push_ladder.PUSHED_SLACK` (1.1) times its peak (its own typical
peak where it has whole runs, else the largest of the grown price, its runs under way and its runs cut short), so as
many fit at once as `1 + (reach - price) // held`. **The admission prices a pushed seed itself** (899, the operator,
2026-11-27 18:26): for a job of a push campaign (`push_ladder.pushed`) the worker asks `push_ladder.claim_bytes`, 1.1
times the law's own typical whole-run peak at that size or, before one, grown from the sizes below, never below what
that job reached before a stop (a resumed seed) nor below a runaway seen there (`memory.runaway_seen_bytes`); its
reservation settles at 1.1 times its peak (`worker.restate_reservation`, `slack`). Every other law keeps
`memory.predicted_claim_peak_bytes` (1.35) and `SETTLED_RESERVATION_SLACK` (1.5); the host's floor and the hard stop
at 60% of the host hold for all. `push_ladder.asked` reads the same price, so the forecast and the admission are one.
**The push stops a law at N=1,048,576** (897, `push.CEILING`): its ladder still reaches 4,194,304 in the campaign's
spec, but a law goes past 1,048,576 only when pushed past it (`push.past`, the Top page's "past" button, `push_past`:
the entry's `to` set one size of the ladder higher, the law put back at the end of the list if it had left it); at
its ceiling it is done with rule `ceiling` (`push_ladder.CEILING_RULE`). Its runs are claimed by every slot (`worker.claim_depth_for_owner`: the first
law's queued runs, smallest first, a later law's only below 16,384; memory admission as for every run) and probed as
any run; the evidence rebuild writes its rung summaries. `push_ladder.forecast` reads the ladder rung by rung to the law's ceiling: done,
under way (its seeds left) and ahead, each with its seeds, how many at once, its passes, the memory a seed needs (its
largest and typical whole-run peak, or the price above with what the admission asks, the grown price and the hold),
the time a run takes (the mean over finished seeds of every attempt's wall, a resumed seed's time before its stop
counted; since 954 where its campaign has none, the run's part of the law's seed window, else priced from the law's
two deepest sizes by `push.run_seconds`), the seed window itself (`seed`, the law page's), the hours the rung takes
and when it starts and ends: since 954 a rung under way from its oldest running seed's start until its youngest's run
is done and the probes have read it (`_rung_times`, `evolved_utc`, `ends_utc`), the next rung from the end of the runs
below, as the push buys it; for the rung under way, how many run, what the admission holds for them, and how many more
the headroom admits now (`under_way`, from `memory.admission_headroom`), the passes left counted from there; the
ceiling and what the size past it would ask (`ceiling`); the break-points (`marks`: the first rung with fewer
at once than workers, the first with two passes, the first on one worker), the size past the host's reach (`limit`)
and the end. The Top page (`/top`, `GSD_TOP` in `map.js`) reads `/api/focus/top` (`push.reading`): the mode and why,
the runs under way with the memory each holds now and at most from the executor's heartbeat (`push.slot`,
`push._memory_of`), the list with who put each law there and its order buttons, the laws waiting and those done, the
law's ladder as a timeline with its break-points marked, the rung table and its memory over N against the reach, and
the register of zones; the list of the study's ten deepest laws (`push.deepest`) is still served and no longer drawn
(929). Every time on the Dex, Top and law pages is drawn in the viewer's time zone (`GSD_SYSTEM.clockLocal`). From
1109 what the machine writes for a person is on the host's own clock with its offset (`domain/clock.py`): every line
of the supervisor's log and the console (`2026-12-19T19:32:40.697+01:00 [supervisor] ...`) and the names of the
logs, dexes and other exports (`log_198_2026-12-23T19-32-40+0100.zip`; a folder's archive of every row was `study_...` before 1140); a name of before, ending in `Z`,
reads as it did, and the dex keeps and prunes its files by the UTC moment either name gives. Every time stored in the
database and inside a data file stays UTC. And
the header's clock shows the server's time on its last answer (its `Date`) or pulse, every second, amber after twelve
without one. *Working now* gives the second size's runs a role of their own (`zone_live.CLASSING`) and holds its
columns at fixed widths. **The pages update in place** (930). One tick of a quarter second in `system.js`
(`GSD_SYSTEM.every(key, fn)`; four seconds to 1121, one to 1132): each box joins it with a key whose hash spreads it over the tick, asks when it was told that
something moved and a second after it last asked where nothing was said, and is skipped
while the tab is hidden, while its last call runs and for four times what that call took (`REST_SHARE`); the header, the Dex and Top pages and the law page are boxes.
Every JSON answer of the API carries an `ETag`, the hash of its body (`services/api/revisions.py`), and a read that
sends it back as `If-None-Match` is answered 304 with no body, or 226 with what changed ("Four times a second", below); the web process passes the headers through
(`web/main.py`, `web/streaming.relay`), and `GSD_SYSTEM.getFresh` keeps the last answer of each path, which no page may edit. In place of
`innerHTML` the panels that update are patched (`GSD_SYSTEM.patchChildren`, `patchHtml`; `liveHost` makes a
panel's own `innerHTML` patch): a node is kept and its attributes and text brought up to date, children matched by
`data-key` or `id` and else by place; a node marked `data-keep` is never touched, one marked `data-drawn` is kept
while its mark is the same and replaced whole when it is not, one carrying a handler is kept while its markup is the
same; a fold's `open` and a field the viewer typed in stay theirs. The law page is drawn once into its root and
afterwards into a root of its own off the page, its reads (the law, its chains, their curves, the place box, the
dex) awaited, then patched in: the root is never rebuilt and the scroll never set (`GSD_LAW_LIVE` counts it). Its
chains, trends, flow, score and graphs are each marked by their answer's `ETag`, so a plot is drawn again only when
its data changed; the place box is patched, never cleared.
**The law's stamp** (1122, `operations/law_now.py`, `/api/focus/law-now?law=`): a digest of the law's jobs, probes, summaries, states and films by their
statuses, counts and newest times, and of the study's state rows by their own digests, in one short query (about 3 ms). The page asks for it every second
and reads the law again only when it moved; the films being made come with it, so their bars move without a reading. The whole answer is kept for
every page open on the law while its stamp stands, a minute at most, and never while a seed of it runs (`law_now.kept`).
**A law's readings in the dex** (930, `operations/dex_law.py`, `/api/focus/dex-law?law=`): since 1095 the dexes read in
(`imports_of`, the files in `import/` themselves, every row of them not run here) beside the folder's newest, whose
own rows stand first (`joined`), each file read ahead of the first question and again when it changes
(`keep_reading_ahead`), its rows kept packed by law, every law listed on the Dex page (`listing`, `/api/focus/dex-laws`); before, only the folder's newest
dex (`dex.written`), which holds no law until it has run again here. A dex is read once while it stands (`readings.ndjson.gz` and `dex.json`), its rows of the law grouped by
the folder or bundle that ran them and the campaign, this folder's first; the law page's last tab, *in the dex*,
draws them over N, eight plots a line a source (this folder solid, each imported source dashed), then lists them. A
law this folder never ran opens on a page of its own (`dexOnlyView`): named by `register.shown_name` (the reading's
`name`) with its zone, role and class, its terms and dynamics from the dex's spec, its class, zone and push box, and
its readings in the dex beside this folder's own seeds where it ran them. The Top page's sizes link the law that reached
them (`register.reached_of`, a zone's `reached`: the central law where it reached that size, then the centre, else
the first by id), opened with `&dex=<N>` on its row. `tools/dex.py law <dex> <law>` prints the same. The focus's depth campaign (part
D) takes no law since 893; its readings are kept. **A pushed law keeps the code it was pushed with** (894,
`push.home_of`): the Top page, Home's live rows (`workers_now.laws`, `pushed_as`) and the push campaign's law page
(`law_elsewhere.pushed_as`) name it and link it by the label and campaign it was pushed from, not by its code in the
push campaign.

**A record only** (1097, `operations/retired.py`, `gsd-retired-1`; the operator, 2026-12-17 15:47, 16:35 and 17:00). One test, `of_law`,
on a law's own rows of a dex: the readings at N=4,096 on three seeds or more, those of runs at least half as long as the longest. It is a record
only where none of them, and no reading at a larger size, shows more from a start at rest than `empty`, `full` or pieces under half the graph
(`ended`; the words are `research/landscape.readings_of`'s), and one of them accounts for all eight starts: each ended so, or left out below
4,096 (`NOT_RECORDED`). A start still moving, at its ceiling or not run keeps the law in; an older study's start still moving does
not, once a later one read it whole. The test is made:
* **where a dex is written** (`dex._assembled`, `dex_press.press`): `mark` puts `retired` (its starts, why, how many readings it was judged on) on the
  law's entry, so every law that enters is judged at its first write, by a score, a listed campaign or another dex alike;
* **where a dex is read in** (`study_seed.read`, `dex.seeding`), from the rows and not from the mark, so a dex of an earlier build is judged too:
  `study_seed.seed` puts such a law into the campaign `STOPPED`, its verdict `carried`, and the rest runs as the mode says. It is no zone's holder,
  no sample, no central law to push, and no law of the second size; `dex_export.verified_laws` writes its record on.
A press (`POST /api/focus`, `bring_back` with its laws or `all`) proposes it in the study under way and leaves `brought_back` on it, with the number
of readings it had: until there is one more at 4,096 no write and no reading in judges it. The Dex page's fold and `/api/focus/dex-laws` list
them (`retired.shown`: the folder's newest dex, the dexes read in, this study's own state), `/api/focus/law` says it on the law's page.

**Did anything change in the landscape?** (1096, `research/landscape.py`, `gsd-landscape-2` since 1101; the operator, 2026-12-17 11:16, 13:10
and 14:47.) Two dexes in, one answer out. A law of the later dex is set against the law of the earlier one with the same id, or,
where its recipe holds a term or a setting the earlier dex knows nothing of, against the law left when those are taken off
(`without_the_new`). In order:
* **the runs made again** (`zero_check`): every run of the later dex with a twin in the earlier one (the same law, or the law with the
  new term at zero; size, seed, start, moves) must have the same counters (`dex.RUN_AGAIN`); one that does not stops the page there;
* **the same laws both ways** (`pair`): at each size the word of each start before and after, read from each study's own rows with
  the smaller sizes beside it; the pair of readings of like length with the most seeds, and where one of the two ran at least twice
  as long the law is left out and counted (`longer`), as a longer run moves words by itself; a start not at rest is counted apart;
* **chance** (`chance_pairs`): laws either dex read twice under the same rules on wholly other seeds, three or more each, of like length; as many moved
  laws as that is no change (`fisher`, one-sided, laws as the units, 0.01 over the sizes judged). The answer is read at the size where
  it is surest, else where chance moves the fewest laws;
* **what no law showed before**: a word, a combination of the eight words (`combinations`, against what chance pairs give, by the
  same one-sided `fisher` as the words since 1111: up to 1110 a Poisson tail on an expectation read off the chance pairs, which gave a p of
  zero to one law found where no chance pair showed a new combination), a
  dimension at least 0.25 and three errors from every earlier reading at that size (`dimensions`, against the earlier dex's own laws
  held out one at a time); then the combinations gone. Only laws read both ways count here, and for a word also laws with a new term:
  a law read for the first time under the same rules adds to the list and says nothing of the rules (`first`).
The verdict is `broken`, `changed`, `nothing` or, under 30 laws read both ways, `few`; from 1111 also `few` (`why`: `chance`) where laws
moved and chance was measured on under 30 laws, since "nothing beyond chance" cannot be said where chance was not drawn (a verdict of
nothing with no laws moved needs no chance, and stays).
**Every difference, law by law** (1101, `difference`; the operator, 2026-12-18 10:04 and 2026-12-19 00:57): beside the verdict and judged against
nothing, every law in one dex and not the other (with the earlier one's reason where the later dex archived it), every law read to a larger size,
every law of another class, at every size both read every start whose word moved, and every probe value (d_s, d_V, the mean degree) of a start that
ends in the same word moved by more than three of its errors, or at all where it has none. No list is cut; the Dex page shows each as a table. `operations/landscape_page.py` runs it in a
program of its own (nice 10, one at a time, `var/log/landscape.log`), keeps the last 12 under `var/landscape/` by the two files'
names, times and sizes, and the dashboard makes the usual pair, the dex read in and the last one written, by itself
(`keep_ready`); `/api/focus/landscape?before=&after=` answers with it or with its share and time left; `tools/landscape.py` is the same at a
prompt. **What a later build that adds a term has to keep for this to work**: a new key stands in a recipe only where it is not at its
old value, so an old law keeps its id, and with the term at zero a run draws the same random numbers in the same order as before.

**The law page reads every campaign of its law** (893, 894, `services/api/law_elsewhere.py`): each size is drawn
from the campaign of the law with the most seeds there (`measurements` for the chains and the curves at a size,
`richer` for the rung table, each row marked `read_in`), the page's own campaign keeping a size no other has more of;
the score on the page reads its own campaign's seeds (`read_elsewhere` says which sizes came from where). A size whose
runs are done and whose probes are queued or under way is said on the page (896, `law_elsewhere.being_read`: runs
done of runs, read, being probed, waiting, the time a probe takes there and the next reading due); a run done is not a
reading until its probes end.

**The pages are told of every change of the work** (894, `services/api/events.py`). Postgres notifies `gsd_work` on
every change of a run, a probe and a rung summary rebuilt (the triggers of `schema.sql`, which also wake the workers).
`/api/events` is a Server-Sent Events stream: for each page that follows, the API listens on a connection of its own,
gathers what came within a page's tick (`gathered`: the tables and statuses, `readings` when a probe or a rebuild
is done, `runs` when a run is done, failed or queued), sends it as an event `work`, and beside it a `pulse` ("Four times a second", below);
a reading drops the cached structure and curves answers (`ANSWERS.forget`). At most `MOST` (8) pages follow at once;
a ninth is answered 503 and polls. **The web service follows one stream for every page** (1037,
`services/web/fanout.py`): the first page that asks opens the API's stream, every page after it is a follower given
the stream's hello and each frame as it comes (200 followers at most; a follower that falls 64 frames behind is let
go), a quiet follower is pinged every 20 s, the stream is opened again 2 s after it ends, and it is closed 30 s after
the last follower leaves; so the API holds one stream and one connection for every browser, and the cap of 8 is the
API's own clients'. In the browser one tab a browser holds the stream (1035): `GSD_SYSTEM.followEvents` asks for a Web Lock (a
localStorage lease renewed every 2 s where there is none), the tab that holds it opens the `EventSource` and passes
each event to the browser's other tabs over a `BroadcastChannel`, and when it closes another takes the lock. A
hidden tab polls nothing (`every`), a 503's `Retry-After` is kept with jitter, and a fetch ends at 35 s (a POST at
330 s). `onWork` calls each page's handler at once and then at most once in `WORK_GATHER_MS` (a second): the Top and Map pages, Home's selection and landscape on a reading, and the law page
(`followLaw`, at most every 15 seconds, keeping the scroll, not while a tooltip is pinned or the tab is hidden). The header asks when its overview was
built anew, and every four seconds where the stream says nothing (every second without a stream).

**Four times a second** (the operator, 2026-12-22 20:35: "a steady tick rate of 0.25, 4 refreshes/updates per second by default for all visuals elements",
the Explorer's list apart: "we obviously don't want to reload that entire list"). `domain/cadence.PAGE_SECONDS` is 0.25 s; `TICK_SECONDS`, the engines' and
the fleet's, stays 4. What a page draws comes by the way that costs least:

* *What the browser can work out itself it draws itself.* `GSD_SYSTEM.every.frame(key, draw)` is called four times a second while the tab is shown and asks
  the server nothing: the clocks of the runs, their bars, the time left, the header's clock (`drawLiveFrame`, the law page's `pushTick`, the Dex page's `tick`).
* *What a sensor reads is said on the stream.* The `pulse` (`services/api/pulse.py`, `gsd-pulse-1`) carries four times a second what changed of the processor, memory, disk,
  temperature and power, to the digit a page draws, each second the server's time, and the names of what was built anew since the last (`moved`: `overview:<campaign>`, `landscape:<campaign or study>`).
  The sensors are read once a tick however many pages follow; the processor's share and the disk's rates are over the last second (`observability/host_resources.WINDOW_SECONDS`), so
  a quarter second's noise is not drawn. A beat with nothing to say is not sent. The API keeps new the overviews a page asked for in the last three ticks (`overview_route.Overviews`).
* *What the database knows is asked for when it moved, and only what changed is sent.* A page sends `A-IM: gsd-delta-1` with its `If-None-Match` (the form of RFC 3229), and an answer that shares
  most of what the page holds comes back as status 226, `IM: gsd-delta-1`, the difference in a grammar of four forms (`services/api/deltas.py`: a value, an object's fields, a list's places, a list's runs of rows told apart by
  their name), laid on by `applied` in `system.js`; Home's 146 KB is 1 to 6 KB on the wire. The API holds the answers it last gave (32 MB, the oldest let go), so
  a page whose answer it no longer holds, or a reader that does not ask, is given the whole. The landscape is a file, so its worker leaves the difference from the revision before beside it (`<landscape>.delta.json`) and `?since=<revision>` answers it.
* *The Explorer reads its list once and then follows the journal.* Each change of a law's state is a row of `candidate_state_history` and each new reading a row of `rung_summaries`, mostly with no change of state beside it; the list says the newest
  of each that it holds (`since`, `read_utc`), and
  `/api/explorer/changes?since=<event>&read=<moment>&campaign=<id or study>` (`services/api/explorer_rows.py`, `gsd-explorer-changes-2`) gives the rows of the laws that moved or were read after them, built by the function that
  builds the list's own (`node`), 500 laws an answer, the last seconds said twice since two transactions may end in the other order than they took their numbers. The page redraws those rows and leaves the others as they stand. The
  list itself is kept an hour (`EXPLORER_LIST_SECONDS`), as a reader catches up from any point. **Its search** (`explorerSearch`, `app.js`; the operator, 2026-12-22 23:45, asked for the class number beside the hash)
  takes a class number, `C9` or `9`, whose laws come first and the laws with those characters in their hash after them, with a link to the class's page; `C9 ab12`, a class and part of a hash together; part of a hash or a name as drawn; a study's code
  (`C5-G12`, `S195-C5`), where `C5` is the campaign (`C5` alone was the campaign too before); and any text of the row. Its estimate and sample filters read `probes_valid`, `measured_rungs`, `limit_hits` and `unfiltered` of the row. The filters stand folded under a button below
  the search box (`explorerFold`; the operator, 2026-12-23 08:14), which says how many are set and which, so none works unseen.
* *What counts the whole database is kept and read again behind* (`services/api/kept_parts.py`): the overview's counts, stranded laws, supply and ladder, where one took 0.05 s or more, are served as last read and
  read anew on a thread of their own once they have rested four times what they took, the longest overdue first, 32 s old at most. `/api/capacity` lists them (`kept_parts`) beside what the differences saved (`deltas`).

So the clocks, bars and sensors move four times a second whatever the study's size; a row, a count or a point moves when a snapshot finds it changed, which with four rests to a build is a second or two in a small study and about
three seconds with 10,000 laws. `REST_SHARE` is what stands between the two: a snapshot four times a second would hold a core and the database for the pages alone. No framework is used: measured
2026-12-22, a virtual DOM or a patching library is 2 to 26 KB more on the page and replaces only `patchHtml`, none of them carries the difference, the journal or the pulse, and a Python UI framework (NiceGUI, Streamlit, Dash, Reflex, Panel: 8 to 26 MB, 12 to 26
packages) would replace the pages whole.

**A zone's search** (890, `operations/zone_search.py`, `observability/likeness.py`). A law taken into focus by the zone
rule (887) is searched instead of ringed: `focus.start_next` calls `zone_search.begin`, and `focus.advance` hands each
step to `zone_search.advance`, through four stages kept in the law's `search`. Members: the zone's laws judged
against the centre at `JUDGE_N` (4,096) from the runs the dex check made; two thirds of those within the plan's
`confirm_radius` must read alike, else UNCONFIRMED. Edges: each `perturb.parameters` path, both ways, stepped from 10%
of its value doubling (`next_at`, five steps, 95% at most down), each point a new law in the focus's part E campaign,
laddered to 4,096 and in the zone step, judged by `likeness.alike`; at the first step read other, the gap halved
three times (`HALVINGS`); each term switched off once (`focus.knockouts`) in the same campaign. Since 904 the steps
and the terms off are judged against the centre read in E itself (`_centre_with_steps`, on the steps' seeds and
sizes), the members against its own campaign's reading. Confirming: the two points either side of each edge in the
zone campaign to the plan's `read_n` (16,384), against the centre read in that campaign too (904; 890 to 903 read it
in S); an edge holds when the inside reads alike and the outside other. A search kept under an earlier contract is
judged again from its runs on its next step (`again`: each step's verdict kept as `was`, its law and runs kept, the
lines walked from 10%). Done: `central_spec`, the middle of each
parameter's alike extent, made in the zone campaign and put at the end of the push list (since 892; 890 and 891 kept
a `central` list after the pushed laws); `benchmark` prices the search from its attempts beside the plan's
rings; the law ends MAPPED and its region is named as before. Likeness fits each law's curves from its rungs up to
the size read by the phenotype's forms (`phenotype.fit`) and calls two laws alike when their kinds agree and every
curve both have locked in has the same form and value or exponent within the phenotype's margins; with none shared,
the kind alone. Since 904 (`gsd-likeness-2`) a curve also carries its uncertainty (`phenotype.uncertainty`: each
rung's standard error from the spread between its seeds, `<column>_se` in `study_tables.rung_row`, carried through
the weighted fit to the slope, exponent or value), and a gap no more than `seeds_apart` (2) times the two curves'
joint uncertainty is no gap; a power and a log, which three sizes fit about equally well, are compared by fitting the
second law's points in the first's form (`phenotype.fit_in`). Without a seeds' spread the margins alone judge, as
before. The Map page names each run of the search by its part (`zone_live.search_part`) and walks through the search
in seven steps. Since 905 (`gsd-likeness-3`, `gsd-zone-search-3`): a curve that parts from the centre's counts only
where its values still part at the largest size both read (`likeness.at_largest`), and a step keeps its seeds' spread
against the centre's (`likeness.spread`), said beside an edge where it is twice; at rest (`zone_search.equilibrium`,
the regime `equilibrium`) the couplings and beta are stepped and the move mix and locality checked once at 50% each
way (`KINETIC`, `KINETIC_STEP`): a change there reads "not at rest", no edge, no part of the box or the central law;
a zone at rest keeps its beta, and `within` compares beta times each coupling against each coupling's extent and their
common scale against beta's. **A zone read in is a question** (907, `zone_search.imported`, `prior_of`, `dex_check.imported_first`): the zones
of regions a dex brings (`seeded_from`) pass no law over (`zone_search.zones` leaves them out); after P1 each one whose
centre the dex check confirmed is searched again, its lines reading their recorded extent first and their recorded
edge second (`_take_prior`): as recorded, a line is done in two reads; moved in, it is halved from there; moved out,
it steps on. The search and the zone keep what they were read from (`imported`). **Zero first** (907): every term switched off,
and at zero temperature the move mix and locality (`_dynamics_off`), is judged before any line is stepped; a line whose
term off reads alike is marked `inessential` and never stepped (`essential`, `off_key`), its box extent open
(`within` passes it), and the zone keeps its `core` and its `inessential` terms. 904's and 905's re-judging of old
searches and old zones (`again`, `ended_again`) is gone with it (the operator, 2026-11-28 15:01: no extra code for
legacy structures, everything done again from fresh). **Knockout first** (1004, `zone_search.KNOCKOUTS`,
`gsd-zone-search-9`; the operator's notes of 2026-12-07 16:57): a search begins with its terms switched off, before
its ring of laws is read; when every knockout is read the search keeps `knockouts` (load-bearing, null, refused,
unread) and a class that rests on no term (`trivial`) or a centre whose kind is one of `TRIVIAL_KINDS` (frozen: a start
remembered; a design's `focus_plan.search.trivial_kinds` may change them) ends `parked`, its why naming what its
knockouts found, not mapped ring by ring; its near laws are passed over with it (`passed_over`). Any other search goes
on to its ring and its lines as before, its knockouts already read. A knockout, a neighbour, a point of a line and a
step are held to the draw's limits widened by the centre's own terms (`focus.limits_of`, `scheduling.campaign.around`),
and a hand-fed law to the language's own (`law_limits`, 1004); which laws of known answer lead the zones is the
design's plan (`dex_check.leading`, `focus_plan.search.known_first`, P1 by default). The focus's own path (a blind law
taken by score, by bundle or as an outlier) classes the law from its own runs at 4,096 before anything is run around
it (`focus.class_parked`): a class 913 parks ends it there; any other law has its terms switched off first and its
rings drawn once they are read (`rings_owed`, `rings_after_knockouts`), parked where none bears or it is frozen. A law
the operator names is searched whatever its class.

**The search buys its own points** (910, `gsd-zone-search-4`; the operator, 2026-11-28 21:37: "lets make it fast as
well now"). The search's campaign (part E, `edges_campaign`, its ladder the base sizes and the deep ones to the
plan's `read_n`) is the search's own: the controller makes no decision in it (`zone_search.owned`, beside
`push_ladder.is_push` in the controller's pass), so no gate acts there. A point is bought whole: `bought` puts the
law in as extending (`push_ladder._held`) and queues every size of the ladder up to the size asked, the campaign's
seeds each, at once (`push_ladder._queue`; asked again it queues nothing twice). `reading` on an owned campaign is
`own_reading`: nothing (`run_whole` returns None) while a run of the law at those sizes is queued or leased, a probe
of it is queued or leased, or the law's summaries wait to be rebuilt (`candidate_evidence_rebuilds`; a run's end
queues its probe and a probe's end the rebuild, each in one transaction, so no gap between them reads as done); then
its kind at that size (`focus.kinds`), its curves (`likeness.curves`) and its fingerprint to that size
(`dex_groups.print_of`), or `stopped: no run of N=<size> was read` where no run there ended; a failed seed does not
hold it. The steps, the terms off and the centre beside them are bought to `JUDGE_N`. Confirming buys `confirm_n`
(16,384) for the centre and each edge's two laws in E, where they ran: one size added, nothing below run again,
nothing put into the zone campaign. 890 to 909 put them there to run again from 64 by the decision engine, and
`focus.zone_first` keeps in front only that campaign's laws named in the law in focus's `points`, the ring's
neighbours, of which a searched law has none: in study 179 P1's confirmation ran as leftovers and no edge was read in
three hours (910's notes). The focus's step runs every 15 seconds while a search is in
`edges` or `confirming` (`focus.interval_of`, `SEARCHING_INTERVAL_SECONDS`), once a minute otherwise. The curves
still judge a step (`likeness.alike`); the fingerprint's verdict on the same two readings is kept beside it
(`by_light`, a step's `light`), and `benchmark.judges` counts the steps both judged, those they agree on, and each
way they part. 179 bought each size by a decision of its own: 4.4 minutes a point for 1.5 of runs. Since 911 a step,
a term switched off and an edge keep `put_utc` and `read_utc`; `zone_search.pace` gives the count read, the median
and the longest wait for each, in the search's `summary`, its `benchmark` and the zone's record, with its `judges`:
910 kept no time, so a bundle of it cannot say how long a step took. A law taken by the zone rule is put into the
focus's seeds campaign only when that is its own campaign (the lattice control); the plan's `seeds.times` is 1.

**Zones one after another** (891, `zone_search.zone_of`, `zone_search.ended`, `dex_check.next_zone`). When a searched
law ends, `focus._finish` keeps its zone (`zone_of`: centre, kind, curves, term-set `signature`, the laws alike and
near, the `box` of each parameter's alike extent from the lines' `lo`, the edges and whether each held, `held_to`, the
central law, the cost) in the focus state's `zones` and, when mapped, on its region's `zones`; then `next_zone` moves
the chosen zone to `zones_chosen` and asks `zone_choice.first` again over the dex's verified laws less those
`dex_check.searched` names: every centre tried, the laws near an unconfirmed centre, and every law inside a mapped
zone (`zone_search.within`: the same signature and each parameter's relative offset from the centre within its
extent, `passed_over`), and since 910 every law a mapped zone's search read alike to its centre (the zone's
`members`). Since 910 the choice reads the candidate zones too (`zone_choice.groups` with `dex_groups.zone_of`):
a term set's laws are grouped by their candidate zone, a law not yet grouped staying with its term set, and within
the paper's rank the largest group goes first, then the one with the most laws near its centre (`first` says "the
largest candidate zone not yet searched"). The first choice passes over the same set, `zone_search.zones` reading the zones read in on
seeded regions too. A region's `zones` travel in the dex (`_regions_of`, kept by `study_seed` on a read-in region),
each zone's central law is among the dex's laws (`own_part`, from the focus state's `central`), and the dex's `lucky`
lists the laws that ended UNCONFIRMED here, merged by law across parts. `tools/dex.py zones` prints a dex's zones and
the next zone with what they pass over.

**The focus's choices** (882). `focus._chosen` records why it took a law (`chosen_by`: score, bundle, outlier,
operator), said on the Map page's line. An outlier is taken only once the study has a scoring law and every one is
mapped, inside a region or skipped; an outlier in focus (or a law of score 0 taken before 882 with no reason
recorded) is set aside the moment a scoring law is free (`set_aside`, kept in the state's `set_aside`); since 893 the
depth worker takes no law of its own (a law goes deeper only on the push list, in the N-push's own ladder).

**What the zone worker waits for** (883). The depth list (`focus.contenders`) holds the study's scoring laws and
the law in focus only. A law's kind at 16,384 is read in its own campaign, else in its seeds' campaign once that has
decided at 16,384 (`kind_here`, recorded as `kind_from`); before it, a neighbour or a term switched off is read but
not judged (`tally`'s `read`, `terms_read`'s `load_bearing` None). Its seeds are compared seed by seed at the largest
size both campaigns read (`seeds_of`'s `compared_at`), again at every step. `focus.needs` lists, under the law in
focus, each condition of its mapping with its count; the Map page shows it as "to map it". A law in several
campaigns opens in its home (`focus.home_campaign`: the blind or seeded campaign, then the zone's, then the depth's).

**The zone now** (884). `operations/zone_live.py` reads, without writing, what the fleet does for the focus:
`reading(repo, state)` lists every leased simulation by role (`roles_of`: a focus part's N, S, D as zone, zone seeds,
depth; a `seed` campaign as Dex laws; `blind`) with its attempt's start and the median seconds of one seed at its size
(`typical`, the zone's campaigns' finished attempts over six hours, else the fleet's), and each law of the zone's
stage (`where`, from its jobs by size and status, its pending analyses and its latest decision), its largest whole
size (`reached`), the work left at most, the rings counted by stage (`rings_of`) and the pace (`pace`). The focus's
step keeps what it needs over time in the state: `read_at`, `so_far` (`kinds_so_far`), `needs_at`, `typical`
(every five minutes, `typical_of`), and `zone_first` (`focus.zone_first`): the queued runs of laws no longer in focus,
in the zone's and seeds' campaigns, priority raised by `focus.BEHIND` so the law in focus's are claimed first, lowered
again when their law is in focus. `/api/focus` serves it as `zone_now`, `zone_live.safe` turning a failure into an
`error` the page shows; a bundle's `focus.json` keeps it. The work groups count a campaign of kind `seed` in A
(`work_groups.group_of`), whatever its design says.

**One order for the fleet** (885). In a folder with a focus campaign, `work_groups.ordered(allocation)` lists the
steps with work, each a list of campaigns: 0 the zone (focus parts N and S, runs below `BEHIND`), 1 the N-push
(parts D and P; since 893 a mode of its own, so this step is empty in the zone search), 2 the Dex laws (kind `seed`), 3 the blind draw and the rest, 4 earlier laws' leftovers (runs at or above
`BEHIND`, raised so by `focus.zone_first`); a campaign below its own `workers_target` joins the first step. The worker
(`services/worker.offers`) claims step by step, each kept below `BEHIND` by `claim_job(under=)` until the last, then
anything. A probe takes its step from its campaign (`work_groups.TIER_SQL`, computed once a claim) and is ordered by
it before its priority (`repo.claim_analysis_job`); the analyzer claims steps 0 and 1 first (`tier_at_most`), then its
two halves. `repo.refresh_scheduler_state` splits the slots on the probes and runs of the first step with either
(`allocation.first_work`, `analysis_backlog_tiers`, `simulation_work_counts(ordered=True)`) and publishes the whole
backlog, an executor slot with nothing of its kind taking the other kind. A folder without a focus keeps its shares
(`in_shares`). A zone whose ring at 0.1 is under two thirds alike stands at the largest ring from 0.01 that is not
(`focus.confirmed_at`, kept as `confirmed_at`), else ends unconfirmed, "a lucky hit" on the Map page.

**Home's selection and hours** (872). `observability/selection_ladder.py` makes one fact a law (`FIELDS`: its
campaign and id, the sizes it has a reading at, `under way`, `waiting`, `settled` or `not started` from
`law_status.of_row`, the rule and size of its latest decision, its next size, its score and the size it was scored
at), from the live folder (`facts`) or from a bundle's `tables/laws` rows (`facts_of_rows`), and `ladder(facts, keep)`
counts them by size; `GET /api/selection-ladder/<campaign or study>` (`services/api/selection_route.py`, the study's
blind batches and its focus and seeded campaigns) answers the facts, and `resources/ui/selection.js` counts the ones
Home's filters keep with the same function. The bar of the study's hours by part, which no page had drawn since 1008, went at 1126
with its route and its reader.

**Home is the blind map** (1006; its controls taken out at 1008). In the study's view Home reads the campaigns of
group A alone (`app.js` `blindScope`, `blindScopeOn`): the landscape's points, the counts above it
(`study_scope.merge_landscapes` adds `blind_counts` and `blind_batches` from each batch's landscape, which carries its
`group`), the Top 100 (`wholeTop`) and the fleet ladder's candidates and stopped laws (`selectionKeep`). A campaign
chosen on the Campaigns page reads that campaign alone. A law the dex has classed (`GSD_SYSTEM.classOf`, from
`/api/names`) is left out of the Top 100; its class holds it on the Dex page. Since 1008 Home has no Which laws panel
and no table per start (the operator, 2026-12-08 09:46: the panel "can now be removed"; the table "isn't what I
wanted, get rid of that entire table"): `GET /api/starts` and the folder's grouped reading behind it are gone, and
`observability/start_table.py` keeps the bundle's reading alone (`of_bundle`, `cells_of`, `memory_of`, `disc`), which
`tools/start_table.py` prints. `GET /api/fleet-order` (`fleet_order_now`) is 1005's `fleet_order.reading` over the hour
to now, from `rows.runs(since=...)`: the jobs still queued, created in the hour, or with an attempt ended in it or
running, each with all its attempts, so its queue and run intervals are whole. Home draws it across the page under
Workers (1008), the parts of the order side by side. Since 1011 the study's fleet ladder adds up the blind
batches alone (`study_scope.blind_or_every`, each overview's `blind_draw`), Workers every campaign, and the
Top 100 leaves the classed laws out until its one checkbox is unticked (`chooseTopClassed`).

**A region the page redraws is patched in place** (930, made the rule at 1008): `app.js`'s `LIVE_HOSTS` names every
region whose `innerHTML` a redraw writes on the page's tick or after a server's answer, and `GSD_SYSTEM.liveHost`
turns its `innerHTML` setter into `patchHtml`, which keeps each node whose markup did not change, a dropdown, a box or a
field with its focus and its value among them. A region written whole replaces its nodes, and a dropdown open in it
closes at the next tick: the start table's measure chooser did, within four seconds, on a desktop and on a phone
(the operator, 09:46). `tests/ui/dashboard_smoke.js` holds that no region the smoke draws a dropdown into is written
whole, and `tests/ui/live_select_check.js` that in a browser a focused dropdown keeps its node and its focus through a
redraw of a patched region, and loses them in one written whole.

**A law's code** (871, `operations/law_code.py`): `S<study>C<campaign>G<graph>`, the study of the campaign's design,
the campaign and the number of the law's first graph in it (`MIN(graph_ordinal)`, as the ensemble code); where no
graph has run, `S<study>C<campaign>-<the id's first 8>`; a campaign with no study keeps `C<campaign>-G<graph>`. Its
fingerprint is the identity underneath. The focus's labels, `/api/structure`'s `code` (with a seeded law's `origin`),
`/api/campaigns`' `study` (which `system.js`'s `lawCode` and `lawCodeQuery` read for Home, the Explorer and the law
page) and the bundle's `tables/laws` (`code`, `graph`) all make it the same way; `law_code.parse` and `same` read
S176C11G79, s176-c11-g79 and C11-G79 alike.

**Held laws run on** (864, `operations/run_on.py`): the Dex page's import box (since 1061, and only when a bundle
names a list) reads each study's committed run-on list
(`study_<id>_run_on.json`, `tools/held_by_a_gate.py`) and offers "run them on" (`do: run_on`, the flag `run_on`, how
the decider takes it in `docs/DECISIONS.md`, "A law run on by word"); once named, it lists each law as waiting, running
on or settled again with its latest decision, and "name no more" clears the flag, a law already run on going on.

**A class's own campaigns** (1014, 1022; `focus.class_campaigns`). When the focus first takes a law of a class, the
class gets its own neighbourhoods (N) and seeds (S) campaigns, copies of the focus's own, named by the class's number
and its first law, the law kept in the campaign it was found in. Since 1022 the zone's search is the class's too: the
edges (E) and their verification (V, `zone_search.EDGES`, `VERIFY`) are made for the class in focus when first needed
(`focus.SEARCH_PARTS`, `owned_by_the_class`, their search seeds salted by the class), the campaigns from before kept
as the shared ones, so a class's every run of its exploration is in its own campaigns and a search taken up again
goes on where it ran. **A law with no class number has none of its own** (1039; the operator, 2026-12-10: "I meant 1
campaign per class, not per law"): it runs in the shared campaigns (`focus.UNCLASSED`), the class in focus none, until
its class is numbered; from 1014 to 1038 such a law was held under its own label with its own campaigns, which made
study 191's 366, 221 of them empty. A class is held by its words (`focus.class_key`: its eight settled words as the register keys
them, `names.class_key`; its number, `class_label`, only names it), so a class numbered after its campaigns began keeps
one key, and one held under its number before 1022 is moved under its words with its campaigns. The push stays one
campaign: it is the operator's queue across classes, its runs where each push began. The Explorer names each law's
class campaigns beside the campaign it was found in (the field `class_campaigns`). **A class's campaigns rest** (1038; the operator, 2026-12-10: study 192 had 366 campaigns and the
controller passed every one of them each pass): at the end of a controller pass (`finish_pass`), a class's own
campaign whose class is not in focus (`class_rest.may_rest`; never the shared ones, never one the focus runs now) is
completed, continuous as it is, once every law of it is decided and nothing of it is queued or leased
(`_completion`, `class_rest.AT_REST`), so the controller, the proposer and the claims pass it by. Work put into it wakes
it: a job or a law inserted into a completed campaign sets it active again (`wake_completed`, the rule the focus's
inserts and the zone search's buys already kept for their own), and at every pass a class's campaign at rest with
work queued or a law undecided by any other road is woken (`class_rest.wake_owed`). A class at rest is still in
the study bundle, and the dashboard still counts it.

## A law's status in words (`observability/law_status.py`, 864)

No law is done: the ladder a study declares is where it stops for now, and any law can be taken higher. Every page
says a law's status from its state and its latest decision: **waiting to be extended** (read to the top of its
ladder, the state `DONE` stored as before, or held for a place at its next size), **settled at N=...** by a gate, its
budget or a condition (the rule named; by a region, GG#n, where the focus names one), the size its highest reading
was taken at said every time, since a reading at a larger size carries more weight; **running** to its next size; or
**not started**. The law page's header and its first line, the explorer's state column and Home's lines read it
(`candidate.status`, `status` on the explorer's rows); nothing stored changes, so every decision replays. Since 865
the law page's header chip says the law's **type** once its chains are read (`phenotype` in `/api/structure`,
`law_status.phenotype`): its catalogue kind at its largest size read, its form where its starts settle or agree (a
ring or rings at degree 2 and d under 1.5, open strings or a line, else its d), and its GG region and place on the map
(`focus.place_of`: mapped, inside and passed over, in focus now, or none yet); the status moves to its mouse-over.

## The science a bundle was read by (`reporting/science_contract.py`, 856; contract 2 at 861)

`study.json`'s `science`: the analysis version, the estimator's and the starts' fingerprints, the score's and the
catalogue's contracts, the engine crate, the calibration table's cells' SHA-256 (its analysis version, estimator
fingerprint and cells; not its adoption times) and one SHA-256 over them all; the table itself is in the bundle
(`calibration/probe_calibration.json`), its file's own SHA-256 beside the hash. Two bundles with one science hash were
read the same way on the same table; `science_contract.same` names what differs.

## A law named after a known geometry (`research/control_family.py`)

One score is in force, the law score ("The scores"), and Home's map bands every law by it alone; a law the score board has
not reached yet reads as not settled. Two readings of a law's own rungs stand beside it on a point's hover: the family of
the calibration table that every probe agrees with at three rungs or more, its deepest among them, at the family's mean
degree (`family_of`), and the last plateau of d_s that then moved (`broken_plateau`, `research/plateau_break.py`).

Nothing reads the score or the family to buy, park or stop a law. They order a full deep lane's waiters
(`db/decision_store.laws_waiting_for_the_lane`, with `DecisionStore.control_family`; `docs/DECISIONS.md`, "The
lanes").

## Calibration (`calibration/`, `research/probe_atlas.py`)

How a folder adopts and backfills its table is `docs/OPERATIONS.md`, "The calibration table". The table
(`calibration/probe_calibration.json`, host state; an archive carries it only as the seed,
`calibration/seed_table.json`) is 2,584 cells in the seed, 2,560 on its 27 families' ladders and 24 past them at
about 1,048,576, which never gate a verdict and set the per-N noise floor where no ladder reaches; every one is the
host's of 2026-11-18 and 19, measured on 801, and current (805). Every plan stops at `contract.MAX_NODES`
(1,048,576). The runtime gate refuses to start if the estimator fingerprint moved; an adoption re-stamps only the cells
current before its edit and measured under this tree's analysis (`adopt.restamp_current`), and the bands and control
families read only current cells (`table.cell_is_current`). The atlas reads the table as how much to trust each probe
at each N. A cell carries d_s's two AICc margins (`calibration/margins.py`) and the full census on the large ones, so a
fresh folder owes no backfill. The bands derived from the seed (`resources/calibration/d_s_margin_bands.json`, stamped
with its sha256) are read by the Calibration page and decide nothing. Every study bundle carries the table.

**A cell's key names its analysis** (766). A cell's fingerprint is the analysis's name
(`measurements/version.ANALYSIS_VERSION`, read from the tree whose cells are judged), the estimator's fingerprint and
its family's (`fingerprint.cell_fingerprint`); the cell says each in words (`analysis`, and
`fingerprint.what_a_cell_was_measured_by`). A cell is current only when its fingerprint is known and is this tree's
(`table.cell_is_current`): one without a fingerprint, or measured under another analysis, is measured again and never
re-stamped. The table is suite 3 (`contract.SUITE_VERSION`): a table of another suite holds cells of another shape, is
not resumed from (`table.verify`), and a new table is measured whole. The seed in the tree
(`calibration/seed_table.json`) is this suite's: the table the operator's host measured whole under analysis
5.3 on build 801, 2026-11-18 and 19 (`tools/probe_calibration.py --whole`; 2,560 cells on the ladders and 24 past
them, 189.6 core-hours), judged against the criterion committed before its zip was seen and installed at 805 by
`tools/collect_calibration.py --install-seed`. Every cell of it is current under this tree, so nothing is
owed: `calibration/recalibration_owed.json` is gone, and `calibration/owed.py` and the branch of
`suite.ensure_calibration` that measures an owed table whole stay for a later change to a probe, held by
`tests/unit/test_an_owed_recalibration_is_measured_whole.py` on the seed with its deep cells made stale. A first start
in a new folder adopts the seed after measuring each family's cheapest cell again (`adopt.spot_check`, a cell a
family), and `margins.seed_bands` and `finite_size.measure` read it for the d_s margin bands and the finite-size
tolerance.

**The lattice starts' references are the table's own cells** (766). Every lattice start is a family at every size a
law runs, built as a chain's start is built (`measurements/calibration.control_family_edges`). Each cell records the
probes' reach beside the four probes (`half_volume_radius`), and the cells of a lattice start at the sizes a chain is
read (from 1,024 nodes, the sizes a law runs), on three seeds, record the start read as a chain's last state is read
(`calibration/start_reading.py`, the cell's `start`): its mean degree, triangles and squares a node, largest piece and
curvature, by the census and the curvature probe a chain's record goes through, and the reach and mean degree of a
random wiring of its degrees. `observability/starts_reading.references_from` makes a reference from them: the probes over
every seed of the cell, the counted quantities and the wiring over the three, in the summaries a chain's seeds have.
`table_references` reads the folder's own table, so a fleet measures its references by measuring its table, with no
command; a size whose cells are not current has no reference and is said so (`NO_REFERENCE`). The start's reading has
a fingerprint of its own (`start_reading.sources`: the census, the curvature probe, the random wiring and the two
functions that read; the ball count is the estimator's and in the cell's key): a cell whose probes are current and
whose start was read by other sources is owed only its start, measured beside it without the probes
(`cells.measure_the_start_beside`, `table.its_probes_are_current`).

**One test of the probes against theory** (766). The table, held by its rule, is it. The analyzer's benchmark battery
(`measurements/benchmarks.py`, run at `run` and cached by the analyzer's identity) reads four cells of the table
through the door a chain's record goes through (`measurements/analysis.analyze_envelope`): the ring of 4,096 nodes,
the square torus of side 64, the cubic of side 20 and the 4D torus of side 12, on three seeds, each probe held to the
rule's band where the rule holds it (`benchmarks.held_as_the_table_holds`), beside its checks that a random graph, a
tree, an empty graph, a dense one and one in two pieces are flagged. It types no band of its own.

**The whole table by one command** (767, `tools/probe_calibration.py --whole`; `docs/TOOLS.md` says how it stops).
It runs the suite on every ladder at ten seeds, the cells past the ladders and the collection, reads no seed, and
starts no database, study or fleet; the functions are the ones a first start and the tool's other flags run
(`suite.run_suite`, `extension.run_extension`, `tools/collect_calibration.collect`), so the cells on its ladders are
the cells a first start would have measured. A first start still adopts a seed of this suite after verifying it.

Cells up to 20,000 nodes run in a pool, each larger one in its own process (`suite._LargeCell`). Admission
(`calibration/admission.py`) counts each running cell's growth to where it settles and room for the largest spike; a
claim that does not fit pauses its cell with SIGSTOP (the estimators keep no clock), the oldest never pausing, and
under the fleet's 8 GiB line the youngest is ended and queued again. A family is priced from its own measured peaks
(4 KiB a node until it has one), a census from `extension.census_memory`; `tests/support/pacing_sim.py` replays
measured memory curves through these rules. A cell's fingerprint is the analysis's name, its family's builder and the
estimators' closure, and its start's reading has its own: nothing of the scheduler, so it can change without a cell
going stale.

## Fingerprints

- Estimator (`calibration/fingerprint.py`): the import closure of `measurements/estimators.py` in the package (today
  with `box_covering.py`, `walk_dimension.py` and `fits.py`), each as a normalized syntax tree: a change to the
  program moves it, a comment, docstring or local rename does not. Since 758 that file holds the probes and nothing
  else: the certificate is `measurements/certificate.py` and the reading of a chain's record `measurements/analysis.py`,
  which import the probes and are no part of the key, so a change to either leaves the calibration table current
  (`tests/unit/test_only_the_probes_recalibrate.py`). Analysis-side additions go there or in `scaleflow/one_shot.py`.
- A cell (`fingerprint.cell_fingerprint`): the analysis's name, the estimator and the family (its slice of
  `measurements/calibration.py` and the modules its builder imports).
- What reads a start beside its cell (`calibration/start_reading.sources`): the same syntax tree, of whole files and
  single functions (`measurements/parsed_code.py`).
- Science freeze (`tests/fixtures/science_freeze.json`): every science-sensitive source by its bytes;
  `tools/science_freeze.py --write`, deliberately, when one moves.
- The engines (`services/worker/engine_registry`): the Python engine's files and the Rust crate by their bytes, since
  a saved chain is continued only under the same dynamics. Their comments go at their next change.
- Runtime: the whole tree; children verify it before and after work.

## The calibration ledger (`calibration/ledger.py`, `calibration/probe_groups.py`, `probes/`, gsd-calibration-ledger-1)

The table keys every cell by one fingerprint over every probe, so a fifth probe, or an edit to one of four, makes all
2,584 cells stale and the whole table is measured again. The ledger keys readings by **probe group** instead, and only
ever grows.

- **A probe group** is a set of channels measured together under one fingerprint. `geometry` is the four probes of the
  table (`d_s`, `d_V`, `d_B`, `d_w`), keyed by the analysis's name and the estimator's fingerprint, as the table is;
  they share one stream of randomness and code, so they stay one group. Every module of
  `graph_scale_dynamics/probes/` is an **appended group**: it declares `GROUP`, `VERSION`, `CHANNELS` and
  `measure(n, edges, seed)`, draws its own randomness from the cell's seed and its own stream, and is keyed by its
  version and its own import closure (`probe_groups.group_fingerprint`). `probes/` is outside the frozen trees and
  outside the estimator's closure (`tests/unit/test_an_appended_probe_moves_nothing_frozen.py`), so appending a group
  moves no frozen source, no science fingerprint, no running study and no table cell.
- **A ledger file** is `calibration/ledger/<group>/<fingerprint>.jsonl`: one JSON record a line, each carrying the hash
  of its own canonical content and the hash of the line before it (the first, a genesis hash of the group and
  fingerprint). A rewritten or dropped line breaks the chain and `ledger.problems` names it; nothing is appended to a
  ledger that does not verify. A cell is measured once under a fingerprint; reading it again is an **attestation**
  (`kind: attest`, `of`: the measured record's hash, the host, the environment, the largest relative deviation, and
  whether the values are the same bytes). A new fingerprint is a new file: the old one is never touched, so every
  reading made against it can still be checked against exactly what it used.
- **The view** is, for each group, the records filed under the tree's current fingerprint for it. A **snapshot**
  (`ledger.snapshot`, `ledger_runs.view_snapshot`) names each group's fingerprint and two roots: `root`, a Merkle root
  over the record hashes (who measured what, when), and `content_root`, over each record's `values` hash (the cell,
  its family's fingerprint and its channels alone). A root is the set's and not the order's: two hosts holding the same
  records print the same root whatever order they appended them in. A reading that pins a snapshot can be checked
  later against the ledger, however much the ledger has grown since.
- **The table stays** what the gate, the score and the readings read. `tools/ledger.py from-table` files its cells in
  the ledger under the fingerprint that measured them, measuring nothing. An appended group has **no vote**: nothing in
  the gate, the score or a decision reads its channels until a criterion committed before its known answers says what
  they must be.

The first appended group is `quantum_walk` (`probes/quantum_walk.py`): a continuous-time quantum walk under the
degree-normalised adjacency of the largest component, from four starts, stepped by an exact Chebyshev expansion. Its
channels are `q_alpha`, the exponent of the walk's mean squared graph distance (2 is ballistic, a wave that travels),
and `q_decay`, the exponent of its smoothed return probability (the dimension on a clean lattice), each read from
4 pi to the time the walk reaches half the eccentricity, refused as `SATURATES_EARLY` when that span is under four.
Where `d_s` reads the spectrum alone, the quantum walk reads where the eigenvectors sit: on the ring and the square
torus the two agree (1.0 and 1.01; 2.0 and 2.08), on the Sierpinski gasket and a uniform random tree `d_s` reads 1.37
and 1.29 and the walk does not spread (0.00 to 0.03): a space that diffuses but does not carry a wave.

## The study bundle

One folder is one study, and the dex says what it found. Beside it stand two things that pass no verdict:

**How it ran** (`observability/study_operations.py`, contract `gsd-study-operations-1`, `GET /api/study-bundles`, the System
page's first box): the core hours in runs by size, in probe readings and given up, each given-up run's reason, the runs and
readings that stand failed by class with their laws, and the runs that ended in each of the last 24 hours, all from the
jobs and their attempts.

**The export** (`operations/study_export.py`, contract `gsd-study-export-1`; `POST /api/study-bundles/export`, the admin's):
a program of its own (`operations/helper_program.py`, which the dex's writer and its compares are too: marked by process,
host and start, so one that died is known), at the lowest priority, while the fleet runs on. It reads every row in one
REPEATABLE READ snapshot (`Repo.one_snapshot`), so every table is of the same moment, and says its step of six in the flag
`study_export`. A read that fails there fails the export and says why; an archive half made is never listed. From 1145 the
archive is written into the folder's `export/`, beside its dexes, with the seconds it took in the list (`var/reports/study/bundles/index.json`, `study_bundle.listed`);
while one is made the page tells the time left from the last one's steps and this one's pace (`study_export.timed`). **From 1147 the folder makes one by itself** (`study_export.keep`, a tick of the controller's pass, `ticks.OWN_LOG`): an hour after the last one of any kind, or twenty times what that one took where that is longer, and only once a run has ended since. Its row in the list says `by_itself`, and once it is in, the one made so before it is deleted (`study_bundle.drop_those_before`); one made by a press is left alone. A viewer sees the button greyed, with why. The web process serves the files the list names, from
`export/` or, for an earlier build's, from `var/reports/study/bundles/`, and nothing else under `/reports` (`study_bundle.found`). Its `evidence/operations.json` lists every video asked for, with how often it gave way (`study_operations.videos`).

**`study_<id>_<utc>.zip`** (`reporting/study_bundle.py`, contract `gsd-study-bundle-2`), every member a plain file:

* `study.json`: each campaign with its design, state, laws, simulations and, for a campaign of known answers, the folder's
  own verdict (`research/control_verdict.py`); `left_out` names the central laws' readings campaign and why; `files` lists
  the rest;
* `tables/` (`reporting/study_tables.py`, `*.ndjson.gz`, `README.json` naming each with its rows): a row per law
  (its regime, the law whole as `spec`, the folder's own score of it), per law and rung, per draw, per decision with its
  inputs (798), per seed and chain from each run's compact evidence in `var/blobs` (836: its final and peak edges and mean
  degree, its end, its moves and accepted moves, its work and its seconds in the engine), and the rows of `operations/rows.py`:
  runs, readings, zones, edges, classes and outcomes;
* `gates_ledger.json` (784), `focus.json` and `map.json` (the dex's work), `anchors.json`, the calibration table, the
  dashboard's own record;
* `evidence/`: `operations.json` (how it ran), `performance.json` (a run's time and memory by size, the occupancy, the
  slots that stood free), `schema.json`, `supervisor_tail.log`.

A bundle of before this (contract 1) held a folder a campaign with nine numbered reports; its tables read the same, and
`docs/agent/TOOLS_ARCHIVED.md` names the readers its reports need.

## Outside the fleet

The replication harnesses grow graphs with no database, campaign or fleet, and write a reading under `var/readings/`
that a build commits to `docs/readings/` and judges against a criterion committed before the operator's run:
`tools/replication.py` (paper 1, a published model in its own configuration space and moves, read by the instrument's
probes), `tools/replication_conrady.py` (paper 2), `tools/replication_konopka.py` (paper 3). They share the engine's
energy and the instrument's readings, never its decisions; the papers are cited by arXiv id and version in
`docs/RESEARCH_METHOD.md`, "The papers read".

**The damaged tori** (`research/damaged_torus.py`, gsd-damaged-torus-1, 924) ask what
the lattice law P1 does with a torus it is given damaged. Nothing of an engine is replaced: the engine a worker
resolves (`engine_registry.resolve_engine`) is called as a job calls it, with `given_start` and `more_given`
carrying edge lists, so one run of a seed holds the chain from empty and a chain from each start, and a start
may name the engines' own `kernel: local_walk`. A start is the plain torus with a share of its edges taken out
and as many put between random pairs, drawn from the size, the share and the seed. An end is read from the
checkpoint's block: the edges that differ from the torus by label, its energy beside the torus's
(`engine.configuration_energy`), its squares and nodes of degree 4, and where asked the probes
(`research/chained_family.read_graph`). `checks` holds the criterion's nine predictions over the medians and
names each place one fails.

**The mender screen** (`research/mender_screen.py`, gsd-mender-screen-1, 926) asks of
every law a dex parks as a keeper whether it mends a lattice or only keeps one that is whole. `keepers` takes
them from a dex by the dex's own classing (`observability/conditions.class_of`, role `keeps`), each with the
lattices it keeps; `lattice` is the start's own graph (`measurements/starts`), `rewired` the same with a share of
its edges taken out and as many put between random pairs. A run is the engine a worker resolves, called with
`job_limits`: the survey's cap of mean degree and its work budget for a seed (`job_creation.one_shot_policy`), so
a start that fills ends at the cap and a run the budget stops is read where it stopped, or not read when its
damaged start never began. An end is read by label against the lattice and against the whole start's end under
the same law and seed, since a keeper may move its lattice's edges and still keep it. `classed` gives one of
seven words on the medians in a fixed order; `judged` counts them and holds the criterion's four predictions.
Nothing is written to a folder.

**The healing screen** (`research/healing_screen.py`, `tools/healing_screen.py`, gsd-healing-screen-1, 940) asks
the same of every zone's central law, at all six lattices whether the dex says it keeps them or not, at a light
and a heavy damage, and ranks the laws by it. `central_laws` takes each zone's central law of a dex with its spec,
its found class and what its starts end as. `run_law` is one call of the engine a worker resolves, under
`job_limits`: the chain from empty, the lattice whole as the given start and one damaged start a damage as further
given starts, so each damaged start is held against the same whole end; a damaged start's chain is the chain it
would be alone. `at_damage` flattens a run to the mender screen's record at one damage, so `rows_at` gives the
mender screen's words, and an eighth, `fills`, where the whole start ends at the cap or holds more other edges than
half the lattice's own. `ranked` gives each law points by its words (mends 4, clears 3, eases 2, frozen 1) and
orders them; `judged` holds the criterion's six predictions. Nothing is written to a folder.

**The clearers run longer and larger** (`research/healing_longer.py`, `tools/healing_longer.py`, gsd-healing-longer-1,
941) take the pairs of a law and a lattice that the healing and mender screens found clearing a damage (`chosen`,
from their judged readings) and run them again, by the healing screen's `run_law` and words, in arms of a size and a
length named by the criterion. `cells` gives each arm, pair and damage its word, how far it ends of the damage put
and whether that is nearer the lattice than the damage put it; `before` holds what the two screens read of the same
pairs, set beside; `judged` holds the criterion's six predictions. Nothing is written to a folder.

## What the fleet does that the sections above leave out

* **It finds its own size**, up to one worker per physical core: it aims at 75% host CPU, learns what one child costs
  the host, gives back what is over above 83%, and keeps the lesson for the next start. An explicit `--workers N`
  holds N: the ramp's floor and ceiling are both N (843; before, N was only where it started, its floor 1). Every simulation attempt
  records the host load around it, its moves per CPU second, its core and its die.
* **Its worker count changes while it runs** (846, `scheduling/worker_count.py`, its `tick` in the run loop, the
  System page's Workers panel, the Campaigns manage route's `fleet_workers`): a count the operator sets, from 1 to one
  a hardware thread within the connections the folder's PostgreSQL was sized for (`compute_worker_most`, never below
  the run's own ceiling), is the flag
  `compute_worker_target`, read by the supervisor every half second. The ramp stands aside while it is set. A lower
  count stops the executors above it at once: each is sent SIGTERM, its child saves the seed where it is and the rung
  goes back to the queue uncharged (`release_job`), a slot that stays resumes it from the save, and an executor that
  has not ended within the stop grace is killed. A higher count restarts held executors once they have ended and starts
  new ones. Cleared, the count goes back to the ramp and every held executor starts again. A pause and a resume keep
  the held ones held.
* **The loops rest**: a wait consumes every notification waiting, the controller wakes only for finished work and the
  pause switch, and a loop that finds nothing doubles its rest.
* **Nothing a run starts outlives it**: a process dies with its owner however the owner ends; `run` and `serve` drain
  on SIGTERM and SIGHUP; an archive carries its name only once verified.
* **A start cancels the probes it takes for a crash's leftovers** (`repo.cancel_superseded_analysis_work`,
  `scheduling/recovery.superseded_analysis_keys`), after it queues again every finished run's probe
  (`repo.ensure_analysis_queue`, which brings back a cancelled one): a seed's shorter run where a longer one of it
  exists, and a rung's seeds past the attempts its campaign's spec allows (`max_seed_attempts_for_rung`). A push
  campaign's rung allows every seed the push bought (897): the push buys as many as there are workers, past its copied
  spec's ceiling, and 896's start in 178 cancelled seeds 8 to 15 of G73's 262,144 so, the same 8 again at every start.
* **A law left running with no work under a stop is decided again** at every start (`operations/stranded_laws.py`),
  for a folder an older build left so; since 786 a buy that makes no work is recorded with "decide again" itself.
* **An anonymous viewer's cost is bounded** (742). The web process streams files and the API's answers in 1 MiB
  pieces, with their length, at most two over 4 MiB of each kind (files, API answers) at once; a third is told 503
  with `Retry-After` (`services/web/streaming.py`). The API writes a MiB at a time too, waiting as long as the web
  does (60 s a write), so a large answer goes at its reader's pace. It reads and drops any body a request declares, so
  a kept-alive connection is never read out of step, and refuses one over 1 MB or without a length, closing the
  connection. In the API every read that walks the database or the disk takes a dashboard database slot
  (`GSD_DASHBOARD_DB_CONCURRENCY`, 4; `services/api/dashboard_limit.py`, `Slots`), waiting at most half the time
  its asker has left (1 s without a deadline) before answering 503 retryable. **The slots are held only for the work**
  (1035): the answer is kept, the slot freed, then the answer written (`within`, `answering_later`), so a slow reader
  holds none. **The operator's actions have a lane of their own** (`capacity.View.control`,
  `GSD_DASHBOARD_CONTROL_CONCURRENCY`, 2): the study bundle's make and pause wait up to 10 s there, never behind a
  viewer. **Every read carries its deadline**: the web proxy stamps when it stops waiting (`X-GSD-Deadline-At`, its
  route's timeout less 0.25 s); the API answers work past it 503 `LATE` before opening the database, and sets the
  statement timeout to what is left (`db.connection.STATEMENT_TIMEOUT_MS`, a context variable `_open` reads), 30 s
  for a read with no deadline. **What holds the dashboard** is `GET /api/capacity` (`services/api/capacity.py`,
  `gsd-capacity-1`, drawn on the System page): each slot pool with its holders, their routes and ages, its waiters
  and refusals, the request threads, the event streams, the shared answers, what is being rebuilt, and the web
  process's connections. Both servers queue 128 connections at the door. The campaigns overview's first scan of a
  study runs once, apart from every page and under the fleet's statement timeout (`campaign_manager._gathered_once`):
  every asker meanwhile, the first too, is told at once that the study's counts are being gathered (503, retryable).
  **A viewer reads snapshots** (1036, `services/api/snapshots.py`): a `Shelf` keeps each product built by one
  producer at a time (the batch overviews), serves what it holds with its age however many
  ask, starts one rebuild when an asker finds it older than its age (a page's tick for an overview, or four times what the snapshots of the
  campaigns at work took together where that is longer, 16 s at most: `freshness.rest_seconds`, 1122; 15 s for
  the System page's memory ledger, 1037), each rebuild taking a viewer slot like any read, the overviews at most the slots less one at once
  (`turns`; a rebuild waits 60 s for its turn and one that waits longer is let go, not failed), so a page and the
  other shelves always find a slot, and keeps the last snapshot with its error when a rebuild
  fails; the first asker of an empty shelf waits up to 5 s for its first build. An operator's action marks every shelf
  old. A shared answer (a law's structure and curves, the gate, names, fleet order) is served old, up to 10 minutes,
  while one rebuild runs behind it (`AnswerCache.answer(behind=...)`); a reading marks it old rather than dropping
  it. **The dashboard's database connections are pooled** (1036, `db/pool.py`, `psycopg_pool`): within a viewer's
  request, a shelf's rebuild or the control lane (`db_pool.borrowing`, a context variable `connect_database` reads), a
  `Repo` is lent a connection of `DashboardPool` (`GSD_DASHBOARD_POOL_SIZE`, 12; 32 may wait 2 s, the rest are
  refused, retryable), its session set once (application `gsd-dashboard`, lock timeout 1 s, statement timeout 10 s)
  and its statement timeout set again to the asker's on each loan; its `LISTEN`s and advisory locks are cleared when
  it is given back, and a connection the server ended is replaced. The event streams (`db_pool.apart`), the fleet and
  the API's other threads keep connections of their own. The web process answers with Nagle's algorithm off, so a
  kept-alive connection's answer is not held 40 ms for an acknowledgement, and holds 256 connections at once (64
  before 1036), so a room of browsers keeping theirs open does not stall its door. **A full door refuses at once**
  (1037, `services/door.py`, the web's and the API's one bounded server): a connection that finds no thread free
  within half a second is answered 503 with `Retry-After: 2` and closed, counted on `/api/capacity`, where it waited
  in the accept loop before. **Answers go compressed** (1037, `streaming.compressed`): a JSON, text or script answer
  of 1 KiB or more to a browser that takes gzip, its revision made weak (`W/`), which the API reads as the same. Since 1044 an answer above 4 MiB, relayed
  from the API or a report file, is compressed as it streams to a browser that takes gzip (`streaming.copy_gzipped`,
  level 1), chunked, its large-answer slot held for a tenth of the bytes.
  **A folder's dex is written in a process of its own** (1039, `operations/dex_writer.py`, `dex.started`): the
Dex page's press and the controller's hourly turn start it and go on; its claim (`dex.WRITING`) names the process
(pid, host, start), so a claim whose process is gone is free at once (`dex_writer.gone`, `dex.ended_unfinished`),
and it says the part of its step it is in (`dex.part`). Until 1039 the page's press wrote in a thread of the API
process and the controller inline, the claim naming no process and lapsing after four hours; since 1041 such a claim
holds nothing (`dex_writer.names_no_process`): with no process to ask, it is set aside at once and said as a write that
never finished, so a claim a build before 1039 left in the folder's database no longer holds every write for four hours.
The first step is `dex.OWN_PARTS` parts (1044), each said as it starts and timed as it ends, the claim carrying
`parts_done` and `parts_of` so the bar moves through them; `dex_written`'s `parts` and the dex's `took` keep the times;
a dex is read from disk once in a write (`read_part`, kept by path, size and time on `_PARTS.read`).
A law a folder or a merge holds back
travels whole (1042, `dex_export.held_laws`): `held_back.held` names each with its spec, code, source and why
("cannot run here: ..." from the dex check's `cannot_run`), a dex read in hands its list on, and the page's
record of a write keeps them without their specs (`dex.held_said`). In the chain rows `certified`, `refused` and
`seed_ended` are the seed's verdict, the same on each of its chains; `held_back` and `held_by` are the chain's own.
  **The dashboard measures itself** (1039, `services/dashboard_record.py`): the door times each request it answers
  (from the request read to the answer sent) by route, its ids taken out; each process writes a row a minute (CPU in
  cores, resident memory, threads, its door, and each route's count, 4xx, 5xx, median, p99 and slowest), the web's
  rows handed to the API on the loopback call that carries its import set, both kept in
  `var/log/dashboard_record.jsonl` and carried once by the study bundle; `/api/capacity` sums the last hour and the
  System page says it. **The reports' status is steady** (1039, `Shelf(steady=True)`): asked within its age it is
  rebuilt when due, so its database work does not depend on how often viewers ask. The admin token is the run's (`services/api/admin_link.py`, 853): `GET
  /api/access` tells a page whether its link is this run's, an earlier run's or none, and refusals are counted and
  said on the services' console at most once a minute. **The door** (985): a request's token is judged once
  (`AdminLink.judge`, held on the handler for that request) and the answer says how it was taken, `by` the link or
  the passphrase; a token that is neither waits `request_policy.WRONG_TOKEN_WAIT_SECONDS`, one at a time, and while
  it waits nothing but this run's link is judged (the others answer `busy`, which a write turns into a 403 that says
  to try again); the web process gives a request that carries a token that much longer before it calls the API
  unavailable. The passphrase's file is looked for in the folder and then above it (`admin_link.files_above`). In
  the pages the door is one block of `resources/ui/system.js` (`DOOR`): it reads a token from the address or from
  what the browser or the tab keeps, offers it on the one request that asks, and only then lets `headers()` carry
  it; the law page and the report pages take theirs from it. A request without the admin token (or the study runner's
  internal one) sees a fault's where, when and first line, never its traceback or a worker's stderr, and not the
  services' console (`services/api/admin_view.py`); since 748 its 500 says only "internal server error" and its
  request id, whatever address it comes from (a proxy on the same host names no client), and a read writes nothing. A
  law's structure and the gate are computed once for many readers (748, `services/api/answer_cache.py`): an answer is
  kept by the database, the campaign and the law for 30 s, at most 64 of them, one computation for readers asking at
  once, which alone takes a slot, the others waiting for it until their deadline and holding none
  (`dashboard_limit.cached`, 1035), and the gate's own writes drop its answers at once; the rows they read are written all the time, so the answer
  is withdrawn on its own age rather than keyed by them.
* **A landscape is built again only when what it reads was written** (829). Every page asks for the landscape's meta
  every four seconds and when the stream says it was built, and from 16 s old (`DASHBOARD_LANDSCAPE_TTL_SECONDS`) a batch's landscape is due; before it starts
  `services/api/landscape_worker.py`, the API reads the landscape's inputs (`services/api/landscape_inputs.py`): the
  write counters PostgreSQL keeps for every table the landscape reads (`pg_stat_user_tables`, inserts, updates and
  deletes; `TABLES`) and a digest of the score boards in `control` (`law_scores:`), in one short query. The worker
  records them in the landscape's meta (`inputs`); when they are the same at the next look, the landscape is kept and
  its age reset, and no worker starts, so a finished study's open dashboard starts none. A write is seen within the
  statistics' flush (about 10 s at most), and so at the next look after it; the API's own writes (the workers' import
  records, its heartbeat) are in tables it does not watch. Inputs that cannot be read build the landscape as before.
  `tests/integration/test_the_landscape_s_inputs_postgres.py` holds `TABLES` to every table a landscape build reads.
  **Since 954 a study's batches go on by themselves**: the study scope (`services/api/study_scope.py`) built one
  batch per request of the page, and the page asked every 0.5, 1, 2 then 4 s, so a fresh study of 13 batches took
  51.6 s; now a batch written starts the next one due, and the last one the merge, at once, while a page has asked for
  the study within `FOLLOW_SECONDS` (`Scope.batch_done`, from `_refresh_landscape`), and Home asks again within half a
  second when a batch has come, two seconds at most (`LAND_PENDING_MOST_MS`). A batch with no law read builds without
  the calibration table's control reference, whose fingerprints parse the probes' source (about 1 s a batch). The 13
  batches take 5.6 s in the sandbox.
* **One server holds a folder's data** (748). PostgreSQL's own lock (`postmaster.pid`) reads PID 1 in the server's
  namespace and takes any other PID 1 for stale, so the folder's lock is `instance/postgres/server.lock`: an exclusive
  `flock` the start takes and hands to the server, which holds it as long as it lives (`operations/server_lock.py`,
  `tools/postgres_instance.py`). The database watchdog (`services/db_watchdog.py`) reads the same lock and the log its
  record names.

## The blockers: where the tree has no room

Measured on this tree (bytes by `wc -c`, lines as `tests/unit/test_size_ratchet.py` counts them). Its bounds: 100 KiB
(102,400 bytes) a file and 400 lines a function, past which only the allowlisted go, each under its own ceiling. A
build that grows past one moves code out first or raises the bound and says so in its notes (`docs/ROADMAP.md`,
"Standing constraints").

* `main.py`: 128,030 of 130,000 bytes; `_cmd_run_locked` 640 of 655 lines. Move something out before adding
  (`operations/study_design.py` is the model).
* `engine/engine.py`: 63,161 bytes; `run_chain` 350 lines. A new engine concern goes in a module or helper of its own
  (`engine/summaries.py`, `engine/chains.py`, `_declared_start`), a new way of moving in a class beside the chain
  (`_LocalWalk`), the parity lane holding both engines.
* Full: `services/worker/main.py::run_one` (427 of 440), `services/analyzer/main.py::run_analysis_job` (384 of 400),
  `scheduling/campaign.py::_validate` (389 of 400).
* The repository: a method goes in the `db/repo_*.py` part whose tables it touches (largest `repo_analysis.py`, 57,100
  bytes), a new family of queries in a module of its own (`db/share_floor.py`).
* The API: `services/api/main.py` is the server and handler (73,168 bytes; `build_handler` 1,085 of 1,085 lines,
  the generic reads in `Handler._read`, the snapshots in `snapshots.py`), `host.py` the host's sensors, `fleet_snapshots.py` the fleet's and database's, `overview.py` the
  overview (65,956 bytes; `build_fast_overview` 507 of 520). A route goes through `services/api/readings_route.py`.
* `tools/replication.py`: 45,645 bytes. A paper goes in a module of its own (`replication_conrady.py`, 39,440;
  `replication_konopka.py`, 24,743) that imports the harness's `instrument`, `parse_sizes`, `_meets` and
  `render_verdicts`, so every paper is read and judged the same way, with its own runs where its protocol is. The
  `instrument` reads the four probes with `estimators._measure_graph`, a few seconds a graph. Paper 3's chain
  (`replication_konopka.exchange_delta`, held equal to the whole recount by a test) is about 0.1 s a move at a cutoff
  of 20 on a random cubic graph, 7 ms at 16: a larger chain is hours, not a new method.
* JavaScript and HTML are outside the ratchet: `resources/ui/app.js` (243,346 bytes, `tests/ui/dashboard_smoke.js`), the
  law's page `resources/ui/candidate.html` (150,035, `tests/ui/candidate_smoke.js`, `tests/unit/test_two_chains.py`,
  `tests/unit/test_every_chain_is_shown_alike.py`) and `resources/explorer/explorer.js` (143,832,
  `tests/ui/explorer_check.js`, in the release lane, about a minute). A page's new part is a function beside its
  section's others (the law page's `tc`, `ss`, `fs`, `ec`, `cv`); a dashboard panel that reads one campaign names it (a
  `campaign-scope` span whose id joins `CAMPAIGN_SCOPE_IDS`).
* **A rule that reaches a running study.** A campaign is never edited, so a new rule reaches a study only through what
  its campaigns already declare (as `engine.policy.every_chain`) or through `RULES_REVISION` (649), whose move decides
  their held and parked laws again (`docs/DECISIONS.md`, "When the rules move"). A decision replays from its recorded
  inputs (`inputs.starts_reading`, `inputs.chain_order`) under its own revision (before 602, its own tie-break); a
  replay whose facts differ names each fact that differs with both values (745, `decisions/replay.facts_differ`). A next
  rule does one or the other and moves the freeze deliberately (`python3 tools/science_freeze.py --write`, saying so).
* **What the snapshot keeps is declared**: metrics lose `snapshot_rows.UNREAD_METRICS_SECTIONS` and keep of `descent`
  each chain's `final_energy` alone (742: the starts' reading's `lowest_energy` reads it), a job's spec keeps
  `snapshot_rows.JOB_SPEC_READ`, so a report reading a let-go path reads nothing. `tests/unit/test_report_audit.py`
  records what the reports read of real rows (the unread list empty and only shrinking);
  `tests/contract/test_snapshot_rows_drop_their_text.py` lists the modules that may name a let-go section. A report
  that starts reading the measurements joins `BUILT_BEFORE_THE_CHILDREN` (a test holds the two equal). A collector
  change that adds or drops a snapshot part writes the fixture again (`GSD_WRITE_REPORT_SNAPSHOT_FIXTURE=1`,
  `tests/integration/test_reports_read_no_raw_text_postgres.py`).
* **The streams are declared**: a rule the engine can write that `decisions/gates.STREAMS` does not declare, or one it
  writes nowhere, fails `tests/unit/test_gates_map_is_current.py`; a new gate, rule, refusal or evidence table redraws
  the map (`python3 tools/gates_map.py`).
* **What is pinned.** Every committed criterion, design and run of a past study, by its hash
  (`tests/fixtures/committed_readings.json`, `tests/unit/test_committed_readings_do_not_change.py`); and
  `research/degree_prediction.py` and `research/degree_prediction_extended.py`, held to their parsed code
  (`PARSED_AT_709` in `tests/unit/test_the_extended_predictor.py`): no change to the program without a new predictor.
* `research/phenotype_rebuild.py` builds extension rung states from an empty history: fix it before a report reads
  rebuilt phenotypes.
