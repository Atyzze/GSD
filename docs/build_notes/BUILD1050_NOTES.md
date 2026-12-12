# Build 1050: the roadmap as a tree of files, and the measurement register as one list

**Type: documents and a register that reads the code, nothing moving** (`docs/agent/PLAN_1049.md`, its 1050; the
operator's file of 2026-12-11, "GSD measurement register: metrics, probes and experiments", items 1 to 3 of "The
order for the next agent"). Made on 1049. No engine, no schema, no frozen source, no decision rule and no output of a
law moves; no file of the science fingerprint is touched: the register points at the code where it lives.

## What changed

- **The roadmap is a tree of files** (`docs/roadmap/`, its page `docs/roadmap/README.md`): one file an idea not yet in
  the code, in a folder by area (`measurements/`, `instrument/`, `dashboard/`, `fleet/`, `science/`, `cleaning/`,
  `far/`), each saying at its top on a `Status:` line whether it is built. The operator's file is the tree's first,
  as written (`docs/roadmap/measurements/measurement_register.md`). `docs/ROADMAP.md`'s cleaning road, far road, open
  questions and unscheduled items moved into the tree, one file each (the unscheduled list's twelve items, its gates
  to tune and its closed items); the page keeps what a build being released owns (the thread, the questions, the
  planned builds, the standing constraints, the cadence) and points at the tree.
- **The measurement register as one list** (`graph_scale_dynamics/resources/register/measurement_register.json`,
  `observability/measurement_register.py`): 35 entries (20 metrics, 7 probes, 8 experiments), each with the fields of
  the operator's file (name, kind, definition, reference, version, calibration, criterion, vote, where its values land,
  cost, since) and one more, whether it carries over to directed graphs; 6 rules that read the register; and the keys
  a record carries beside its readings. The seed spread (1053), healing of the law's own space (1054) and replay with
  dense recording are in it, unbuilt, with no vote. Its page is `docs/MEASUREMENT_REGISTER.md`, written from the file
  by `tools/measurement_register.py page --write`.
- **Its check** (`tools/measurement_register.py check --dex <dex> --bundle <bundle>`): on the dex of
  2026-12-11T09:20:37Z and the bundle of 09:22:44Z every one of the 177 values they carry (each table's columns, a
  start's readouts, the run's work parts, the probes read along a run) is owned by exactly one entry, rule or key;
  every reference names a file and a name defined in it.

## The tests

- `tests/unit/test_the_measurement_register_names_every_value.py`: every value of the operator's dex and bundle
  (`tests/fixtures/register_columns.json`, recorded from them) named once; every entry points at code that exists, a
  planned one at its build; no name twice; every field a known value; a probe built with its calibration; the new
  entries unbuilt and without a vote; the page written from the file.
- `tests/unit/test_the_roadmap_is_a_tree_of_files.py`: every file of the tree has its title and `Status:` line, every
  area is on the tree's page, the shared page keeps what a release owns.
- `tests/unit/test_repository_hygiene.py`: `docs/MEASUREMENT_REGISTER.md` among the canonical pages.

## Verification

333 passed in 127.03s (fast lane, 56 test files); the capacity lane, alone after it: 6 passed in 183.69s (0:03:03)
