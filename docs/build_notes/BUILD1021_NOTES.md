# Build 1021: the certificate audited per start, and the dex of each start (contract 4)

**Type: the audit and the dex, at the operator's words of 2026-12-08 10:42, 16:59 and 17:11** ("all starts should
be considered its own unique pattern"; each start "its own full chain that can pass the gates on its own history").
Made on 1020. No engine, no schema, no frozen source; no run, decision or reading changes; no output of a law moves
(`tools/outputs_of_a_law.py --against` 1020's: 0 outputs changed, both engines).

## What changed

- **The dex of each start** (`gsd-dex-4`, `dex_contracts.EACH_START`, `tools/dex.py convert --to 4`): the rooted 3
  with one more table, `starts.ndjson.gz` (`dex3.STARTS`, `starts_rows`), a row a law, size and start: its seeds, those
  certified on its own, the refusal most of the rest ended in and every refusal counted (`ends`). It reads each chain
  run's own verdict (`refused_alone`, 1020), which the dex now keeps with `held_back` and `held_by`
  (`dex.EACH_START_KEPT`, only where the record had them, so a run recorded before 1020 reads by its seed's verdict).
  A manifest that says `gsd-dex-4` and names that table is a dex of each start; one that names none is the rooted 3
  of before 1020 (`dex_contracts.each_start`). The one reader (`dex.files`) gives the table back as
  `starts.ndjson.gz`, from a folder or an archive.
- **The certificate audit reads each start** (`research/certificate_audit.each_start_alone`): every run says each
  start's own verdict (`alone`: certified on its own, else the codes its last two checks name it by, and how many
  checks it had), beside the seed's.

## The certificate audited per start (part K, today's rules)

The audit's known answer (part K of `certificate_audit_criterion_1.json`: one term, `edge_count`, whose graph is
G(n, p); 3 sizes, 3 mean degrees, 6 seeds, 54 runs, the cap x64) run again on this tree under the rules in force
(the late run, 992; the twins' split by their spread, 993; the drift widened by lag one), read start by start:

| N | mean degree | seeds certified | each start certified on its own, of 6 |
|---|---|---|---|
| 64 | 2 | 5 | every start 6 but fcc and triangular, 5 |
| 64 | 4 | 6 | every start 6 |
| 64 | 8 | **3** | square, tesseract, triangular and the random start's 6; empty, bcc and fcc 5; **cubic 4** |
| 256 | 2 | 6 | every start 6 |
| 256 | 4 | 6 | every start 6 |
| 256 | 8 | **4** | empty, fcc and square 6; the random start's, bcc, cubic, tesseract and triangular 5 |
| 1,024 | 2 | 6 | every start 6 |
| 1,024 | 4 | 6 | every start 6 |
| 1,024 | 8 | 5 | bcc, cubic, fcc and square 6; empty, the random start's, tesseract and triangular 5 |

47 of 54 seeds certify (993's count, again), and 416 of 432 starts (96%). K2 asks at least 5 of the 6 seeds of every
cell: the seeds hold it in 7 cells of 9 and fail where different starts miss in different seeds (at 64 and 256 of
mean degree 8); the starts, each judged on its own, hold it in 71 start-cells of 72, the one short being the cubic
start at 64 of mean degree 8 (4 of 6, too few effective samples in one seed and drift in the other). Judged per
start the certificate is as sound on the known answer as the criterion asks almost everywhere; judged per seed it
loses a seed to any one start's miss. `tools/certificate_audit.py judge` on these runs: K1 holds (every chain of every
run ends at the known answer's mean degree), K2 does not at the seed (parts B and C were not run here).

## Left for 1022

- A folder writes its dex in contract 3 as before; contract 4 is written by `tools/dex.py convert --to 4` and read by
  every reader. Which contract a folder writes is the operator's to choose (`docs/ROADMAP.md`, "Questions").

## The tests

- `tests/unit/test_a_dex_of_each_start_is_written_and_read_back.py`: a dex of contract 4 written and read back with
  each start's verdict, every chain run kept as written, its document as contract 3's, a run recorded before 1020
  read by its seed's verdict; the one reader reads it from a folder; a manifest of `gsd-dex-4` that names no table of
  the starts is the rooted 3 of before 1020; the certificate audit reads each start on its own (a real run).
- `tests/unit/test_one_evidence_contract.py`: contract 4 is written by name; every contract in `dex_contracts.every`.

## Verification

5131 passed, 41 skipped in 1556.50s (3 lanes at once)
