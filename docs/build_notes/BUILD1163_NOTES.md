**Type: how a run is filmed, a reading, and side work no study asks for yet. No class or pin moves: a run computes what it computed, and its record is the same to the byte.**

# Build 1163: a run is filmed by its own worker, and the temperature a law comes soonest to its form at

## A run's film is made while it runs (221)

The operator, 2026-12-25 22:32 and 23:10, of the page of a run, for which 1162 makes the run a second time: "computing it a second time .... no, we want to better integrate that for sure"; "do it properly so that we dont need to compute it a second time but simply better integrate with the existing pipelines".

- **The page has the whole film at once**, up to the last save, and nothing is computed twice. For graphs to 4,096 nodes, as on the page.
- **The film stands in the run's saved state**: it is stopped, started, carried in `blob.zip` and gone on with together with the run. Once the run is over its film is one small file in `var/run_films`; over 4 GiB the oldest go, and they can be deleted at any time.
- **A fault in the camera ends the film and never the run.** Every graph of a film is the run's own at that very move.
- **What it costs a run**, once, however long it is: about 0.1 s at 64 nodes, half a second at 256, 1 s at 1,024 and 2 s at 4,096.
- **A run that was already under way when this build is laid over it is not filmed**: half a film is not made. Its page makes the run again, as in 1162.
- The videos are as they were: each is the run made again when it is asked for.

## At which temperature a law comes soonest to its form (207)

The operator, 2026-12-25 16:40, asked which steady temperature brings `a283415b` soonest to its closed sheet and holds it there, and whether one that changes along the run is sooner. Read by a criterion of its own, committed before its runs: `docs/readings/temperature_1_judged.md`.

- **The larger the graph, the colder.** The best beta (one over the temperature) is 3.25 at N=64, 3.5 at 128 and 4.0 at 256, which is the law as drawn. At N=64 the best comes 5.5 times sooner than the law as drawn.
- **For N=1,024 the line through these says 4.75.** That is the line, not a measurement: nothing above 256 was timed.
- **A temperature that changes along the run is not sooner**, at N=64 nor at N=256.
- Two of its nine predictions failed, and what was not done as its criterion says stands at the head of its page. One law was read: that another moves by the same rate is not shown.
- The search is a command for any law (`docs/TOOLS.md`, "A law's temperature").

## The fleet can look for it by itself (224)

Where a study's design has `limits.temperature_share`, no more than that share of the workers takes a batch of about a minute of a law's next runs: a law asked for by hand first, then the laws of `import/`, the centre of every class, then the others. What is found stands beside the law in the dex as `temperature` and changes no run of it by itself. **It is off: no study that exists asks for it, so nothing changes for one that runs.** No fleet has run it for hours yet.

## What moved

- Changed: `services/worker/child.py`, `services/worker/quiet_phase.py`, `services/worker/drawn_at_every_size.py`, `services/maintenance/main.py`, `services/executor/main.py`, `operations/run_window.py`, `operations/run_motion.py`, `operations/dex.py`, `research/motion.py`, `scheduling/limits.py`, `scheduling/memory.py`, `db/repo_candidates.py`. New: `services/worker/camera.py`, `operations/run_films.py`, `operations/temperature_profiles.py`, `research/cooled_moves.c` and `.py`, `research/temperature_map.py`, `research/temperature_profile.py`, `research/temperature_reading.py`, `research/temperature_search.py`, and their tests.
- `tests/fixtures/committed_readings.json`: five lines added, the reading of 207 and its four files. None changed.
- No schema, no pin, no frozen source. The engines' digests are those of 1162, so every saved run goes on.

## Verification

GATE_RESULT
