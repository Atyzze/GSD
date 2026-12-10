# Build 1034: the handover, with study 192 from empty

**Type: a study designed, one read-in mended, and the handover, at the plan of 2026-12-09 21:16**
(`docs/agent/PLAN_1031.md`, its fourth row; the operator at 20:03, "building the handover build design also for the
new build that starts empty as default base explore mechanism, and then depending on how long I wait before adding my
own dex, we should see the majority if not all of its finding already described within the dex no?"). Made on 1033.
No engine, no schema, no frozen source, no decision changes; no output of a law moves. What the fleet runs changes in
one place: a dex that ranks a law it never ran is read in as recorded, not as unverified prior (below), started in
the sandbox first, its PostgreSQL test first.

## What changed

- **Study 192, the default explore from empty** (`resources/readings/study_192_design.json`, `studies.json`): 190's
  blind design (189's grid, starts, ladder, budgets and gates) on four new search seeds drawn at 21:24:16Z, the blind
  chains' seeds from 12; no dex in the import folder at its start, so the register starts empty and the folder's
  classes are its own; `dex_191v4_2026-12-09T18-49-34Z` uploaded on the Dex page when the operator chooses, read in as
  recorded and read again to N=16,384 (decision 4 of 21:16); the early gate measured (decision 3). 191's entry in
  `studies.json` says it stopped and where its final reading is.
- **Its criterion** (`study_192_criterion.json`, committed before any start on the design's hash): E1 blind from
  empty; E2 the upload read in at once (191's M1); E3 the dex read in as recorded or one reading a zone, never every
  law or prior; E4 what the folder found by itself: at an upload 12 hours or more in, the classes its own laws reached
  hold more than half of dex 191's classed laws and fewer than half of its classes; E5 the merge (191's M5); E6 the
  fleet (191's M6); E7 the early gate's chosen setting misses none of the folder's own laws.
- **The pins** (`tests/fixtures/committed_readings.json`): 192's design and criterion added, and `studies.json`
  pinned again with 192's entry and 191's status (stopped, where its final reading is); no other line moves.
- **Its reader** (`tools/study_192_reading.py`): E1 to E7 from a bundle, the folder's dex and dex 191; before any
  upload it says what the folder has found of dex 191 so far, class by class and since when, so the operator can see
  when to upload.
- **A rank is no reading** (`operations/prior.py`, `READING_FIELDS`): a law of a dex with a reading and no run with a
  verdict is prior, and a dex with a prior law is read in as unverified prior, every law run again. `rank` counted as
  a reading, and every law of a dex has one: dex 191 ranks one law it never ran (in zone 544), so all 488 of its laws
  would have been run again in 192. Now `study_seed.read` of dex 191 finds no prior law and `register.mode_for` gives
  it as recorded on its host model.
- **The handover**: `docs/agent/PLAN_1035.md` (where it stands, what 192 answers and when to upload, what 1032 and
  1033 found, the builds proposed from 1035, the operator's questions); `NEXT_BUILD.md` names 1035; the five minutes
  of `HANDOFF.md`, `WHERE_WE_ARE.md`, `OPERATIONS.md` ("Study 192"), `TOOLS.md`, `ROADMAP.md`.

## The dry runs

On 190's bundle of 07:21:32Z, its own campaigns (blind and focus) read as E4 reads them against dex 191's 50 classes
(265 classed laws):

| hours into the blind draw | words reached at 4,096 | dex 191's classes found | their laws |
|---|---|---|---|
| 3 | 33 | 5 | 43 (16%) |
| 6 | 39 | 6 | 107 (40%) |
| 12 | 70 | 9 | 144 (54%) |
| 18 | 95 | 11 | 152 (57%) |
| 24 | 123 | 14 | 156 (59%) |

So E4 predicts the majority of the dex's laws, by class, and not the majority of its classes: C6, C2, C27 and C4 (64
laws) come within about three hours, C9 (26) at eleven; most of the rest are one or two laws each from 187's long
zone searches.

On 191's bundle of 18:56:03Z with its folder's dex and dex 191 (read, not judged: it is 191's): E1 and E3 read
failing, as they should for 191 (two dexes read in, as every law and as prior, their uploads' events dropped with the
focus's older events); E4: the first dex entered half an hour in, the folder's own laws had reached one of dex 191's
classes; E5 holds (488 laws, one held back with a reason, no run without a verdict, 50 classes, no two alike); E6
holds (no idle minute, 1.3% given up); E7 holds (687 of the folder's own laws read at 1,024 and 4,096, none held, none
missed).

## The sandbox

Started here on 1034 (schema `r192`, two workers, the sandbox host `ddebc9387f2c`): `--study 192` made four blind
batches and its focus, nothing read in, the blind draw running at N=64 and 256 within two minutes; the folder wrote its
first dex at once, carrying the compression and the early gate ("no law read at both N=1,024 and N=4,096 yet").
`dex_191v4_2026-12-09T18-49-34Z.tar.zst` uploaded through the Dex page's own route about two and a half minutes in:
the upload answered `"prior": 0` and was read in 7 seconds after its upload event; the register took it as one
reading a zone (the same science from another host model: the dex's chains ran on `0ffb4c1e3a1e`; on that host it
is as recorded), 264 laws held with their readings, 83 zones read again here, the dex check owing 307; its first
runs done at N=64 to 1,024 within two minutes, beside the blind draw. A dex written on the Map page two and a half
minutes after the upload (37 s) carried both readings, the early gate over the one law then read at 256, 1,024 and 4,096. With
`rank` still counted as a reading, the same dex is read in as unverified prior, every law run again (the PostgreSQL
test, run against the rule before its mend).

## On GitHub

1026 to 1034 were made from 1025's archive without the repository attached, and their pages kept that archive's
account of GitHub (871 to 927 on `main`, 928 to 937 open, 938 on as archives alone) while `main` held 1025 (#103,
merged on 2026-12-09). At the operator's ask (2026-12-10 08:29: "alright can you update github too please") they went
up together as `build-1034` on `main` at 1025: one commit a build, each the build's released tree with what `main`
gained beside 1025's archive kept (`import/README.md`, the lessons and history of each push to GitHub, the GitHub
accounts in the notes of 984, 990, 996, 1016 and 1025, and the account of GitHub in HANDOFF and NEXT_BUILD, written
so that it holds at each build), the pages' account of GitHub mended on top, as #104. The mend also takes out of
`docs/WHERE_WE_ARE.md` an ask 1027 had overtaken (apply 1027 to 191's folder).

## The tests

- `tests/unit/test_study_192_starts_empty_and_says_what_it_found_of_a_dex_by_itself.py`: 192 is 190's blind draw from
  an empty register on new laws, its dex read again to both class sizes; its criterion committed on its design; the
  reader says it blind until its upload and the upload read in at once; a dex read in before any upload fails E1; what
  the folder found by itself is matched to the dex's classes by their eight words, a law that reached 4,096 after the
  upload or in the dex's own campaign not counted.
- `tests/unit/test_a_dex_without_verdicts_is_read_in_as_unverified_prior.py`: a law the dex only ranks and never ran
  is not prior, and the dex reads as recorded; a law with a reading and no verdicted run still is.
- `tests/integration/test_study_192_starts_empty_and_reads_a_dex_with_a_law_never_run_as_recorded_postgres.py`: 192
  starts four blind batches and no dex campaign, its chains from seed 12, nothing read in; a dex like 191's, with a law
  it ranks and never ran, uploaded later, is read in as recorded and read again to 16,384.

- `tests/unit/test_the_inputs_are_committed_in_one_place.py` and
  `tests/unit/test_study_187_searches_186_s_zones_again_on_seeds_3_to_5.py` list the designs in the tree and the
  studies' order: both name 192 (the first gate failed on them).

## Verification

5198 passed, 41 skipped in 1448.47s (3 lanes at once)
