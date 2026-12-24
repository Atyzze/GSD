# Brief: study 202, `a283415b` alone

Read `docs/agent/briefs/SIDE_BY_SIDE.md` first. Branch `study-202`.

**The operator**, 2026-12-24 15:45: "focusing on the babe law for the coming study, instead of relying on the dex [...] mainly interested in gathering way more seeds of babe-law"; 17:49: "for the next study/build [...] we are going to only import the babe law and let the dex automatically map that one, see what happens, and meanwhile we do optimization rounds on speeding up that process as best as possible, which the logs should be able to fully report back on".

**What it is.** 201's rules, and:

- **One law.** `import/` holds the JSON that law's page saves (already read: `operations/hand_fed.py`) and nothing else. **No blind draw** (`law_budget` 0: `operations/study_design.py`, `NO_DRAW`), so no worker is taken by another law.
- **Many seeds**, not three: every start, N=64 and 256, a few at 1,024. How many is yours to propose, with its cost in hours of sixteen workers and what the cost rests on (3 to 33 s a run at N=64; 13 to 15 minutes at 256, one seed). A design that needs a new key says so and leaves every older design as it is.
- **Each end is named from its links** by `research/closed_sheets.py` where the last graph is still held, since none is stored: which closed sheet, steps round and long, Betti numbers of its faces (new), or how far from one. An appended reading: no vote in a gate, a score or a class.
- **The lowest energy of `ad81c988`** (-11 a node: `docs/agent/HANDOVER_1147.md`, "4b. The law of triangles") is found by `research/degree_screen.py`, which gives none for it today. `scaleflow/settled.py` asks that function and is frozen: **no run of a study that exists may end otherwise for it**. Show that, or put it behind a key only 202 has.
- **Its criterion is committed before any run**: which share of seeds ends as a closed sheet, by when, with what error; what would count as no. **Its reader** (`tools/study_202_reading.py <log>`) prints that, and for the race of engines: time a run, changes made, the middle seed and the slowest tenth, by engine.

**Your files**: `resources/readings/study_202_design.json`, `resources/readings/study_202_criterion.json` (new), `resources/readings/studies.json`, `tools/study_202_reading.py` (new), `research/closed_sheets.py`, `research/degree_screen.py`, `services/worker/child.py`, `services/worker/quiet_phase.py`, `operations/study_design.py`, `reporting/study_tables.py`,
and the tests that name them. **Not yours**: `services/worker/main.py`, `tests/fixtures/`, `domain/science_identity.py` (say what must be added there; who merges does it).

**Done when**: the study is started in an empty folder with that one file in `import/` (`docs/agent/ENVIRONMENT.md`, section 9, "Starting a study here"), its log is read by its reader, no other law ran, and a copy of 201's design gives the runs it gave.
