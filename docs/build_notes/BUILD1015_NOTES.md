# Build 1015: dex 187 read again on the latest build, its classes numbered as they were first found

**Type: the register and the heal, at the operator's words of 2026-12-08 10:42 and 14:11** (dex 187 sent "as its the
register of all our interesting laws found so far"; "keep building, dont stop until you reached the build that can
heal/integrate the dex from 187 into our latest build"). Made on 1014. No engine, no schema, no frozen source; no output
of a law moves. The per-start ladder planned here moved after the handover (the session's message to the operator,
15:45; their answer of 16:59 and 17:11 shapes it in the next plan).

## What changed

- **A class takes its number in the order its laws were first found** (`names.first_known`,
  `names.numbered_laws(..., first)`). A law's first sighting is the earliest study, campaign and graph number among
  the codes a dex records it under (`seen`: `S177-C12-G1573` reads (177, 12, 1573)). Classes new to the register are
  numbered in that order; a law no record saw comes after them, by its hash as before. A number given is kept.
- **A record's certified classes are numbered before any of its laws is read again** (`dex_groups.numbers_of`,
  `recorded_first_known`): a folder that imports a dex numbers the classes of its certified readings first, by first
  sighting, then the laws read here, each taking its class's number or a new one. A record of unverified prior, as
  dex 187 is (997), numbers nothing of its own: its words are not readings until read again (989), so its laws are
  numbered as they are read here. The record is read once for both (`dex_groups._recorded_parts`).

## Dex 187 read again on 1014, a dry run

Study 191 on 1014 as released, in a folder of its own (`.study_twice_heal1015`, a schema of its own), two workers, 45
minutes, dex 187 in its import folder (376 laws, read in as unverified prior). `tools/dex.py heal` against the folder's
dex of 17:02:34Z (68 laws):

| N | verified | healed | differs | refused | unread |
|---|---|---|---|---|---|
| 64 | 20 | 42 | 0 | 5 | 1,243 |
| 256 | 19 | 26 | 0 | 12 | 1,259 |
| 1,024 | 21 | 24 | 0 | 0 | 1,271 |
| 4,096 | 23 | 21 | 0 | 0 | 1,278 |
| 16,384 to 1,048,576 | | | | | 2,231 |

H1 holds: no seed run here at the record's own length differs in a counter. H2 holds: no zero-temperature seed
certified at its first length here ran longer than the record. At N=4,096, the criterion's size, 14 laws are read here
beside the record's reading of them, 13 with the same eight words; `200411c14202` reads another word at tesseract
(dark in the record), as in 1003's dry run. The rest, priced at the record's own seconds scaled by the work read here:
about 156.5 core-hours, 9.8 hours on 16 workers.

**The register**: the folder numbered the three classes of its 15 laws read at every start (C1 with 2 laws, C2 with
12, C3 with 1) in the order its grouping met them. Read into another folder, the healed dex's 14 certified laws number
the same three classes by first sighting, C1 first seen as `S176-C6-G3562`, C2 as `S176-C11-G4`, C3 as
`S177-C12-G1252`, where their hashes' order gave them 3, 1 and 2: how a merge of the healed dex will number them.

The focus took no law in the 45 minutes, so 1014's class campaigns were not met here.

## Dex 187 on the latest build, whole

Read in as unverified prior (997); every law run again on the record's own seeds under today's rules (study 191);
each seed read verified, healed, differs, refused or unread (1003); the laws read here numbered into the folder's
class register by first sighting (1015); the register carried in the folder's bundles and dex (1013); a class the focus
explores run in campaigns of its own (1014). What is left is the operator's: 191 run whole on the host.

## Duplicates

- **The heal's three vocabularies**, planned to be folded here, are three levels: a seed's (`heal`: verified, healed,
  differs, refused, unread), a law's (`zone_choice`: confirmed, denied, unmatched, carried, read) and a comparison's
  (`register`: to the bit, within the probes' tolerances, otherwise). The fold, a law's verdict read from its seeds',
  changes what the pages and exports say, so it goes with the exports' build on the handover's list.
- The record's conditions and its sightings are read in one pass (`_recorded_parts`), not two.

## The tests

- `tests/unit/test_a_dex_s_classes_are_numbered_as_they_were_first_found.py`: a law's first sighting; classes
  numbered by it, a law no record saw after them, by hash with no sightings; a number given kept; a record's classes
  numbered before the laws read here, a law read with another word taking a new number.
- The 35 test files that touch the dex grouping or a class's number, 154 tests, pass on PostgreSQL.

## Verification

5093 passed, 41 skipped in 1713.57s (3 lanes at once)
