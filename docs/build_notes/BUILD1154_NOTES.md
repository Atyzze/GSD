**Type: a run's record gains which engine made which of its sweeps, its page draws larger graphs, and an ended run has a page that says what it became. No run, reading or class moves.**

# Build 1154: who made which sweeps, and graphs to 65,536 nodes on a run's page

The operator, 2026-12-25 10:31: "are we tracking yet in the seed record which engine was used initially and when it was swapped to which for how how many sweeps?" and, of the page that did not draw graphs above 1,024 nodes, "Wel why not".

## Every switch of engine is in the record

- **Before**: how many changes and seconds each engine made, and from which sweep on the run was quiet. Not the order, nor the sweeps.
- **Now**: a line for every stretch: the engine, from which sweep to which, its changes, its seconds of a core. In the run's record and so in the log (`run_report.effort.course`), for studies 202, 203 and 204.
- **On the run's page** as a strip by powers of ten, each switch under the mouse, and a line for each engine with its sweeps, changes and time.
- A run begun on an older build has it from where it went on, and says how many sweeps came before.

## Larger graphs on a run's page

| nodes | drawn from | a drawing, one sandbox core |
|---|---|---|
| to 1,024 | every pair of nodes | under a second, as before |
| to 4,096 | every pair of nodes | 7 to 9 s |
| 16,384 | 160 nodes and every link | 13 s |
| 65,536 | 160 nodes and every link | 50 s |

A table of every pair would be over 30 GB at 65,536 nodes, so larger ones are laid by the distances to 160 nodes far from each other. Above 1,024 nodes a drawing is made beside the page; the one before stands until it is there and says of which sweep it is. A graph the page has is not sent again. Videos are drawn as before.

**The page of an ended run** says what it became, its energy, from which sweep on it stood there, and by which engines.

## The engines give the same results (pull request 191)

The same seeds of `a283415b` on the vector engine and on the one that draws its moves: one seed is another run on each, and over many seeds they agree. On 7 nodes, where every graph can be counted, both give the shares the law asks for (4,000 seeds each). At 64 nodes 88.8% and 86.6% of 500 seeds end as the closed sheet, 1.1 standard errors apart (the sheet engine and the drawing one). Not shown: how runs end at 256 nodes and more, and temperatures other than beta 4.

## Beside these

- A stop is heard at once by every engine: a run whose engine had nothing to change could run past it.

## What moved

- New: `research/far_layout.py`, two test files; from 191 `engine_sheet/measured/two_engines_a_seed.py` and its page. Changed: `services/worker/quiet_phase.py`, `services/worker/drawn_stretches.py`, `research/film.py` (a size above which a layout is made the new way; no video asks for it), `operations/run_window.py`, `services/api/focus_route.py`, `resources/ui/run.html`.
- No science source, pin, schema or committed reading.

## Checked

On the trial folder with two runs under way: 1,024 nodes at beta 5 (energy -3.995 a node after 1.2 x 10^11 sweeps) and 4,096 at beta 6, both drawn, their engines told.

## Verification

6070 passed in 3072.87s (3 lanes at once); the capacity lane, alone after it: 6 passed in 184.09s (0:03:04)
