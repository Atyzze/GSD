# Build 1013: a class keeps its number wherever it is read

**Type: the register, at the operator's words of 2026-12-08 14:11 and 14:27** ("keep building, dont stop until you
reached the build that can heal/integrate the dex from 187"; "include the handover build as well"). Made on 1012. No
engine, no schema, no frozen source, no rule of the fleet changes; no output of a law moves.

## What changed

- **A bundle carries the folder's class register** (`tables/class_register.json`, the flag `kept_names` as
  `operations/names.py` keeps it: each class's eight words and the number it was first given), named in
  `tables/README.json` beside the tables.
- **A reading of a bundle takes those numbers** (`dex.part_of_bundle`, `BUNDLE_REGISTER`), and a reading of several
  parts merges their registers (`dex.registers_of`, `names.merged`), so `tools/dex.py classes` gives a class the
  number the folder gave it. Two readings of two bundles of one folder numbered 189's classes apart (the 68 laws of C1
  at 15:53 were C4 at 06:00), because a bundle carried no register and a reading numbered classes in the order it met
  them. A bundle from before 1013 carries none and is numbered as before.

## Left for the handover's list

- The Dex page saying what the register is doing (classing, a class explored, import, export, a backup).
- A reading with no register numbering its classes by when each was first known.

## The tests

- `tests/unit/test_a_class_keeps_its_number_wherever_it_is_read.py`: a bundle's register numbers its reading; two
  bundles of one folder, read apart or together, give every class the same number; a bundle with none reads as before.

## Verification

5087 passed, 41 skipped in 1614.49s (3 lanes at once)
