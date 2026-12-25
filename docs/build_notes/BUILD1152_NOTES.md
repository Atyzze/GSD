**Type: a new study, 204, and an engine that makes its larger runs. No older study's run, reading or class moves.**

# Build 1152: babe at 1,024 and 4,096 nodes

The operator, 2026-12-24 23:34: "is there no way to get benefits at 1024 then? kinda feels weak that that agent settled on speeding up 256 but not 1024 and beyond". There is: at 4,096 nodes a change of `a283415b` costs a millionth of a second now.

## The engine that draws its moves (186, `research/babe_draws.py`)

The engines before it hold a price for every pair of links, so a change costs more the larger the graph. This one holds nothing for a pair: it draws moves by what each link costs alone and by walking short paths, each at least as often as it is taken, and refuses the rest. Its random numbers are its own, so a run is not the quiet engine's run; every move has the same chance.

| a change of `a283415b`, one sandbox core | quiet engine | babe engine (1151) | this one |
|---|---|---|---|
| N=1,024 | 14 to 25 ms | 0.3 to 0.5 ms | 0.005 to 0.04 ms |
| N=4,096 | not made | about 1 ms | 0.001 to 0.002 ms |

- **Shown by its session**: on 30 random graphs every move's chance is the quiet engine's to twelve figures; 12,000 first changes and the waits for them fall as those chances say; whole runs end alike.
- **Shown here**: 260 million changes at 4,096 nodes, its energy counted afresh and its next 200 changes the same as those of an engine begun anew; runs cut anywhere, stopped and gone on with are the same runs.
- **A study asks for it** (`gsd-quiet-phase-3`): from 256 nodes on a run goes over to it after 1,000 sweeps, and back to the engines of 1149 and 1151 while nearly everything it draws would be refused. At N=256 two seeds that shook between graphs alike were 11 and 48 times sooner; a run that comes to shake between two looks goes over at once.

## What it showed at once: a larger sheet asks for a colder law

One seed each, the engine alone, from nothing at N=1,024 (a pilot, no finding):

| beta | after 3 x 10^7 sweeps | 3 x 10^8 | 10^9 | when stopped |
|---|---|---|---|---|
| 4 | -3.70 | -3.70 | -3.71 | -3.71 at 1.35 x 10^9, level |
| 4.5 | | -3.87 | | -3.86 at 5 x 10^8 |
| 5 | -3.76 | -3.86 | -3.94 | -3.957 at 1.8 x 10^9, falling |
| 6 | -3.74 | -3.78 | -3.86 | -3.884 at 1.6 x 10^9, falling |

The sheet has -4. None had come to it in some minutes of a core each; the study gives a run as long as it needs.

A sheet put there stays: -3.996 a node over 9 x 10^9 sweeps at beta 4. So at 1,024 nodes babe at its own temperature levels off above its sheet, and a little colder it goes on. On paper that is what to expect: a fault costs the same at any size, but the pairs of links that can make one grow as the square of the nodes. The cold that holds a sheet has to grow with the logarithm of the size, by about a half in beta a step of the ladder.

## Study 204

`a283415b` at beta 4, 4.5, 5, 5.5, 6 and 7, from every start, 4 seeds at N=64, 256, 1,024 and 4,096. **To start it**: a new, empty folder on 1152, `a283415b`'s file in `import/` as for 203, `uv run python main.py run --allow-host <host> --study 204`. Its bars, committed before any of its runs: **H2** at beta 4 and N=1,024 at most one seed in eight comes to the sheet from nothing or from random; **H3** at one of the colder ones half do; **H4** a sheet put there stays.

203 and 204 are two folders, one after the other. **203 first**: it gives edges within an hour or two. What 204 costs at the larger sizes is not known.

## What moved

- New: `services/worker/drawn_stretches.py`, `tools/study_204_reading.py`, two committed readings, three tests. Changed: `services/worker/quiet_phase.py` (a third contract; the first two to the bit), `research/babe_draws.py` (its changes as arrays), `services/worker/main.py` and `operations/law_edges.py` (203's edges at N=256 wait until the law as drawn has its own runs under way).
- Pins: `tests/fixtures/committed_readings.json` holds 204's two readings and `studies.json`, which lists it.

## Checked

On a real fleet of two workers, with the operator's own babe file:

- **It got babe at 1,024 nodes to within about one fault of its sheet, from nothing**, at beta 5 (seed 0, pressed by hand):

| sweeps | 8 x 10^6 | 1.3 x 10^8 | 2 x 10^9 | 1.5 x 10^10 | 4.7 x 10^10 | 8 x 10^10 |
|---|---|---|---|---|---|---|
| energy a node | -3.711 | -3.850 | -3.932 | -3.970 | -3.990 | **-3.996** |

  The sheet is -4; the last point stands 4 above -4,096 in all. About an hour and three quarters by the clock, beside a full test. It had not ended when the trial was stopped.
- **At 4,096 nodes** a run at beta 6 from nothing came to -3.72 in 1.7 x 10^8 sweeps and 5 minutes; the sheet put there stayed.
- **The trial found two faults**: 204 did not start (its six laws had no search seed), and in a study the new engine was never used, only by itself: every run of a study has a limit of work, and with one the program left the new engine out. Both mended and tested.
- **Those two seeds are kept out of 204's bars**, since I have seen them (`seen_before` in its criterion).
- Without babe's file in `import/`, 204 does not start and says which file is missing.

## Verification

6052 passed in 3232.98s (3 lanes at once); the capacity lane, alone after it: 6 passed in 184.16s (0:03:04)
