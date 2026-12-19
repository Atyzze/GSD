# Build 1103: an archive that unpacks past its ceiling is refused; the passphrase after #; the readers held by the freeze

**Type: a fix of the door and the imports.** Made on 1102. Nothing a study runs or reads changes. 1106 is the build to apply.

## An archive refused past a ceiling

1098's review: a 19 KB archive whose one member was 600 MiB of spaces was read whole into memory at the import's door (1.8 GB to read). Now
`operations/dex._read_archive` counts what the members unpack to as it reads them and stops at 100 times the archive's size, or 64 MiB where that is
more; the import page says why (`imports.read_one`: "unpacks to more than ..."). A dex's or a bundle's members are gzip already, so a real one unpacks to
a few times its size: 194's dex 17.7 MB to 20.3 MB, its bundle 50.9 MB to 136 MB. The tables inside a dex are inflated the same way
(`dex3.inflated`, 200 times or 64 MiB; the most a real table of 194 inflates is 55 times), a gzip of two members read whole as before.

## The passphrase after #

`?snek=<passphrase>` was taken out of the address by the page, but the first request had carried it to the web process and to every proxy before it,
whose logs keep it: the roadmap's question of a new passphrase came from that. Now `#snek=<passphrase>` is taken first: what follows `#` never leaves the
browser. `?snek=` is still taken, so links made before work; `docs/OPERATIONS.md` says the difference. The browser check holds that a passphrase after `#`
reaches no request (`tests/ui/door_check.js`). The passphrase's minimum length is as it was: a longer one would lock out the passphrase in force, and a
new one is the operator's (`docs/ROADMAP.md`, "Questions for the operator").

## The readers held by the freeze

A study is read on the reader its criterion was committed with, yet the readers sat outside the freeze (the outside review of 2026-12-18): a change to how
194's bars were judged would have gone through unseen. `domain/science_identity.READER_FILES` names them: `research/behaviours.py`,
`observability/conditions.py`, `observability/rung_starts.py`, `research/landscape.py`, `operations/retired.py`, `scheduling/run_length_floor.py`,
`tools/study_194_reading.py`, `tools/floor_audit.py`. `tools/science_freeze.py --write` writes their digests under `readers` beside `files`, and
`tests/contract/test_science_freeze.py` fails when one moves without it. They are no science source: the science fingerprint, and so every analysis,
does not move with them.

## Outputs of a law

None moves: nothing under `engine/`, `scaleflow/`, `measurements/` or `decisions/` changed.

## Verification

5640 passed, 41 skipped in 1868.57s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.70s (0:03:03)
