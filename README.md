# Working files of the hunt for hidden rules (2026-12-23). Never merged.

- `rule_check_rows.tar.gz`: the rows of the 16 finished parts of `tools/rule_check.py`, with their laws. Unpack, then `python3 tools/rule_check.py --rows <folder>/rows --json graph_scale_dynamics/resources/readings/rule_check_judged.json` goes on from them.
- `paper.py`, `known.py`, `wander.py`, `longer.py`: the try-outs before the test, and the 20 times longer runs of the misses.
- `draw/`: the measurements behind `docs/roadmap/science/what_the_blind_draw_fixes.md`.
- `recorder/recorder.diff`: the Rust engine that writes down which changes a run took (`docs/roadmap/science/known_before_it_runs.md`).

The scripts name folders of the session that wrote them; they are here to be read, and need their paths changed to run.
