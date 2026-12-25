**Type: pages, and an engine beside the others that no study asks for. No run, reading or class moves: the runs of 201 to 204 are made as they were, by the same compiled code.**

# Build 1160: the engines that skip refused moves, listed, and one more of them

## The Engines page lists them (218)

The operator, 2026-12-25 21:31, asked why a run says "babe draws", an engine that was not listed, and why it said so twice. The Engines page has a box of its own for the engines that skip refused moves: what each does, for which laws, to what size, whether this processor runs it, and whether the folder's study lets them take over and from which sweep. They are not in the bench above it: their random numbers are others, so their runs are not the same to the bit.

It said so twice because that run began on a build that did not note which engine made which sweeps and went on under one that does; the page set what it works out for the time before beside what the run noted. Where both are the same engine it is one line now. What "babe draws" does is said in plainer words.

## A second way of drawing (213)

Once a graph of `a283415b` has settled, the engine that draws its moves (`research/babe_draws.py`) refuses hundreds to thousands of draws for each change it takes. From there on `research/babe_late.py` draws the same moves another way and refuses 5 to 30 times fewer. Every move has the same chance at every try, a run cut anywhere is the same run, and which way draws is told by the graph alone.

**What it saves**, by its author, 1,024 nodes from the empty graph, 6 seeds, seconds of one core: to 100 million sweeps 1.6 times less at beta 4 and 2.4 times less at beta 5. **What it does not**: a run to 1 million sweeps is slower with it, one to 10 million at beta 4 a little slower, and 4,096 nodes gain less (1.24 times at beta 5, two seeds). It needs `avx512vbmi`; a processor without it goes on with `babe draws`. No whole study was run with it.

**For you nothing changes yet.** It stands under a setting of its own, `gsd-quiet-phase-5`, and no study asks for that. `services/worker/quiet_phase.py` knows the name now, so that a study can.

## What moved

- Changed: `operations/engine_bench.py`, `operations/run_window.py`, `resources/ui/engines.js`, `resources/ui/index.html`, `research/babe_draws.py` (its compiling and its two calls take another library; its C source and its flags are the same, so its compiled file is too), `services/worker/drawn_at_every_size.py`, `services/worker/quiet_phase.py`, three tests that list every setting or engine. New: `operations/skipping_engines.py`, `research/babe_late.c`, `research/babe_late.py`, `engines/engine_sheet/measured/late_phase.py` and `late_phase.md`, two test files. The new engine is on the new list too.
- No schema, no pin, no committed reading, no frozen source.

## Verification

GATE_RESULT
