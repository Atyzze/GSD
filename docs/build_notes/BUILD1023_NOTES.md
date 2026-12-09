# Build 1023: past chains replayed onto a time grid, every probe group recorded at each stop

**Type: a reading tool, at the plan of 2026-12-08** (`docs/agent/PLAN_1016.md`, its seventh row; its shape at
`docs/agent/PLAN_1008.md`'s 1014). Made on 1022. No engine, no schema, no frozen source; no run, decision or reading
of a law changes; no output of a law moves (`tools/outputs_of_a_law.py --against` 1022's: 0 outputs changed,
both engines).

## What changed

- **A past run replayed onto a time grid** (`research/replay_grid.py`, contract `gsd-replay-grid-1`). A run a dex
  records is run again from its seed as the record ran it, from a zone benchmark's spec (its one-shot policy's given
  starts, mean-degree cap and seed policy, its record points, proposal locality and engine version): stopped at a
  quarter, a half and three quarters of the law's declared sweeps, at the declared sweeps, and at each doubling of
  them to the record's own length (the longest chain's moves over N), each stop resumed from the last one's
  checkpoint. At each stop every chain still running is measured by every registered probe group
  (`probe_groups.current_fingerprints`: the geometry and each group of `probes/`), the readings filed under the
  group's fingerprint with the processor seconds that group took on that chain; the seconds are summed per group over
  the runs (`priced`). The replay's end is compared with the record by the zone benchmark's digest. This is the
  recording along the run made general: any group, registered now or later, read on a run's own path at its own
  price, with nothing in the score, a gate or a decision reading it.
- **`tools/record_by_replay.py <spec> --engine ... --out <record.json>`**: per engine, the runs replayed and how many
  ended where their record ended, the stops, and per group its fingerprint, the chains it measured and their seconds;
  `--no-record` replays alone. Exit 0 when every run replayed on every engine ends where its record ended.

## Not made here, and why

- **A chain cut at its own room** (1017) is replayed without its room and reads apart: a room is priced from the work
  predicted at each chunk, and the replay's stops are not the record's chunks. No record of the host's has a room yet
  (189 and 190 ran on 998 and 1006); when one does, the replay says so per run rather than ending anywhere.
- **The packing pre-check** (`docs/agent/PLAN_1008.md`'s 1014, nodes classed by degree and triangles against link
  type on 190's laws replayed to 4,096) waits on the operator's channels and on a dex of 190 with its executions; the
  replay it needs is this build's.

## Duplicates folded

- **Three loops comparing a run's chains with the record's digest** (`zone_bench.run_job`, `zone_bench.branch_job` and
  the replay's) are one, `zone_bench.apart_of`. `branch_job` compared a chain's termination where the record's was
  truthy, the fold where it is not None: the same on every record, whose termination is a reason or nothing.

## The rehearsal

Study 190's design run here for ten minutes on 1022 (two workers, 96 seeds done, all at N=64), and a zone benchmark's
spec made from the folder's own tables (`zone_bench.spec_of` on the chain rows and executions a folder's dex is made
of; the dex the folder wrote holds no law, none having scored in ten minutes): `--sample 8` took 8 laws from campaigns
1, 2 and 4, with 23 runs, every one with its execution. `tools/record_by_replay.py` replayed all 23 onto their grids
(7 to 10 stops each, 190 in all, to lengths of 240 to 3,328 sweeps): **23 of 23 ended where their record ended, on
Python (replayed alone, 255 s) and on Rust (recording, 198 s)**. On Rust every chain still running was measured at
every stop by both registered groups, 1,457 chains each: the geometry took 175.6 processor seconds, the quantum walk
5.3; 21 of the 184 chains ended at the mean-degree cap before their run's end and were not measured after it. The
records' own engine seconds were 4.4: at N=64, every group at every stop costs about forty times the run, nearly all
of it the geometry's, the price a criterion naming a group along the run would pay.

## The tests

- `tests/unit/test_past_chains_replay_onto_a_time_grid.py`: the grid (the quarters, then each doubling, the run's own
  end a stop); a run replayed onto the grid ends where the stored run ended to the bit, on the Python engine at 64 and
  Rust at 256; each stop records every registered probe group under its fingerprint with its own price; the tool on a
  dex's run (a spec the zone benchmark makes of it): replayed alone on Python and recorded on Rust, each stop filed by
  the group's hash and the prices summed; a record that ended inside a chunk counted apart, not replayed.
- The zone benchmark's tests pass on the fold unchanged.

## Verification

5140 passed, 41 skipped in 1786.53s (3 lanes at once)
