**Type: the fleet's hours. A stop is quick and leaves nothing in RAM, no run is stopped for one that cannot start, one slow law no longer holds a whole dex, and a told time counts the seeds that still run. No reading of a law moves.**

# Build 1145: where the hours of 198 went

The operator, 2026-12-24 02:02, sent 198's log and dex, a stopped fleet's last lines ("scratch, kept for 10 minutes??? noooo ... immediately start that process when a shut down is initiated") and a law's page that said 48 s beside a seed
3 h 35 min into its run. The log was read first. It holds 132.6 core hours, and 74.5 of them were given up.

## What the log says

- **25,431 runs gave their slot away, 36.7 core hours, nearly all between 18:00 and 21:20 on 2026-12-23.** Law `a283415b` had two chains at N=64 left. The dex's 5,544 runs at N=256 stood behind them, so the workers took the blind draw; each blind run was then stopped after
  about four seconds for the dex's waiting runs, which no worker could take, and the freed worker took the blind draw again. 420 runs went round so, up to 165 times each.
- **Then that law had all sixteen workers**, from 21:21 to 23:08: 21 longer chains at N=256, half an hour to two and a half hours of work each by the end of the log and none ended, while 3,432 runs of the rest of the dex at N=1,024 waited.
- **In the last hour thirteen workers made films** of two laws written by hand, each film run on to its chain's end, and three ran the dex. That is as it was asked for (a film takes the next free slot); it is said here because such films now take hours.
- **`a283415b` at N=64 ran up to 4 h 39 min a chain and a billion sweeps**, not the 6 to 12 minutes this session had said. It stood on its lowest energy for nearly all of it: the old certificate asks for independent samples, and a graph that does not
  change gives none. Under 1144's rule the same chains end after 4 to 33 million sweeps: random seed 2 after 4.1 million (1,043 before), bcc seed 2 after 8.2 million (544 before, and cut), fcc seed 2 after 4.1 million (1,044 before).
- **198 against its criterion**: W1, W2, W4, W5 and W6 hold so far, W3 and W7 fail. **W3 fails by its wording and not by the proof**: of the lattices the 13 laws lock, the 51 runs that moved are all at N=64 and 256, where the small torus closes on itself
  and the calculation already said "not locked at this size"; of the 123 runs it called locked none moved. W7 fails on V5 alone: 30 of 24,050 readings of `a283415b` at N=256 name no one run, because its runs there had not ended.

## What changed

- **A stop leaves nothing behind.** The scratch is moved to the folder's disk as part of the stop and its holder ends; there is no wait. Only a fleet that was killed leaves its holder to do it, after one minute in place of ten. The next start moves everything
  back, as before.
- **A stop takes seconds.** A worker that made a film or swept a law's limits could not hear the stop inside one long engine call: thirteen of them kept the last stop waiting for 132 s, until they were killed. Such a worker now ends within two seconds; the
  film or the sweep is taken up again at the next start. A run whose state must be written still gets its time, and the stop says how many it waits for.
- **A run gives way only to one a worker could take now**: one that waits for a smaller size of its own no longer counts. And when every worker gave its slot within a minute and nothing started for it, nothing more is stopped.
- **The dex's next size goes before the blind draw.** A worker with nothing to take at the open size takes the next one. One slow law holds nothing else back.
- **Chains run longer than their size's first run take no more than their share of the workers** (a quarter as it comes, the same share as "Chains carried on to their end"), while anything else can be taken.
- **A told time is a mean and counts the seeds that still run.** A seed past the mean is told to go on as long again as it has gone. The law's page writes `≥` before a time with seeds still running; the dex's end is never told before its longest seed's.

## What it does not do

- The refusal-free engine for the quiet phase, a named and swappable random source in every record, and the base assembly engine for every term are 1146's and 1147's (`docs/agent/NEXT_BUILD.md`).
- It does not bring back the hours of 198. Over a folder of 199 begun on 1144 it goes on where the folder is; nothing is redone.

## Code

- `operations/let_go.py` (new), `services/executor/main.py`: a worker that holds nothing ends at a stop. `operations/scratch_namespace.py`: `release`, `release_line`, `release_said` in place of `release_when_empty`. `operations/startup_reaper.py`: `wait_until_gone`.
- `scheduling/longer_runs.py` (new), `db/repo_jobs.py`, `scheduling/pressed.py` (`waiting`, `resting`), `scheduling/work_groups.py` (`blind_apart`), `services/worker/main.py` (`offers`).
- `operations/run_times.py` (new), `operations/start_costs.py` (`gsd-start-costs-8`), `operations/eta.py`, `operations/push.py`, `operations/dex_groups.py`, `operations/zone_live.py`, `resources/ui/candidate.html`, `resources/ui/map.js`.
- Tests: `test_a_worker_lets_go_of_a_film_within_seconds_of_a_stop`, `test_a_mean_time_counts_the_runs_still_going`, `test_long_chains_take_their_share_of_the_workers_and_no_more_postgres`, and cases beside those of the scratch, the order of work and
  a start's own cost. `test_the_dex_s_open_size_leads_its_claims_and_never_bars_an_idle_slot` asked for the blind draw before the dex's next size; it asks for the opposite now.

## What the operator decides

Whether to merge. It goes over a running folder of 198 or 199.

## Verification

GATE_RESULT
