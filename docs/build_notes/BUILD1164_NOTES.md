**Type: how a run is filmed, a new thing a law can say, and a mend of a setting no study asks for. No law that exists changes its hash, and a run computes what it computed. The science fingerprint moves once.**

# Build 1164: a run is filmed while it is computed, and a law can say how its temperature follows N

## A run's film is made while it runs (221)

The operator, 2026-12-25 22:32 and 23:10, of the page of a run, for which 1162 makes the run a second time: "computing it a second time .... no, we want to better integrate that for sure"; "do it properly so that we dont need to compute it a second time but simply better integrate with the existing pipelines".

- **The page has the whole film at once**, up to the last save, and nothing is computed twice. For graphs to 4,096 nodes, as on the page.
- **The film stands in the run's saved state**: it is stopped, started, carried in `blob.zip` and gone on with together with the run. Once the run is over its film is one small file in `var/run_films`; over 4 GiB the oldest go, and they can be deleted at any time.
- **A fault in the camera ends the film and never the run.** The run and its record are the same to the byte, with a camera and without.
- **What it costs a run**, once, however long it is: about 0.1 s at 64 nodes, 0.3 to 0.9 s at 256, 1 s at 1,024 and 2 s at 4,096.
- **A run already under way when this build is laid over it is not filmed**: half a film is not made. Its page makes the run again, as 1163 does.
- The videos are as they were: each is the run made again when it is asked for.

## A law can say how its temperature follows N (220)

The operator, 2026-12-25 22:42: "for the law, we want to be able to couple temperature/beta to N according to a specified ratio"; 22:53: "we want to be able to create a custom law, set its coupling and then just run it".

- **On the Custom page**: press the thermometer. Beta is then the one at 256 nodes, and it follows N as `beta + r ln(N/256)`, as `beta (N/256)^p`, or by a scale a term can have. The betas of 64, 256, 1,024 and 4,096 nodes stand under it while you type.
- **On the card** an arrow beside the thermometer runs from the temperature at 64 nodes to that at 4,096. On the command line: `main.py craft --set beta_scale=plus_log_N:0.55`.
- **No law that exists changes.** A law that says nothing of it has the hash it had: babe is still `a283415b`. A law that does is a law of its own.
- **No engine reads it.** Each run is given the one beta of its own size before it starts, and its record keeps the law's name. A film of such a run is of the run at that beta: the two parts together have a test of their own.
- **Not done**: the blind draw does not draw such laws. Where laws are compared by one number (the dex's nearest classes, a zone's box, the column `beta`), that number is the beta at 256 nodes.
- **A frozen source changes, on the operator's word**: `graph_scale_dynamics/dsl/dsl.py`, 72 lines added and none changed. The science fingerprint moves once; at the first start the calibration table is stamped again and no cell of it is measured again.

## A run stopped right after a look (230)

A run under `gsd-quiet-phase-4` or `-5` that was stopped right after a look asked again, when it went on, which engine goes on, and could choose the other one. What came of it was a run of the same law but not the run of its seed. A look whose answer is saved is no longer made again. **No recorded run is touched**: no study asks for either setting.

## What moved

- Changed: `dsl/dsl.py`, `operations/films.py`, `operations/hand_crafted.py`, `operations/run_motion.py`, `operations/run_window.py`, `research/film.py`, `research/film_pace.py`, `research/hamiltonian_preflight.py`, `research/heat_bath.py`, `research/motion.py`, `research/neighbourhood.py`, `research/run_range.py`, `resources/ui/law_badge.js`, `resources/ui/system.css`, `services/maintenance/main.py`, `services/worker/child.py`, `services/worker/drawn_at_every_size.py`, `services/worker/engine_rs.py`, `services/worker/quiet_phase.py`. New: `operations/run_films.py`, `services/worker/camera.py`, `services/worker/law_at_size.py`, and their tests.
- **One pin**: `dsl/dsl.py` in `tests/fixtures/science_freeze.json`. No schema, no committed reading. The engines' digests are those of 1163, so every saved run goes on.

**Known, and not mended here**: a run ended by hand loses what was saved of it at the next start of its folder, and begins anew when it is gone on with. A run that was stopped keeps it. For a run ended by hand: press "start" or "+" before the folder is stopped.

## Verification

6439 passed in 98.66s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.54s (0:03:03)
