**Type: a mend of how long runs share the workers, small mends of the pages, a log the folder keeps by itself, a cheaper change in the quiet phase, and two readers nothing asks yet. No law's run, reading or class moves.**

# Build 1147: the small things out of the way

The operator, 2026-12-24 15:45: "for now, I mainly want cleanups/tiny-fixes, no big new things, just a build soon please to get all these minor annoyances out of the way". What the draft of 1147 held is in, with what they asked at 15:45, 16:17 and 16:20. What it had planned beyond that waits (below). At 16:29 the first log of 201 came, and with it the one thing here that is no small one.

## Why the dex check stood still

The log of 201 of 16:28, in its first 2 h 50: 1,175 runs ended, 1,158 of them in the first 22 minutes. After that, 17.

- **14:00 to 15:37: two laws took every worker in turns.** 14 runs at N=64 of `20a19e01` and `e7a28ea0`, most of them not settled after an hour and a half of computing, gave their slot up after two minutes, as a long run should while others wait, and the same worker took the same run again within the second: 426 times and for 23 of the
  folder's 29 core hours, with 5,700 runs waiting. A run that gives its slot up gets its attempt back, so its count stood at 0, and the line that asks whether a run is long (`longer_runs.not_longer_sql`, 1145) took 0 for "never run". It asks now whether the run was ever taken. The turns were saved, so nothing of those hours is lost.
  The tests of 1145 had set the count by hand; the new one gives a slot up as a worker does, and fails on 1146.
- **From 15:37 on: 16 runs of `ad81~b066ba83~f7ea`**, the law made on the Custom page then (eight starts, two seeds), hold all sixteen workers. That is the rule as it stands: a run pressed for goes first and gives way to nothing. "stop" on the Custom page frees them. Whether such a run should share once it is long is the operator's to say.
- **201's bars so far**: Q1 holds (1,139 settled, 36 at the degree cap, none recorded before its end); of 201's laws none differs from its record; Q2 cannot be read, since `a283415b` has not run yet.

## On the pages

- **Copy before save** (15:45): a law's buttons stand as customize, copy JSON, save JSON, copy picture, save picture.
- **A saved law is named as the page names it**, without its class: `ad81~b066ba83~f7ea.json`, where it was `GSD-specimen-ad81c988a094def1.json`. The Custom page's "save" gives the same name.
- **One press plays every video of a law** (15:45): "show" on the Dex page starts them all at once, each looping, and "play" on any one, there, on a class's page or on the Custom page, starts the rest beside it. One paused by hand stays paused; a video made meanwhile joins; in a long list only
  those in sight play, so a page of a hundred does not take the machine.
- **A law has an address of its own**, `/law/<hash>` (asked on 2026-12-23, 14:58). Every link uses it, and the old one still opens.
- **"make the log" was hidden from a tab that is not admin** (16:17: "where did the generate log button go?"). It now stands there greyed, and says that it needs the admin link or the passphrase.
- **Up to 32 seeds a press on the Custom page**, where it was 4: for more seeds of one law, before any study is made for it.

## The log keeps itself

The operator, 16:17: "perhaps we should instead auto generate/store/append it instead of doing it all retroactively"; 16:20, of the dex: "not needing to 'generate' reports ever, it is a continous self managed stream".

- **The folder makes its log by itself** (`study_export.keep`, in the controller's pass): an hour or more after the last one, once a run has ended since, and never more than a twentieth of the time, so one that takes ten minutes is made every three hours or so. It takes the place of the one before, so `export/` holds one.
  A log made by a press stays until it is deleted.
- **The dex did so already**: once an hour, and sooner when something new is read.
- **Both are still written whole each time.** Rows added as each run ends, with nothing written again, is a build of its own (`docs/agent/NEXT_BUILD.md`).

## From the draft

- **One change of the quiet engine costs a third of what it did at N=1,024**: 28 ms against 88 on `a283415b` here, 10 against 13 at N=256, the same at N=64. It keeps its sums as they change, weighs far swaps by the likeness of their links, and remembers what it weighed at a place. The runs are 1146's to the bit, so a folder of
  201 can take the build over.
- **Videos** (`gsd-film-8`): the line that floated at the top right at the end ("it only shakes about one level now") is gone (17:09: "I rather it be obvious from the continued movie"): a run that settled shows its curves flat for some six seconds before the drawing rests. How a run ended is still kept in the video's record. The counters stand under the graph, temperature and locality take a line each, and the picture is 1080 by 1350. A video made before can be asked for again; none is made again by itself.
- **Two readers that nothing asks yet**: `research/closed_sheets.py` tells from a graph's links alone that it is a closed sheet, which one, how far round and how long, at any size; `research/level_shapes.py` tells whether a run at zero temperature only goes round among a few shapes. A study must commit what they are to say first.

## Checked

- Old and new quiet engine side by side, on random laws of all 13 terms this session drew itself: 557 runs, 410,255 changes, none apart. The draft's session had compared 397 runs, 363,000 changes.
- The videos, the saved file's name and the new address in a real browser. The check of the videos fails on 1146's pages.
- The log kept by itself, on a database: the one before leaves, a pressed one stays, none is made while no run ends.

## What it does not do

- **It starts no study.** Next are the laws that fold sheets, `a283415b` and the operator's own `ad81c988`: made faster first, then mapped whole, before any dex or blind draw (15:45, 17:09). What is proposed: `docs/agent/NEXT_BUILD.md`. On paper no graph has less energy under theirs than a closed flat sheet of triangles
  (`docs/agent/HANDOVER_1147.md`, "4b. The law of triangles").
- A run that goes round still ends by the old rule, and `a283415b` is still not classed by itself: both change what is recorded and need a study.
- Pull request 169's race waits for the operator's word.

## What moved

- `resources/ui/` (`candidate.html`, `classes.js`, `custom.js`, `system.js`, `system.css`, `app.js`, `index.html`), `services/web/main.py` (`LAW_PAGE`), `operations/study_export.py`, `reporting/study_bundle.py` (`delete`, `drop_those_before`), `operations/ticks.py`, `services/controller/main.py`, `operations/hand_crafted.py`
  (`SEEDS_AT_ONCE`), `scheduling/longer_runs.py`, `research/quiet_moves.c`, `research/film.py`, and the two readers.
- No committed reading moves: `tests/fixtures/committed_readings.json` is 1146's. No frozen source, no science fingerprint, no schema and no cell of the table changed.

## Verification

5629 passed in 3075.41s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.04s (0:03:03)
