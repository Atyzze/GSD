# Build 934: the zoning as a benchmark, a zone run again from the dex alone by each engine

**Type: a benchmark and data build, on the plan the operator agreed on 2026-12-02 10:08 (the old 931).** Made on
933. It adds a member to the dex a folder writes and a tool that reads a dex with no database; it edits no frozen
source, engine, score, gate, reading or decision, and no running study moves. **Study 184's folder may take it**:
its next dex carries how each chain was run.

## What was asked, and what was not done

* **The zoning as a benchmark**: its unit a class verified again by each engine, no database, a spec and a
  conformance test; its first number the time 184 took to search a recorded zone again. **Acceptance**: one recorded
  zone of 184's dex verified by the Python and the Rust engine from the spec alone, the same to the bit.
* **Why a dex could not do it before**: it recorded what each chain must reproduce (its moves, accepted moves,
  edges, largest degree, work) but not how the chain was run: the job's one-shot policy (its budget, its given
  starts, the work's weights), its sweeps multiplier, its record points. Those lived in the folder's `jobs` table
  alone, so a run again needed the folder's database.
* **Not made here**: the time "184 took to search a zone" as one number. A zone's search is the runs of its laws
  plus the waits between them on a shared fleet; what the record holds is each run's seconds on its host, and what
  the benchmark gives is the same runs' seconds here, set side by side. A class is its zones run one after another;
  no class-wide verdict beyond their sum.

## What changed

* **How each chain was run, in the dex** (`operations/dex.py`, member `executions.ndjson.gz`): one row per way a
  run was made, keyed by the hash of its content (`zone_bench.key_of`): the job's `execution` as the controller wrote
  it, its record points and the engine's version. A folder's own part reads them from its `jobs` table for its own
  laws, paged; each chain row names its row (`run`); a merge keeps every row, and a chain held twice keeps the run
  of either. `dex.json` does not carry them; the README names the member. **The dex's format gains a member and a
  key**; a reader that does not know them ignores them, and a dex without them is still read.
* **A spec that needs no database** (`operations/zone_bench.py`, `gsd-zone-bench-spec-1`): a zone's laws (or every
  zone of a class the register finds, or one law), each with its spec, and every run the dex records of them, with
  how it was run, the digest each chain must reproduce and the seconds it took on its host.
* **Each engine runs it** (`gsd-zone-bench-1`): a job is run as a worker runs one (`scaleflow.run_one_shot`, the
  engine by `engine_registry.simulate_of`) and read back through the folder's own compaction, so a difference is
  the engine's and never the reader's; each chain is compared field by field with the record, and a run is to the
  bit only when every chain is. An engine that does not cover a term of the law says so and is not run (the
  assembly engine).
* **A dex written before 934** records no execution: `zone_bench.rebuilt` makes each run's execution again from
  its study's design in the tree (the design's campaign by its number; its dex campaign laddered to the design's
  verify level), where the campaign is one the design makes. A rebuild is checked by the reading: a wrong one reads
  otherwise.
* **The tool** (`tools/zone_benchmark.py`): `spec` and `run`, in `docs/TOOLS.md`.

## The first numbers: zone 9 of study 184's dex, run again here

Study 184's dex (`dex_184_2026-12-02T08-09-16Z`, written on 927) records no execution, so its runs were rebuilt from
their studies' designs in this tree (`spec --zone 9 --rebuild --to 1024`). Zone 9 (class K12, alone in its class)
holds 5 laws read by 4 sources (study 176's bundle, the folders of 178, 181 and 182); to N=1,024 the dex records 432
of their chains, 360 of them in 45 runs (8 starts a run) rebuilt in 15 ways of running, and 72 of study 178's
campaign 12, a campaign its design does not make, left without. Across the whole dex 28,368 of its 49,556 chains are
rebuilt the same way; only zone 9's were run here.

| engine | sizes | runs to the bit | chains | seconds here | seconds recorded |
|---|---|---|---|---|---|
| Rust | 64, 256, 1,024 | 45 of 45 | 360 | 976 | 284 |
| Python (the reference) | 64 | 15 of 15 | 120 | 633 | 12.6 |
| C | 64, 256, 1,024 | 45 of 45 | 360 | 647 | 284 |
| x86-64 assembly | | not run: it does not cover `square_count` | | | |

**The acceptance holds**: zone 9 of 184's dex, every run of its five laws the dex records to N=1,024, read to the
bit by the Rust and the C engines and at N=64 by the Python engine, from the spec alone; not one field of one chain
differs.

The record's seconds are the fleet's host (`0ffb4c1e3a1e` for 181 and 182; 176's bundle and 178's folder name none)
on the Rust engine; the seconds here are this sandbox's two cores, shared with other work while they ran, so they are
not the host's speed and are no benchmark of it: the number that holds is the record's, 284 s of runs for zone 9 to
1,024 (12.6 at 64, 73.4 at 256, 198.2 at 1,024), the time 184's sources spent running what the zone search would
run again. At N=64 the Python engine took 14 times the Rust engine's time here (633 s against 45 s).

## What moves

* A folder's dex gains `executions.ndjson.gz` and a `run` on each chain it ran; a dex merged from it keeps both.
* No frozen source, schema, engine, reading, zone, class, score, gate or decision.

## Acceptance, line by line

| what | where it is held |
|---|---|
| a zone's central law run again from its spec alone reads to the bit on Python, C and Rust | `tests/unit/test_a_zone_is_verified_again_from_the_dex_alone_by_each_engine.py` |
| a chain that reads otherwise is named with its field; an engine that does not cover a term says so | the same file |
| the dex carries each run's execution through its file and a merge; a chain held twice keeps its run | the same file |
| a folder's dex reads each done job's execution from PostgreSQL, paged, for its own laws; each chain names its run, one with none names none; the file carries them and a spec reads them back | `tests/integration/test_a_folder_s_dex_carries_how_each_of_its_chains_was_run_postgres.py` |
| study 181's eight chains of zone 9's central law at N=64, as 184's dex holds them, read to the bit on C and Rust from executions rebuilt from 181's design; a source, a campaign or a study the tree did not design is not guessed | the same file, `tests/fixtures/zone_9_of_study_184_at_64.json` |
| one recorded zone of 184's dex verified by the Python and the Rust engine from the spec alone, to the bit | by hand, above |
| the full lane green | the Verification below |

## Verification

4541 passed, 41 skipped in 1374.43s (3 lanes at once)
