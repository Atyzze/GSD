# Build 948: each start its own island where a design asks, and the registry of starts

**Type: the run of a seed, on the operator's word** of 2026-12-03 14:21 ("treating each chain start as its own
island makes more sense [...] why not instead just apply the same mean degree cap equally over all chain starts?
same rules, consistency") and 18:30 (every recommendation of `docs/agent/OVERHAUL.md`, decision 6: the frozen run
sources move for the islands path only). **Frozen sources change**, re-anchored by `tools/science_freeze.py
--write`: `engine/chains.py`, `engine/engine.py` and `scaleflow/one_shot.py`; `scaleflow/equilibration.py` did not
need to move. The tied path is the path as it was: `tools/outputs_of_a_law.py --against` the record written on the
untouched tree before any change reads **0 outputs changed**, on both engines.

## What changed

- **The seed policy**: a campaign's `sampling_contract.seed_policy`, tied (the default, not even named in a job's
  execution, so no execution key moves) or islands. Under islands every chain runs to its own end under the same
  rules: the cap ends only the chain that reaches it, and the chain from empty ending ends no other chain
  (`engine/chains.run_chains(islands=True)`, `engine.run_simulation(seed_policy=...)`, `one_shot.run_one_shot`). The
  work budget and the certificate still act on the seed as a whole, named in `docs/ARCHITECTURE.md`, "The seed
  policy and the registry of starts".
- **What islands change, measured** (`tools/islands_effect.py`): of study 185's seeds to 1,024, 2,819 had their
  lattice chains skipped when the chain from empty reached the cap (779 at 64, 880 at 256, 1,160 at 1,024). Sixty of
  them, twenty a size each of its own law, run again in the sandbox with their campaign's own policy: tied, 60 of 60
  are 185's record to the bit; as islands, 120 of 120 twin chains are the same and 360 of 360 skipped chains run
  (`graph_scale_dynamics/resources/readings/islands_effect_1.json`). So islands add chains and move none.
- **The registry of starts** (`operations/start_registry.py`): ring, four four-cycles, ladder, honeycomb, diamond,
  the Laves net and a random 3-regular graph, each registered under its own hash with its dimension, degree, local
  structure and default (ring, ladder, honeycomb and diamond on; four-cycles for laws that make a line; the Laves
  net and the random 3-regular graph off). A campaign names one as `registry:<name>` in its given starts; the
  diamond and the Laves net are built in a box of cells as near a cube as each size allows, so every size of the
  ladder is reached, every node at the start's degree.
- What the plan had beside this and is left to the build that needs it: each start's reference cells (the untouched
  start read by the probes at each size), which the class reader of 949 reads the registered starts against when
  they are on; the starts' trial is the analysis's (16 laws, 2026-12-03), not run again.

## Tests

`tests/unit/test_each_start_runs_as_an_island_where_a_design_asks.py`: a seed whose twins reach the cap runs no
lattice tied and every start as islands, its twins the same to the bit, no policy named being tied; a policy the
engine does not have is refused; every registered start built at its degree on the ladder's sizes; a campaign names
registered starts and the islands policy and the one-shot loop builds them, tied naming nothing.

## For the operator

- Nothing a running folder does changes: tied is the default. 186 runs tied; islands are offered for 187 with the
  four starts above switched on.
- `tests/fixtures/committed_readings.json` moves: `islands_effect_1.json` is pinned.

## Verification

4622 passed, 41 skipped in 1944.67s (3 lanes at once)
