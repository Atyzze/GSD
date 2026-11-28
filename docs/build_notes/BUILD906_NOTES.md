# Build 906: a seed and its probes one unit of work, the ladder's stops in four kinds

**Type: a fleet and page build on the operator's word of 2026-11-28 14:00**, made on 905. It needs a restart of the
fleet: apply 906 with one. No score, kind, gate, decision or probe reading of any law moves; no frozen source, no file
under `scaleflow/`, the engines or the schema.

## What the operator asked

On 904's fleet ladder: "we tie them always right after evolving a seed. so that there is never any gap [...] because
one without the other is useless. They belong in one container, in one object", the probing lane's running and queue
columns removed; and of the laws stopped by rule, "if we make a selection of 4 different kinds of stopping and their
numbers, which 4 would give us the most interesting overview?"

## How it stood

A seed's run ends by writing its raw envelope and, in the same transaction, its row in `analysis_queue` with its
`producer_job` (`Repo.commit_job_result`). Any executor slot then claimed it in the queue's order, the slots split
between runs and probes (`executor._role`): a seed grown could wait behind other work before it was probed, and the
fleet ladder carried a lane of its own for probes, running and queued.

## The criterion, set before the change

* The executor that grew a seed claims that seed's own probes at once, before any other work, ahead of the queue's
  order; a second claim of it finds nothing; the queue keeps the rest in its order.
* Where the executor stops or its scratch is short, the seed's probes stay queued for any slot, as before.
* The ladder has no probing running or queue column; its running counts the laws with a seed evolved or probed.
* Its stops are four kinds and their total, the rules of each kind named in the header; a rule of none of them counts
  in the total alone.

## What changed

1. **One unit of work** (`services/executor/main.py`, `_probe_what_it_grew`; `services/analyzer/main.py`,
   `claim_analysis_for_owner` and `process_new` with `producer_job`; `db/repo_analysis.py`, `claim_analysis_job`'s
   `producer_job`): after `worker.run_one` the same executor claims the probes of the job it ran and runs them before it
   claims anything else; the log says `probed_where_grown` or `probing_left_to_the_queue`. The queue and the slot split
   stay for what that leaves: probes after a stop or a short scratch, a probe retried, and graphs probed again when the
   probes change (a new analysis version), without growing them again. Making the two one kind of job in the schema
   would touch admission, recovery and the reports for no change in what runs.
2. **The ladder** (`resources/ui/app.js`): the probing lane's running and queue columns gone; the evolving running
   counts the laws with a seed evolved or probed, its bar both; the stops as four kinds (`STOP_KINDS`):

| kind | the rules |
| --- | --- |
| broke it | empty, too dense, disconnected, no giant component: the law destroys the graph |
| no dimension | no finite dimension, nothing read, no steady chain, the starts alike or apart with no shape held, d_s never settling, not promising |
| known | kept its lattice shape, repeats a known result |
| out of reach | over budget, memory ceiling, cut, failed, the deep lane full: what the fleet can afford, not the physics |

## What it does not do

* **One job kind in the schema**: the two tables stay; the unit is the executor's.
* **The selection's own table** on Home ("Which laws") keeps its rule columns, a rule each.

## For the operator

* Merge #44 to #48 in order; apply 906 to study 178 with one restart of the fleet.

## Acceptance, line by line

| the acceptance | the test |
| --- | --- |
| the worker that grew a seed claims that seed's probes ahead of the queue; claimed once; the queue keeps the rest | `tests/integration/test_a_seed_is_probed_by_the_worker_that_grew_it_postgres.py` |
| the executor probes what it grew before it takes new work | `tests/unit/test_a_full_scratch_is_not_a_laws_failure.py` |
| no probing running or queue column; the stops in four kinds and their total, starts alike under no dimension, empty under broke it | `tests/ui/dashboard_smoke.js` |
| the full lane green | the Verification below |

## Verification

4304 passed, 41 skipped in 1230.43s (3 lanes at once)
