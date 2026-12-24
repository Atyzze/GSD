# Brief: the operator's work first, and no unfinished run ever lost

Read `docs/agent/briefs/SIDE_BY_SIDE.md` first. Branch `operators-work`. Two parts, each a pull request of its own.

## First what they started (the operator, 2026-12-24 18:07)

"we really want the work to be prioritized to whatever the operator manually started themselves, other work gets paused and the newly more recently added work gets started first, the rest remains in queue and can be resumed".

- What they start, on the Custom page, on a law's page or by a file they put into `import/`, goes before all else, **the newest first**. Where no worker is free the oldest of what they started gives way too, after everything they did not start; what gives way is saved and goes on later.
- Today a run pressed for gives way to nothing (`scheduling/pressed.py`; `db/lane_yield.mode_yield_reason` returns at once for one), so sixteen old ones bar a new one: 201's log of 2026-12-24 16:28 has it.
- **Mind the fault 1147 mended**: a run that gives its slot up gets its attempt back, so `attempts` is 0 again; whether it was ever taken is told by `lease_generation`. No run may give a slot up and take it again. Test it by claims and releases, as `test_a_long_run_that_gave_its_slot_up_stays_long_and_the_rest_gets_the_slot` does, never by setting columns.
- **One run paused, gone on with or ended by hand**: `operations/held_runs.py` (new): `pause(repo, job_id)`, `go_on(repo, job_id)`, `end(repo, job_id)`, each answering `{"said": ...}`. The pictures' brief draws the buttons.

## Then `blob_<study>_<time>.zip`

"on shutdown or pause, always create a paused_work .zip in the export folder so that in case of quick migration to a new build, we can simply put the pause work in the import folder of the next build and it picks back up where it was [...] it is unfinished-run data, not a final-shape verdict at all thus cant belong in the dex [...] blob.zip feels fitting".

- **Made at every stop of the fleet and every pause**, in `export/`: each unfinished run with its law, size, start, seed, who asked for it and when, and the state it goes on from (`artifact_store/resume_state.py`), and what waits in the queue. A stop stays quick: it is written while the states are saved, or right after.
- **Put into the `import/` of another folder**, on this build or a later one, each run goes on from its very move: the same run to the bit as one never moved. A run that folder already has is not made twice; a state a later engine cannot take up is said, by name, and begun again.
- **Nothing is lost without a word**: the file lists what it holds, and reading it in says how many went on, how many were known, how many could not.
- Three archives then: the dex says what is known of the laws, the log how the fleet worked, the blob what is unfinished.

**Your files**: `scheduling/pressed.py`, `scheduling/longer_runs.py`, `scheduling/work_groups.py`, `db/lane_yield.py`, `db/repo_jobs.py`, `services/worker/main.py`, `services/executor/`, `main.py` (where a fleet is stopped: `_cmd_run_locked`), `operations/held_runs.py` (new), `operations/blob.py` (new), `operations/imports.py`, `operations/campaign_control.py`, `resources/ui/app.js` (System page: the blob beside the log),
`tests/ui/dashboard_smoke.js`, and the tests that name them. **Not yours**: `resources/ui/candidate.html`, `operations/films.py`, `operations/focus.py` (say the lines it needs).

**Done when**: PostgreSQL tests show a newer press start within seconds on a full fleet and the older run go on after it; and a fleet stopped in the middle, its blob put into an empty folder, ends every run as the fleet that was not stopped does.
