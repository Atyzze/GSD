# Brief: an engine for the laws that fold sheets

Read `docs/agent/briefs/SIDE_BY_SIDE.md` first. Branch `sheet-engine`.

**The operator**, 2026-12-24 17:49: "interesting asm tricks you can do with the big 512 bit registers to use them as an extra set of cache for the N64 edges [...] encode all of them [...] and then work with bit flips instead of needing to fetch memory addresses [...] extreme optimization for a specific well known case, the babe-law class [...] these extreme optimizations obviously need its own new engine so we dont risk bricking our current engines and have a direct already built in way to compare them".

**What it must do.** The same runs as `graph_scale_dynamics/research/quiet_moves.py`, to the bit, for laws `a283415b` and `ad81c988` at N=64, and a change in under a tenth of the time (1.3 ms today on a sandbox core).

**Why it can be.** A graph of 64 nodes is 64 rows of 64 bits: eight 512-bit registers. The common neighbours of one node with all 64 are eight ANDs and eight counts of bits; all 4,096 pairs took 0.4 microseconds on a sandbox core with `avx512_vpopcntdq`, against 1.5 one pair at a time. Nearly all of a change's cost is weighing some tens of thousands of swaps again.

- **Begin with** `quiet_moves.c`: what `gsd_quiet_run` holds, what it weighs again after a change, how its chances are summed as whole numbers. Its test compares every chance with a full count; copy that test first.
- **To the bit** means `log`, `last` and `chance_left` of a run are equal. The order its links are listed in may differ. Sums that agree are not sets that agree: compare the moves held bucket by bucket (`check`).
- **Then N=256**: 32 bytes a row, 8 KB in all, inside the first cache.
- The operator's machine has AVX-512F; ask `/proc/cpuinfo` for `avx512_vpopcntdq` and keep a way without it. Where the processor lacks what is needed the engine says so and is not offered.

**Your files**: `engines/engine_sheet/` (new), `graph_scale_dynamics/research/sheet_moves.py` and what it builds (new), `tests/unit/test_the_sheet_engine_*.py` (new). **Read, not changed**: `research/quiet_moves.*`, `engines/engine_vector/`, `services/worker/engine_registry.py`, `services/worker/quiet_phase.py`.

**Its interface**: `sheet_moves.covers(spec, n)` and `sheet_moves.run(...)` with the arguments and the answer of `quiet_moves.run`, so that who merges can offer it in one line.

**Done when**: 300 random runs of the two laws and of laws near them are equal to the quiet engine's, and a table says what a change costs at N=64 and 256, old and new, with the processor's name.
