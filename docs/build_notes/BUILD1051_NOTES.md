# Build 1051: the graph archive beside the dex

**Type: a store of final graphs, its replay and its readers; nothing a law reads moves** (`docs/agent/PLAN_1049.md`,
its 1051; the operator's file `docs/roadmap/measurements/measurement_register.md`, "The graph archive, and a new check
within an hour"). Made on 1050. No engine, no schema, no frozen source and no decision rule moves; no output of a law
changes: the child files what it already made, after publishing it.

## What changed

- **The graph archive** (`graph_scale_dynamics/artifact_store/graph_archive.py`, `gsd-graph-archive-1`): the folder's
  `var/graphs`, beside its blobs. A final graph is filed under the sha256 its run's record has carried since
  chain-record-4 (`graphs/<N>/<ab>/<sha256>.gsdg`), as its upper rows in 32-bit planes, xz (the standard library's: a
  host installs nothing): about 2 bytes an edge for unordered labels, a lattice next to nothing. Each run's entry (`index/`) holds its origin: the law and its spec,
  the way it was run, N, seed, multiplier, sweeps, engine, the science fingerprint, build, campaign, why it was kept, the seed's verdict and each
  start's own, and that the graph is undirected. Every file is written once; a graph is read back only if its edges
  hash to its name.
- **What is kept** (`graph_scale_dynamics/operations/graph_keep.py`): every start's final graph of each run of a law
  on the push list or done with it, and of each class's central law. The controller writes the list each minute (the
  tick "the graph archive's laws", flag `graph_archive_laws`); the worker reads it at most once a minute, keeps the
  last list read while the database is away, and gives the child the folder and the reason; the child files the
  graphs after publishing (`kept_quietly`: nothing there fails a run) and the job's resource record keeps what it cost.
- **The dex names each archived graph** by the first 16 hex digits of its sha256 (`final_graph` on the folder's own
  chain rows, null elsewhere) and `made_by.graph_archive` counts the archive's entries, graphs and bytes by reason. The
  full digest on every row was left out: 78,793 rows of the dex of 2026-12-11T09:20:37Z would carry 2.5 MB of digests,
  half its chain table.
- **A replay is the archive's check** (`graph_keep.replay`; `zone_bench.run_again`, which the zone benchmark now runs
  through): an entry run again from its law and its way of running, as the child ran it, every start's final graph
  compared byte for byte, on any engine.
- **One command runs a register entry over the archive** (`tools/graph_archive.py read "<entry>"`): the register
  (`gsd-measurement-register-2`) gives each entry `on_a_graph`, its reader of one graph and the keys of the answer that
  are its own (16 entries: the census's, the four probes and the ball growth through `chain_probes`, the curvature, the
  quantum walk); an entry that reads the run, not its end state, is refused by name. A 36th entry, "the final graph's
  name", owns `final_graph`.
- **Runs from before 1051** are kept by running them again from the dex (`tools/graph_archive.py fill`, on a zone
  benchmark's spec), each only where it reproduces its record to the bit; `export` writes chosen entries whole as a tar
  that unpacks to an archive.

## Read in the sandbox

On the dex of 2026-12-11T09:20:37Z, class Kf6250b's central laws (20 zones) at N=1,024, filled on rust: 69 of 71 runs
reproduced their record to the bit and were kept, 478 graphs (552 starts, the rest the same graph twice) in 1.6 MB, 14
minutes in one process here. Two runs of law ded590276fe5 ran a chunk further than their record (3,932,160 moves
recorded, 7,864,320 run again) and were not kept; the zone benchmark's `--branch` reads such a run to its record's
length. One kept entry, replayed on python, rust and c: the same bytes on all eight starts (276 s, 4.0 s, 3.8 s).
`read "cycle rank" --start empty --certified` read its 65 graphs in 1.3 s.

## Not in this build

- The archive is not sent with a transfer: it stays on the host, and the dex carries its counts and the names of its
  graphs. Healing (1054) reads it there.
- A start's graph is kept for every run of a listed law, certified or not; the entry says which, and `--certified`
  chooses. What a size costs on the host is read from the jobs' resource records at Transfer 1.

## The tests

- `tests/unit/test_the_graph_archive_keeps_a_run_s_final_graphs_and_a_replay_gives_the_same_bytes.py`: a graph read
  back to its own edges under its record's digest (empty, small, a torus, random, the bcc lattice at 65,536); written
  once, a changed file found; the child, run on the eight starts at N=256, files all eight under the digests its
  published record carries; a child not asked keeps nothing; **a replay gives the same bytes on python and rust** (and c
  and asm where built), and names a start whose bytes differ; a register entry run over the archive reads what its
  reader reads on the graph, and one with no reader is refused; a fill keeps only a run to the bit; an export unpacks to
  an archive that checks; the laws kept; the worker told once the controller marks a law, the last list standing while
  the database is away; a failure to keep never fails a run.
- `tests/unit/test_the_measurement_register_names_every_value.py`: every reader answers every key it names.
- `tests/integration/test_a_folder_s_dex_carries_how_each_of_its_chains_was_run_postgres.py`: the folder's dex names
  an archived chain's graph and no other, and keeps the name through a write and a read.
- `tests/unit/test_a_study_bundle_holds_the_focus_while_it_is_made.py`: the archive's laws are marked while a bundle is
  made, as the push and the dex pass are.

## Verification

5324 passed, 41 skipped in 1897.59s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.76s (0:03:03)
