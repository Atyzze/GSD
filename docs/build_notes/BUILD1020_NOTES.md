# Build 1020: refusals said per start in the exports, the dex's contracts in one home

**Type: the exports and the dex formats, at the operator's words of 2026-12-08 10:15 and 10:42** ("loads of
redundant multiple implementations of the same underlying principles"; "all starts should be considered its own
unique pattern"). Made on 1019. No engine, no schema, no frozen source; no run, decision or reading changes; no output of a law moves (`tools/outputs_of_a_law.py --against` 1019's: 0 outputs changed, both engines).

## What changed

- **The bundle says per start what was refused.** The chains table gives each start's own refusal at its seed's last
  check (`refused_alone`, `study_tables.start_refused`: `BUDGET` where the start ended at its room in the seed's
  budget, 1017; the refusal its own failures give, by `certified.refusal_of`; the seed's refusal for every start where
  the record names no chain, as one before 1017 does or the cap does; null where the start passed the check), beside
  `held_back` and `held_by` (1010). The rungs table names each start refused at a size, with its seeds certified and
  why (`refused_starts`, `rung_starts.refused_of`), which the rung's per-start blocks held since 956 and no row said.
  The tables' README says both.
- **The dex's contracts have one home** (`operations/dex_contracts.py`): `gsd-dex-1`, `gsd-dex-2`, `gsd-dex-3` and the
  rooted 3. The rooted variant (972), written as `gsd-dex-4`, is now written as `gsd-dex-3-rooted`
  (`tools/dex.py convert --to 3r`); one written as `gsd-dex-4` before 1020 is read as it was
  (`ROOTED_UNTIL_1020`, `is_rooted`); **`gsd-dex-4` is freed for 1021's dex of each start**, and asking to write it
  now says so (`written_as`). One reader still takes every contract (`dex.files`); a folder is written in `gsd-dex-3`
  or its rooted form alone (`dex3.WRITTEN`).
- **A law's heal verdict is read from its seeds'** (`heal.law_verdict`, `heal.reading`'s `law_verdicts`), in the
  zone choice's words for a law: `denied` where a seed differs in a counter, `confirmed` where every seed of it is
  verified or healed, `unmatched` otherwise. The seed's words (`verified`, `healed`, `differs`, `refused`, `unread`) and
  the comparison's (`register`: to the bit, within the probes' tolerances, otherwise) stay at their own levels: one
  vocabulary a level, each the one below read up.

## Left for 1021

- The dex's own rows say each start's refusal once the dex is written per start (contract 4).
- Report 28 and the law page say a seed's refusal; their per-start word is read from the bundle's tables meanwhile.

## Duplicates folded

- **Dex contracts in two modules, four names** (`dex.CONTRACT`, `LAWS_FIRST`, `dex3.CONTRACT`, `ROOTED`): one module,
  the two modules' names its aliases; `tools/dex.py`'s own table of contracts gone.
- **The heal's three vocabularies**: a law's verdict now read from its seeds', in one place.

## The tests

- `tests/unit/test_every_export_says_what_each_start_had_refused.py`: each start's own refusal beside its seed's (a
  failure of its own, a trend, a pass, a certified seed, a start cut at its room, a record naming no chain, the cap);
  the rung row names each start refused at its size, and none where every start is read; a law's heal verdict from
  its seeds.
- `tests/unit/test_one_evidence_contract.py`: a dex is written in contract 3 unless the rooted 3 is asked for, named
  `gsd-dex-3-rooted`; a rooted dex written as `gsd-dex-4` before 1020 is read as it was; contract 4 is not written yet.
- The 48 unit test files that touch the dex, the heal or the bundle's tables pass (360 tests).

## Verification

5126 passed, 41 skipped in 1532.49s (3 lanes at once)
