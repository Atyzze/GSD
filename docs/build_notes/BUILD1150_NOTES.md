**Type: the dex maps a law by itself, in a new study, 203, that asks for it; the videos and a run under way have pages of their own. No older study's run, reading or class moves.**

# Build 1150: how far a law can go, found by the dex itself

The operator, 2026-12-24 22:22: "dont 'design' a sweep study for it, the dex class mechanism itself should do that by default already, find the boundaries of all involved parameters until something changes/breaks from the original observation, and not just the terms, also the move mix, locality and temperature, the dex classing should be the defacto route to validate any initial
find/result to be truly robust [...] by mapping the ranges before the observations are lost and then based on all that information find the best/fastest law that gives the same observations".

## What it does

Put a law's file into `import/` and nothing else has to be said. No list of values is made beforehand: each next value follows from the runs that ended.

- **What the law does is taken from its own seeds**: 8 from every start at N=64. What nine in ten of them end as is the observation, told from the links: a flat closed sheet (torus or Klein bottle), closed spheres, a curved closed sheet; or, where nothing closes, empty, pieces, strings, a web, the degree cap. A law whose seeds end too unlike is not walked, and the page says so.
- **Each parameter is moved by itself until that is lost**: every weight, the degree its anchor asks for, the temperature, the share of swaps, how the other moves divide into additions and deletions, and locality. Four steps out each way at once; the step in which half the seeds or more end otherwise is halved to a twenty-fifth of the value; both sides of the edge are run on twice the seeds.
- **Then the fastest law that does the same**: the best value of each parameter together, then steps round the best law so far. What is compared is how many sweeps the slowest quarter of the seeds need, since those are the ones that take so long. The three best and the law as drawn on 16 seeds, then the best and the law as drawn at N=256.
- **Then the edges at N=256**, looked for beside where they were at 64: whether a boundary moves with the size of the graph.
- **The Dex page shows it as it goes**, in a box "How far a law can go"; `tools/study_203_reading.py <log>` prints it from a log.
- **A stop loses nothing.** What is owed is worked out from the runs themselves on every pass. More than one law in `import/` is mapped one after the other, so `ad81c988` can lie beside `a283415b`.

**One thing differs from every other run here.** A run that takes fifteen times what the law as drawn takes, and a minute at the least (five times and ten minutes at N=256), counts as "not there in time" and is ended, nothing recorded of it; once half a law's seeds are not there, its other runs are ended too. Without that a few frozen runs could hold every worker all night. Such an edge says where the end comes too late, not that it never comes.

## Study 203

- **To start it**: a new, empty folder on 1150, `a283415b`'s file in `import/`, `uv run python main.py run --allow-host <host> --study 203`. No dex, no blind draw.
- **What it costs**: some 100 to 250 laws at N=64, 32 to 128 runs each. A run of `a283415b` takes 1 to 2 seconds of a core (below), 3 to 23 with 1149, so well under an hour of sixteen workers. At N=256, where a run takes minutes, most of a day: it may be stopped at any time, and what is found stands on the page and in the log. Both are told from the runs of one law, and the laws near an edge are slower.
- **Its bars, committed before any run on its seeds**: E1 no run recorded before its end. E2 the law as drawn ends as a flat closed sheet in nine seeds of ten. **E3** the sheet is lost at the latest where another graph has less energy on paper: induced squares between -4 and -8, square overlap between 0.75 and 1.5, the anchor above 1. **E4** the fastest law found gets there three times sooner.

On paper: a link in s squares is worth b s/4 + c s(s-1)/2, least at two squares a link, a sheet, where -b lies between 4c and 8c. Below that one square a link is worth more, above it three.

## The new engine is taken up sooner, for 203

With 1149's engine two thirds of a run at N=64 were spent before it: the main engine refusing moves, since the point at which a run goes over was set when a change cost 3 ms. 203 asks for `gsd-quiet-phase-2`: a run goes over at its first look, after 1,000 sweeps, where that pays. Nor is a run below 256 nodes probed on its way, where every probe refuses.

| `a283415b`, twelve seeds from empty and twelve from random, N=64 | seconds of a core |
|---|---|
| 1149's rule, 201 and 202 | 125 |
| 203's | 34 |

All 48 ended on the lowest energy, as closed sheets, with both. At N=256 the start of a run is shorter and the rest is as it was. The law of motion is the same; the numbers drawn after the first look are others, so a seed of 203 is not that seed of 202. 201 and 202 stay as they are, to the bit.

## The pages

Three parts made beside this one, each checked by whoever made it and all together here:

- **Videos have a box of their own** on a law's page (pull request 180): every video in `video/`, a press for each seed without one, "generate for all seeds", "play" for all in sight. By itself the folder films only the central law of each class, once the dex has confirmed it.
- **A run under way has a page** (182): its graph as last saved, its curves, how far above the lowest energy it stands, and "make a video so far". Pause, go on and end stand there greyed until the build that brings them. A running seed's bar leads there, and "evolving" on Home.
- **The sweep runs along under the plot of a video** (185), with the line, marks at a quarter, half and three quarters, the last sweep in sight from the start, and the build in the top right corner.

And what the operator asked for at 23:26 to 23:34:

- **More than three seeds of a start are a number**: "12 seeds, 2 running, 5 waiting", no row of bars; in the videos' box a number to open.
- **The table "each start over N" is gone** from a law's page, and the dex's one like it.
- **Seeds count up from 0** in 203.
- Home's column "start, seed" is wider and runs into no other.

Mended on the way: a video of a run saved between two of its first 64 sweeps was refused.

## Checked

- The planner on made-up laws whose edges are known: both edges of every parameter found to within a twenty-fifth, in under a dozen rounds and 110 laws, also where one seed in ten ends otherwise.
- The whole of it on a database, with made-up ends: from the law's file to its fastest neighbour at N=256; stopped in the middle and gone on with, no run asked for twice; laws that never end given up and their runs ended; a law whose seeds end unlike left alone; runs that come late, fail or are stopped by hand hold nothing up (four ways of getting stuck were found so and mended).
- On a real fleet of two workers, a neighbour of `a283415b` (beta 3.5, swaps 50%) with few seeds and coarse steps: from its file through its edges, the fastest law and more seeds of it to N=256 in 262 runs and about half an hour, stopped and started again on the way. It showed what no made-up fleet had: the search's runs gave their workers back to the dex's own work after seconds; two runs that came too late held both workers for good, since a law was only left once half its seeds were late; and an ended run kept its worker for up to a minute. All three are mended and tested. So is a law none of whose first six seeds does it now left at once.
- The box on the Dex page in a real browser.

## What it does not do yet

- Only the laws of `import/`, and only in a study that asks (`limits.law_edges`). As a default for the centre of every class of a dex it would take the place of 1138's sweep, which walks at N=1,024 for 1,000 sweeps and knows no closed sheet.
- Two parameters moved together are tried only in the search for the fastest. A term the law lacks is not put in.
- The words torus and Klein bottle stand in each run's record since 1148, not yet in the dex's classes.

## What moved

- New: `research/edges_of_a_law.py`, `operations/law_edges.py`, `tools/study_203_reading.py`, five tests. Changed: `services/worker/main.py` (a free worker takes these runs after a press and before the dex's own), `services/controller/main.py`, `operations/ticks.py`, `scheduling/limits.py`, `operations/study_design.py` (a dex's own ladder may end before its largest size), `services/api/focus_route.py`,
  `reporting/study_bundle.py`, `resources/ui/classes.js` and `index.html`.
- New committed readings, in `tests/fixtures/committed_readings.json`: `study_203_design.json`, `study_203_criterion.json`; `studies.json` has 203's line. The reader is held by the freeze. No frozen source, no schema and no cell of the table changed.

## Verification

5796 passed in 3297.48s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.91s (0:03:03)
