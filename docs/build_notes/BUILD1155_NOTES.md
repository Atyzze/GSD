**Type: pages, a faster setting no study uses yet, and the engines in one folder. No run, reading or class moves: at 256 nodes some stretches are made by another engine, the same runs to the bit.**

# Build 1155: a seed's page tells its whole story, and the engines stand together

## A seed's page (pull request 194, joined with 1154's)

- **Whole curves**, from the first sweep on. The energy's scale opens up towards the lowest, so the start and the last small steps both fit.
- **Engines and decisions** along the bottom: which engine made which stretch, and at each doubling whether the run had settled and why it went on. What 1154 records is what is drawn; a seed begun on an older build is told from its points until then, and says so.
- **When the next decision comes**, and in about how long.
- **The picture goes on from the one before** and no longer turns or flips at each save, where at least half of its links are still there.
- **An ended seed's page** has its engines and decisions too.

## Videos of a law (195)

"1 for each" makes one video a start at a size. "all 30" becomes "cancel all 30" once they are asked for. A line for each start; each size folds, and the page remembers it.

## A law's badge (196)

The make-up of a law as a small picture, the same on every page: its terms at fixed places, up costs energy and down pays it back, its temperature, its moves. On a law's page, a seed's page, Custom (it follows what you type) and Explorer, where laws that differ in temperature alone can be told apart now.

## Babe drawn from its first move, at every size (193): a setting, not in use yet

| nodes, sweeps | as study 204 makes it | the new setting |
|---|---|---|
| 256, 4 million | 13.1 s | 5.4 s |
| 1,024, 2 million | 33.5 s | 4.5 s |
| 4,096, 1 million | 111.6 s | 10.8 s |

- Its results agree with the exact answer on 7 nodes and with the settings in use to 1,024 nodes; its session's table is in `engines/engine_sheet/measured/at_every_size.md`.
- **What it does not show**: whole runs to the sheet at 1,024 nodes. There a run spends its hours where nearly nothing changes, and there both settings use the same engine, so do not count on seven times sooner to the end.
- **201 to 204 are as they were.** A study asks for it with `"quiet_phase": "gsd-quiet-phase-4"`.

## The engines in one folder

The operator, 2026-12-25 11:55. `engine_rs`, `engine_c`, `engine_base_asm`, `engine_vector`, `engine_watch` and `engine_sheet` are under `engines/`, with the names they had: so no source changed by a byte, and every engine and the science are the same as before by their fingerprints. **Lay it over a running study's folder as always**: its runs go on, and the six old folders are taken out at the start (a file of yours in one stays, and is named). The Rust engine is built once more then, about a minute.

## Beside these

- At 256 nodes the babe engine makes the quiet stretches of babe now, three to four times sooner than the sheet engine, which stays the sooner to 128 nodes. This helps 203 and 204 too.
- Known, and older than this build: the engine in assembly (`base_asm`) gets another fingerprint each time it is compiled. No study uses it.

## What moved

- New: `operations/moved_folders.py`, `research/babe_course.py` and `.c`, `services/worker/drawn_at_every_size.py`, `resources/ui/law_badge.js`, five test files. Moved: the six engine folders. Changed: `operations/run_window.py`, `operations/films.py`, `research/film.py`, `research/babe_draws.py`, `services/worker/quiet_phase.py`, `services/worker/quiet_engines.py`, `services/worker/engine_registry.py`, `domain/science_identity.py`, `services/api/explorer_rows.py`, `main.py`, the pages and the tools that name an engine's folder.
- Pins: `tests/fixtures/science_freeze.json` names the Rust sources where they stand now; their hashes are the same. No schema, no committed reading.

## Checked

Laid over a folder of study 204 with two seeds under way at 1,024 and 4,096 nodes: the old folders went, the seeds went on, their pages were drawn.

## Verification

GATE_RESULT
