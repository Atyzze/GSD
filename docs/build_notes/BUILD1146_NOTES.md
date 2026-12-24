**Type: a seed is one run to its own end, study 200, the law page's one control panel, the base assembly engine, and a random source every record names. No reading of an older study moves.**

# Build 1146: one run a seed

The operator, 2026-12-24 02:44, on 199's page of law `a283415b`: "film is taking DRASTICALLY longer than actual seed evolution? ... our films shouldnt have to add more frames/sweeps themselves! because now our reported d_s etc probes are not measuring
on the actual final last state ... why are our other starts not showing up??", and to go on "until you have one that lets me start a new study to start from scratch yet again on the dex and reverify everything again".

## What was wrong

- **A run was stopped after a first helping of work** (about 4 s at N=64 and 256), its unfinished graph was read and refused as "not at rest", and the chain waited to be made again, eight times longer, by a quarter of the workers.
- **A film ran the same chain on** by a rule of its own with room for up to 500 times that work. It showed where the start ends and threw the sweeps away. That is why it took an hour beside a run of 4 s, and why its last frame was not the graph the probes had read.
- **The law's page hid everything of a refused start**, its mean degree too, which had been measured. That was an error of the page.

## What changed

- **Study 200: a seed is one run** (`limits.one_run`). No length and no work ends it; it ends where its graph has settled or at the degree cap, and the probes read that graph. A run that takes long gives its place up to others, its state saved, and goes on from
  the same move: at most a quarter of the workers (the System page's share) make long runs while anything else can be taken, the one that has run least first, an hour a turn.
- **A video adds no sweep.** Its last frame is the graph the probes read. In an older folder a seed whose run has not settled goes on to its end first, when its video is asked for, and is drawn then. Videos are made on the engine the fleet runs on, no longer on Rust alone.
- **Every start is drawn.** One that had not settled when it was measured is ringed and joined by a thin line; it counts in no class and no score, as before.
- **The law's page has one control panel.** A tick at the head of each start's column draws or hides it in the plots, and the second list of starts is gone. Each cell has one "+" and a button for every seed: visualize, on its way, play, with the download beside
  it; past four seeds a step up and down. "▷ all" takes one more seed of every start. "Visualizing" has a colour of its own, in the cell and on Home. Customize, copy JSON, save JSON, save picture and copy picture stand together in one style; saving a picture no longer copies it.
- **The base assembly engine** covers every term, for processors from before AVX-512, and takes the place of the first assembly engine, which had five terms. Where a study asks for the vector engine and the processor lacks AVX-512, it makes the runs once it has made
  the same 56 short runs as Rust.
- **Every record names where its random numbers came from**, and a design can choose another source (`limits.draws_from`): beside the Mersenne Twister stands Philox. A seed's number says its source, so runs of two sources are never taken for the same run. The
  base assembly engine and Python draw from both; Rust, C and the vector engine from the Mersenne Twister. Study 200 stays on it, so that the dex's seeds can be compared to the bit.

## What it does not do

- The engine that makes no refused move (the quiet phase) and the dashboard's passphrase login are 1147's.
- A half-made run of a folder that runs on Rust, C or Python starts over once, since the C engine's source changed. One on the vector engine goes on where it was.

## Code

- `scheduling/one_run.py` (new), `scheduling/longer_runs.py`, `scheduling/job_creation.py`, `scheduling/limits.py`, `scheduling/pressed.py`, `db/lane_yield.py`, `db/repo_jobs.py`, `services/worker/main.py`.
- `research/film.py` (`gsd-film-6`), `operations/films.py` (`gsd-films-5`), `operations/to_the_end.py` (`finish`), `services/controller/main.py`, `operations/ticks.py`.
- `observability/start_by_start.py` (`with_the_unsettled`), `services/api/readings_route.py`, `resources/ui/candidate.html`, `system.css`, `app.js`, `engines.js`, `custom.js`, `classes.js`.
- `services/worker/random_sources.py` (new), `services/worker/engine_rs.py`, `services/worker/engine_registry.py`, `services/worker/engine_trial.py`, `scheduling/fleet_engine.py`, `engine_base_asm/` (from `engine_asm/`), `engine_c/` (its hooks for the old engine taken out).
- `resources/readings/study_200_design.json`, `study_200_criterion.json`, `tools/study_200_reading.py`.
- No frozen source changed: the engine's own package, the measurements, the decisions and the calibration are as they were.

## What the operator decides

Whether to merge, and when to start 200.

## Verification

GATE_RESULT
