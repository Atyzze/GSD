**Type: an engine beside the others, asked for by no study. No run, reading or class moves: the runs of 201 to 204 are made as they were, by the same compiled code.**

# Build 1160: a settled graph of babe is drawn with fewer refused moves

## A second way of drawing (213)

Once a graph of `a283415b` has settled, the engine that draws its moves (`research/babe_draws.py`) refuses hundreds to thousands of draws for each change it takes. From there on `research/babe_late.py` draws the same moves another way and refuses 5 to 30 times fewer. Every move has the same chance at every try, a run cut anywhere is the same run, and which way draws is told by the graph alone.

**What it saves**, by its author, 1,024 nodes from the empty graph, 6 seeds, seconds of one core: to 100 million sweeps 1.6 times less at beta 4 and 2.4 times less at beta 5. **What it does not**: a run to 1 million sweeps is slower with it, one to 10 million at beta 4 a little slower, and 4,096 nodes gain less (1.24 times at beta 5, two seeds). It needs `avx512vbmi`; a processor without it goes on with `babe draws`. No whole study was run with it.

**For you nothing changes yet.** It stands under a setting of its own, `gsd-quiet-phase-5`, and no study asks for that. `services/worker/quiet_phase.py` knows the name now, so that a study can.

## What moved

- Changed: `research/babe_draws.py` (its compiling and its two calls take another library; its C source and its flags are the same, so its compiled file is too), `services/worker/drawn_at_every_size.py`, `services/worker/quiet_phase.py`, three tests that list every setting or engine. New: `research/babe_late.c`, `research/babe_late.py`, `engines/engine_sheet/measured/late_phase.py` and `late_phase.md`, one test file.
- No schema, no pin, no committed reading, no frozen source.

## Verification

GATE_RESULT
