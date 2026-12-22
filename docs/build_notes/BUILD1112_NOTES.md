**Type: the handover build: the stall record says why each waiting seed was not taken and what each idle slot last tried, in shadow; the roadmap in groups and the operator's three new ideas written down; nothing a run claims, scores or decides changes, and no output of a law moves.**

# Build 1112: why seeds wait while slots stand free; the handover

On the operator's word of 2026-12-20 12:54: "make 1112 and also make it the handover build because it seems like until all dex results
are in, there isnt much left to do, so might as well focus on doing a clean proper handover at the same time". "Make 1112" takes the first
option of the reading of 11:48: extend the stall record so that the next dip names its cause.

## Why the waiting seeds were not taken (in shadow)

What the reading of 195's bundle of 11:43 left open: two stretches of free slots on 1111 (07:19:30, 89 s; 07:48:57, 479 s, 1.05 of 75.4
slot-hours over 4.71 hours) with all 1,690 waiting seeds at N=65,536 and claimable by the size rule, the scheduler giving 15 to 16 slots to
runs, no pause, no memory hold, no deferral, no busy backend, every slot's heartbeat saying it worked nothing, and all 16 slots filling at
once at 07:56:56. The cause lies in the claim, which 1109's record did not see.

- **The compute report's check made general** (`db/repo_campaigns.queued_simulation_claimability`): with no campaign it reads every
  campaign, and each queued seed gets the first clause of the claim (`db/repo_jobs.claim_job`) it fails, in the claim's order:
  `campaign_inactive`, `workers_target_zero` (new), `candidate_terminal`, `next_attempt_future`, `smaller_size_open` (new: the claim's
  `SMALLER_SIZES_ENDED`), else `claimable`. Before 1112 the report counted the seeds of the last two clauses that are new as claimable;
  its reading line says so. No new mechanism: the one check, made fleet-wide.
- **Each stall moment** (`observability/fleet_stalls.py`, `gsd-fleet-stalls-2`) carries those reasons by size (`waiting_by_reason`),
  the fleet's mode and the campaigns the slots are offered (`offered`, from `operations/modes.here` and `worker_allocation(claimable=True)`),
  and each slot's last try from its heartbeat (`tried`). A read that fails is kept apart in the moment (`{"unread": ...}`) and the database's
  transaction rolled back, so the moment 1109 would have written is still written.
- **What a slot tried** (`services/executor/main._run_simulation_once`, `services/worker/main.claim_simulation_for_owner`): the executor puts
  in its heartbeat's detail what it last did and when: the seed it took and how (a pressed seed, a seed of the N-push, a seed), or why it took
  nothing (the scratch short with its reason; the N-push leaving no other campaign; no active campaign in the mode; no offer gave a seed, with
  the offers and campaigns tried and whether a memory hold stood; deferrals for memory and the size below which none was smaller). The claim
  itself is unchanged: the same calls in the same order, each exit naming itself in a dict the caller may pass.
- **The summary and the reader**: `fleet_stalls.summary` counts the moments of each reason with the most seeds under it, what the idle slots
  last tried, the fleet's modes, and the moments recorded before 1112 apart; `tools/fleet_reading.py` prints them under "Slots standing free
  while seeds waited".

Applied to 195's folder it records only; nothing claims, schedules or decides by it. It costs the restart (45 s of free slots at 1111's).

## The handover

- `docs/agent/HANDOFF.md` says where things stand on the afternoon of 2026-12-20, what the bundle of 11:43 held, what this session's builds
  did, what it taught, and what waits on the operator; `docs/WHERE_WE_ARE.md`, `docs/agent/NEXT_BUILD.md` (1113 waits for their word, what a
  bundle on 1112 is read for) and `docs/HISTORY.md` (their word of 12:54) with it.
- **The roadmap in groups** (`docs/ROADMAP.md`, "Planned builds, in order"): A finishing 195 (its final reading; the cause of the dips; the
  readers 1110 did not hold), B pictures, C science after 195, D the paper, E upkeep, F parked. The order inside A is set; the rest, and the
  three questions it raises (which group next, directed graphs kept or parked, which parked ideas close), wait for their word. Nothing was
  dropped.
- **Three ideas of theirs, a file each** in `docs/roadmap/`: `pictures/the_film_of_a_run.md` (a new area of the tree), and in `science/`
  `the_fewest_edges_a_space_needs.md` and `the_first_laws_read_again.md`.
- **Their older code kept** in `docs/origins/`, byte for byte, as `.txt`: the engine of the Relational Reality archive of 2026-01-25 (sent at
  13:09), and the renderer and film maker sent at 12:54.

## The old renderer, read

Done here at 1112 in a scratch environment outside the tree (numpy, scipy, networkx), on the eight frames of E4D1 the operator sent
(N=3,201, seed 0) and on random graphs with each frame's degree counts (the configuration model, loops and repeats dropped, seeds 1 and 2),
through the renderer's own `FastMDS` (100 landmarks, seed 42):

- Each frame's mean degree, recomputed from its histogram's counts, is the one in its title (0.7991, 1.0978, 1.7113, 2.1481, 2.8847,
  2.9403, 3.0753, 3.1153); at the last frame 2,832 nodes have degree 3 and 369 degree 4.
- **The runs of equal eigenvalues in the landmark spectrum are landmarks in other pieces.** On the random graphs: at the degrees of
  iteration 4,795,316, 681 pieces, 28 landmarks outside the largest, runs of 19 and 18 equal eigenvalues (E4D1's frame: 20); at 8,975,572,
  201 pieces, 5 and 6 landmarks outside, runs of 2 and 4 (E4D1's: 18); at 13,845,108, 61 pieces, 1 landmark outside, no run (E4D1's: 9);
  at the end, 1 piece, no run (E4D1's: 2). So E4D1 kept far more of its nodes in pieces apart from its largest than a random graph of its
  degrees, to its last frame.
- **E4D1 is much longer than random.** The first two MDS axes hold 39.9%, 40.0%, 36.4% and 41.1% of the spread in its last four frames;
  on the random graphs 17.4% and 19.5%, 15.9% and 15.8%, 11.5% and 11.5%, 10.1% and 10.8%.
- **The spectral panels show whichever vectors the solver found**: on the random graph of 8,975,572's degrees the Laplacian has 201
  zero eigenvalues and the solver, as the renderer calls it (smallest magnitude, 4 vectors, tolerance 1e-3), gave back 0, 0.171, 0.180,
  0.183.
- **UMAP's distance put neighbours apart**: on the random graph of the last frame's degrees 4,978 of 4,981 edges join rows of cosine 0
  (1 triangle).
- **The fewest edges a space needs**: the cubic lattice with each node a ring of six has every degree 3; with each of its edges cut m times,
  its mean degree is 2 + 6/(6 + 3m) (built: 3.0000, 2.6667, 2.4000, 2.2222 for m 0, 1, 3, 7), and its ball growth, fitted over the middle half
  of its radii on periodic graphs of 24,576, 15,552, 15,000 and 13,824 nodes, has exponents 3.24, 3.16, 3.04 and 2.92.

## The first film, read

Law 334ee9a54f99 run again here from empty at N=1,024 on seed 15 (`engine.run_simulation`, resumed stage by stage to 7,680 sweeps), its
graph drawn at each stage and dropped: its end is its record's (1,029 edges after 7,864,320 moves; pieces of 1,006, 9 and 9; the largest
with 996 nodes of degree 2 and 10 of degree 3). The share of edges kept from one stage to the next: 6.1% (sweeps 11 to 12), 10.6% (48 to
50), 1.1% (248 to 259), 0.4% (1,273 to 1,326), 0.0% to 1.0% in the last tenth (3,995 to 7,680). Its energy reads degrees alone, so every
swap is free and, at zero temperature, kept; the wiring is drawn again every few sweeps. What a film of a run must say beside its
pictures: `docs/roadmap/pictures/the_film_of_a_run.md`, "The first film".

## Tests

- Added: each waiting seed under the first clause of the claim it fails, fleet-wide and for one campaign, what is said claimable being
  exactly what the claim takes, the worker's reason when no offer gave a seed, and a moment recording the reasons and the offers, against
  PostgreSQL (`tests/integration/test_a_stall_is_recorded_from_the_folder_s_own_database_postgres.py`); the summary of reasons and slot tries
  with a moment of 1109 counted apart, the executor's heartbeat saying what it tried, and the fleet reader printing both
  (`tests/unit/test_slots_standing_free_while_seeds_wait_are_recorded_with_what_held_them.py`).
- Changed: a slot's record carries `tried`; two fakes of the claim take its new argument (`test_a_full_scratch_is_not_a_laws_failure.py`);
  the roadmap's tree has the area `pictures` (`test_the_roadmap_is_a_tree_of_files.py`).

## Verification

5728 passed, 41 skipped in 1949.61s (3 lanes at once); the capacity lane, alone after it: 6 passed in 182.98s (0:03:02)
