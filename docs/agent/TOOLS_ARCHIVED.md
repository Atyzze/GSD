# Tools that left the tree

A tool goes here when nothing the gate, the operator's pages or another tool reads it and what it read is finished:
its section as `docs/TOOLS.md` held it, and the last build whose archive carries the file. To run one, take it from
that build's archive (`GSD<N>.tar.zst`, `tools/`). Chosen one by one (964's and 966's notes): most old tools carry
the instrument's known answers or a reader another reader builds on, and stay.

## Left at 966 (last in GSD965)

### tools/map_first_ten.py

Where a study's map starts (856): the laws of one or more bundles read together by `tools/catalogue_reading.py`
under the score in force, a law in two bundles keeping its higher score; the ten that score above 1 and whose law is
rebuilt exactly (from the bundle's ledger by its fingerprint, or from a study's design when given as `STUDY=path`),
by score, depth and id; and for each its partner, the nearest law of the same terms and dynamics, at least 0.001 away,
whose kind at 4,096 differs. It wrote `study_176_first_ten.json` from the two baseline bundles in two minutes.

    python3 tools/map_first_ten.py 174=<bundle> 175=<bundle> --write <file.json>


### tools/engine_diet.py

One seed of a law, each in a process of its own, on the installed Rust engine: its peak memory, its wall and processor
time, its moves a second and a digest of every chain (edges, energy, trajectory, the work counted), so two engines or
two builds are compared on the same seeds. `--engine` names the engine and its door: `rust` (in process, the
default), `rust:c_abi`, `c` (876), `asm` (877, for a law it covers). The laws are `anchor` (the sparse anchor law), `overlaps` (square and
triangle edge overlap) and `curvature` (Ollivier), grown from the eight starts of study 176's design. 875's notes hold
the rows it measured before and after the diet.

    python3 tools/engine_diet.py --law anchor --law overlaps --law curvature --n 65536 [--engine rust --engine c] [--seed 0] [--json <file>]
