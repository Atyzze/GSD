# The roadmap as a tree of files

Status: built at 1050 (the operator's measurement register file of 2026-12-11, "The roadmap as a tree of files").

Every idea or feature not yet in the code has a file of its own here, in a folder by area. A file is an ordinary page
like the rest of `docs/`, and it says at its top, on a line `Status:`, whether it is built and by which build. A file
built stays in the tree as the record of why the code is the way it is. `docs/ROADMAP.md` keeps what the build being
released owns (the thread, the operator's questions, the planned builds, the standing constraints and the cadence),
so a session can add a file here without touching the shared page.

**At every build plan and handover** the agent reads the tree, takes the items that are ready with their neighbours in
the same folder, and the operator chooses; the plan names the files it takes. A session that settles something ends
by adding a file here or updating one.

| Area | What it holds |
| --- | --- |
| `measurements/` | the measurement register, the seed spread, healing, the readings along a run, the graph archive; the quantum walk beside a reading; whether the probes see eight dimensions |
| `instrument/` | directed edges, the C and assembly engines, a lean Rust engine, a release path for pages |
| `dashboard/` | what the pages show next: the healing board |
| `fleet/` | what the fleet decides and runs: the gates to tune, a lattice called before it runs, a law stopped empty |
| `science/` | open questions about the results: those gated on data, the square lattice's hysteresis, laws and moves for healing; the fewest edges a space needs; the first laws read again by today's instrument (1112); a law known before it runs; what the blind draw fixes; what the rules turn away |
| `pictures/` | what the graphs look like: the film of a run, from its first move to its last, made without storing a graph (1112) |
| `cleaning/` | the running list of what to fold, rename or drop, part of the roadmap from 1122; the cleaning road; which data leaves the tree for the dex, and in which order |
| `far/` | the far road: the open network, a shared mapping effort, every folder its own seed |

`closed_with_reason.md` keeps the items closed before 1050, each with its reason. `tests/unit/test_the_roadmap_is_a_tree_of_files.py`
holds the shape: every file has its `Status:` line, every folder is listed here, and nothing in the tree is empty.
