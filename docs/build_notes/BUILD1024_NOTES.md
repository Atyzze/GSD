# Build 1024: the heal applied and merged, each class with its centre and bounds

**Type: the dex, at the plan of 2026-12-08** (`docs/agent/PLAN_1016.md`, its eighth row; `docs/agent/PLAN_1007.md`'s
1010: "189 and healed 187 merged ... classes matched, each class's centre and boundaries from the merged known-good
readings"). Made on 1023. No engine, no schema, no frozen source; no run or decision changes; no output of a law moves
(`tools/outputs_of_a_law.py --against` 1023's: 0 outputs changed, both engines). **The merged
dex itself is not written here**: it is the dex of study 191's folder that heals 187 (191 run whole on the host, about
157 core-hours), and the merge waits on the operator's word that 189's blind mapping is confirmed. What the sandbox can
make is made: the press that applies a heal and merges it, every dex's classes with their centres and bounds, and a
dex's class numbers kept when it is read as a part.

## What changed

- **The heal applied** (`heal.applied`, contract `gsd-heal-applied-1`, `heal.APPLIED_RULE`). A record read against the
  dex of the folder that read it again becomes one part: the folder's own rows and readings (`part_here`), each row
  with its seed's verdict (`heal`: verified, healed, differs, refused, unread; nothing for a size the record never
  ran) and whether its reading is taken (`taken`); the record's rows beside them, each with its verdict and never
  taken (unverified prior). A law every seed of which is verified or healed takes its readings made there; a law with
  a seed that differs takes none, there or in the record, until it is read again (its rungs dropped, its entry kept as
  prior, `prior.stripped`); a law with a seed refused or unread takes what the folder read where its own seeds are
  certified. The log (by size, by law with each law's verdict by `heal.law_verdict` of 1020, the count of each
  verdict, the laws denied) is written into the dex as `heals`.
- **`tools/dex.py make <parts> --heal <record> <the folder's dex>`** merges the record so healed after the parts
  named, and says the seeds' verdicts, the laws' verdicts, the laws taking no reading, how many of the healed record's
  classes matched a class of the parts named by their words and how many are new, and the classes with their centres.
- **A dex's class register comes back with its part** (`dex.part_of_dex`, `kept_names`). Before 1024 a dex read as a
  part lost its register: `tools/dex.py make` of two dexes numbered their classes afresh, and `tools/dex.py classes`
  could number a dex's classes otherwise than the dex did. Now the parts keep their numbers in the order named and a
  later part's classes are matched to them by their words (`names.merged`, as a bundle's register has been since 1013).
  A folder reading a dex in still writes its own register over the parts' (`dex._assembled`), as before.
- **Each class's centre and bounds** (`dex.class_groups`, `dex.with_centres`, `dex.CENTRE_RULE`). Every class row of
  a dex's table held `centre: null` since 1002. Now it holds the class's centre and its `groups`: its laws by
  signature (terms, dynamics, parameters), in each the zone choice's centre over the focus plan's confirm radius (0.1:
  the law with the most others within it, then the nearest to the rest on average), the laws near it, the mean and
  widest distance from it, and each parameter's least and greatest over the group; the class's centre is its largest
  group's. Only laws classed from certified readings at 4,096 and 16,384 are a class's laws, so the bounds are of
  known-good readings; in a merge with a heal, a law denied takes no reading and is in no class.

## What the merge on the host is

1. Study 191 run whole on the host, its folder's dex written, and `tools/dex.py heal <dex 187> <dex of 191's folder>`
   read first (its criterion, H1 and H2).
2. The operator's word that 189's blind mapping is confirmed.
3. `python3 tools/dex.py make <dex 189> --heal <dex 187> <dex of 191's folder> --out <folder> --label 189_187h`: 189's
   class numbers first, the healed record's classes matched to them by their words.
4. The merged dex read by `tools/dex.py classes` and `tools/dex.py register`, and read into a folder of its own to test
   (`docs/agent/PLAN_1007.md`'s "the old dex imported to test").

## Not made here, and why

- **The merged dex** (above): it needs 191's run and 189's confirmation.
- **A heal applied at each write of a folder's dex** (the operator's choice, open since 1009: applied at each dex
  write and logged, or offered and applied by a separate press): this build makes the press; applying it at each
  write of 191's folder waits on their word.

## Duplicates folded

None new, and none made: the heal applied reads the seed's verdict (`judged`), the law's (`law_verdict`), the folder's
own rows (`part_here`) and the prior entry (`prior.stripped`) as they are; a class's centre is the zone choice's
(`zone_choice._centre`) over the neighbourhood's distance, no second rule.

## The tests

- `tests/unit/test_a_healed_record_is_merged_with_another_dex.py`: the heal applied (a record of four laws read again:
  one verified, one healed, one differing, one unread; the readings made there taken for the first two, none for the
  third, the fourth kept as prior; the record's rows beside, never taken; a size the record never ran read by the
  folder's own rules; the log in the dex); a merge keeps the first part's class numbers and matches the rest by their
  words; each class's centre and the bounds of its laws; a dex's register read back, and the tool merging a healed
  record after a dex named, on archives written and read back.
- Every unit test that reads a dex, a heal or a class table passes unchanged (20 files, 125 tests).

## Verification

5144 passed, 41 skipped in 1881.60s (3 lanes at once)
