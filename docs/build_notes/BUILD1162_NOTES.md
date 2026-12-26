**Type: pages, what a press does, and a mend of an engine no study asks for. No run, reading or class moves: a run computes what it computed.**

# Build 1162: a run is shown in motion, with the one button that fits; the settled sampler is right

## A run's page (216)

The operator, 2026-12-25 20:42 and 22:32, of the page of one run: "it is never going to look standing still. Instead, what we will see is the evolution up to the point that we have gotten it so far"; and of its buttons, "stop", "start" and "put to the front", each where it fits.

- **One button beside what the run is doing.** "stop" while it runs: it saves where it stands and gives its worker up within seconds. "start" when it is stopped or was ended: it goes on from there when its turn comes. "put to the front" while it waits: it goes before everything that waits, and with no worker free another run saves itself and makes room. "Pause", "end" and "make a video so far" are gone from this page; "× end all" stands on the law's.
- **First in line is told only of the run that is.** After "+ all" each run that waits says so and has the button. Where every worker makes a video or reads a graph the page says that, since those give their place to no run.
- **The graph is shown in motion**, from the first move to the last save, turning. Drag it to turn it, press on the line under it to go to a moment. To 4,096 nodes; above that the still picture stays.
- **What that costs**: the run is made again from its seed by a program of its own, at the lowest priority, two at a time at the most, and only while the page is open. On a busy machine it lags behind: until it has caught up it goes from its last picture to the graph as last saved, and says how far it is. The run itself is not touched. A worker that films its run as it goes, so that nothing is computed twice, is a piece of work of its own (221).

## The settled sampler gave two kinds of moves too small a chance (225)

The engine of 1160 for settled graphs (`research/babe_late.py`, `gsd-quiet-phase-5`) was said there to give every move the same chance. It did not for two kinds: an exchange across a square that is there already, and one of two paths side by side where the middle link of one is in a triangle, in the worst case 64 times too seldom. **No recorded run is touched**: no study has asked for that setting. The sampler study 204 uses (`babe_draws`) was put through the same tests and has neither mistake; its source is as it was. Both are mended, and every move of 8,227 graphs agrees with the quiet engine's to one part in a billion. **On 1160 and 1161 no study may ask for `gsd-quiet-phase-5`.**

## What moved

- Changed: `research/babe_late.c`, `db/repo_jobs.py`, `operations/films.py`, `operations/held_runs.py`, `operations/run_window.py`, `resources/ui/run.html`, `scheduling/pressed.py`, `services/api/focus_route.py`, `services/web/main.py`, `tools/package_release.py`. New: `operations/run_motion.py`, `research/motion.py`, `research/shape_so_far.py`, `resources/ui/run_motion.js`, and their tests.
- No schema, no pin, no committed reading, no frozen source.

## Verification

6319 passed in 2728.46s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.43s (0:03:03)
