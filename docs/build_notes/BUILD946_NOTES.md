# Build 946: the dex of contract 3, its calibration table inside, and a bundle that keeps each evidence file once

**Type: the data layer, on the operator's word** of 2026-12-03 15:53 ("it may however export dex in a new better
format/table/schema, ideally the callibration table also does not need to be rerun and that should be contained
within the dex") and 18:30 (every recommendation of `docs/agent/OVERHAUL.md`). No frozen source, no schema, no
engine changes (`tools/science_freeze.py`: 78 sources, 0 drifted); no reading moves.

## What changed

- **The dex of contract 3** (`operations/dex3.py`, `gsd-dex-3`): `manifest.json` (the science, the register's own
  fields, the calibration table's sha256, its cells hash and a second hash over the cells' science fields alone, each
  table's rows, columns, layout and sha256, one root hash) beside gzip NDJSON tables: zones, laws in zones, one row a
  distinct reading and where each listed reading was made, the chain runs and readings by column, the executions,
  and the calibration table byte for byte. A folder writes its dex in contract 3 (`dex.write`, the folder's own
  table inside); every reader goes through `dex.files`, which reads contract 3 back into the files of contract 2
  after checking every table's hash, so nothing past it changes.
- **`tools/dex.py convert`**: contract 3 or 2 from any dex, nothing in it changed. On dex 185
  (`dex_185_2026-12-03T14-46-25Z`, 5,203,167 bytes, no table): contract 3 with its 7,059,426-byte table inside is
  4,037,046 bytes; read back, its dex.json, chains, readings and executions, and the part a folder reads (laws, zones,
  chains, rungs, executions, science, classes, regions, hosts) are the same in every field as the original's, and
  converted back to contract 2 the same again. Its 14,387 reading rows are 4,686 distinct readings.
- **A fresh folder takes the dex's table** (`operations/dex_table.py`, `calibration/suite.py`): with no table of its
  own, a folder installs the table a contract-3 dex in its `import/` carries, when its cells hash is the one the dex's
  science names, before the tree's seed: no cell measured when the dex was made on this host model, the seed's spot
  check otherwise.
- **A bundle keeps each evidence file once** (`reporting/study_bundle.py`): a campaign's
  `evidence/probe_calibration.json`, `calibration.json`, `schema.json` or `supervisor_tail.log` the same byte for byte
  as one already in the bundle (the table at the bundle's `calibration/probe_calibration.json` first) is left out and
  named in `copies.json` beside the file that holds its bytes; every member stays a plain file. On 185's bundle that
  is 94 MB of 312 unpacked. `tools/collect_calibration.py` and `tools/study_explorer.py` read the bundle's own table
  where a campaign's copy is left out.
- `docs/ARCHITECTURE.md`, "The dex of contract 3"; `docs/TOOLS.md`, `tools/dex.py`.

## Tests

`tests/unit/test_a_dex_carries_its_calibration_table_and_reads_as_before.py`: contract 3 holds every field of
contract 2; a changed table is refused by its hash; a folder and an archive of contract 3 read as contract 2 does,
in any member order, and convert back; a fresh folder installs the dex's table with no cell measured (every way of
measuring refused); a dex from another host model is spot-checked, and one whose cells are not its science's is no
candidate. `tests/unit/test_one_bundle_for_the_whole_study.py`: changed to what is now true, the same table held once
and a copy left out named beside the file that holds its bytes.

## For the operator

- A folder on 946 writes contract 3, which builds before 946 cannot read: `python3 tools/dex.py convert <dex> --out
  <folder> --to 2` writes the same dex in contract 2 for them. A folder on 946 reads dex 185 as it is.
- Optional: apply 946 to 185's folder; its next dex then carries the table and every start's readings it ran.

## Verification

4615 passed, 41 skipped in 1548.51s (3 lanes at once)
