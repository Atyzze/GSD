# Brief: a law's videos in a box of their own, and a window into a run

Read `docs/agent/briefs/SIDE_BY_SIDE.md` first. Branch `pictures`. Two parts, each a pull request of its own, the box first.

## The box (the operator, 2026-12-24 18:07)

"these visualisaitons have become too vital to be an appendum in the controls table, we instead want above the controls box and under the class box [...] we insert the videos". On a law's page, between the class and the controls (`placeBlock` in `candidate.html`):

- **It holds every video of the law found in `video/`**, by file name, finished or made of a run under way. Folded until there is one.
- **Every seed that has none yet** is listed too, finished or running, each with its press; one being made shows how far it is, can be cancelled, and goes on where it was.
- **"generate for all seeds"** asks for those that have none. It never makes one again, deletes one or writes over one.
- The buttons for videos leave the controls table. Play on one plays all in sight, as since 1147 (`SYS.playTogether`, `.cls-films`).
- **By itself** a video is made only for the central law of each class, once the dex has confirmed it (`own_films.py`; today: every start of every even law).
- Its name on the page is "Videos".

## The window (17:42)

"click a seed-in progress of evolving and have a monitor page where we can also generate a visualisation form the evolution so far [...] visualize before its finished(add sweep counter to file name) so that the user can better decide whether or not to let it continue".

- `/run/<job>`: the graph as it was last saved, its curves so far, sweeps, how long it has gone, how far it stands above the lowest energy where one is known, and what `research/closed_sheets.py` says of it.
- **A video so far**: the run made again from its first move to the sweep it was saved at. Its name ends `_sweep<number>.mp4`; a later one stands beside it. The run itself is not disturbed.
- **Pause, go on, end**: these call `operations/held_runs.py`, which another brief writes: `pause(repo, job_id)`, `go_on(repo, job_id)`, `end(repo, job_id)`, each answering `{"said": ...}`. Until it is in, draw the buttons greyed.
- Reached from a press on any running seed: the law's page, Home's list of workers.

**Your files**: `resources/ui/candidate.html`, `resources/ui/run.html` (new), `resources/ui/system.css`, `operations/films.py`, `operations/own_films.py`, `research/film.py`, `services/api/focus_route.py`, `operations/focus.py`, `services/web/main.py`, `tests/ui/candidate_smoke.js`, and the tests that name them. **Not yours**: `resources/ui/app.js` (for Home's link, say the line), `services/worker/`, `scheduling/`.

**Done when**: a real browser shows both on a folder that ran, a video so far ends on the saved graph link for link, and "generate for all seeds" pressed twice asks for nothing the second time.
