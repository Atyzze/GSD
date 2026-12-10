# Build 1026: study 191 ready, the merge: a dex uploaded on the Dex page, each dex its own read-in

**Type: the dex and its read-in, at the operator's words of 2026-12-09 08:36 and 09:28** ("the main goal is being
able to heal/import/merge two-dexes that are in the import folder"; "how do we merge our data into 1 new best of two
dex?"; "there should be an upload button perhaps on the dex page itself"; at 09:28, "all as recommended" to the plan of
1026 to 1040, `docs/agent/PLAN_1026.md`). Made on 1025. Study 190 read at its last bundle; study 191 designed as the
merge, its criterion committed before any start; a dex uploaded on the Dex page; each dex read in keeping its own
mode, progress and price; a dex's laws run again on the seeds its record ran them on; 191 rehearsed here.

## Study 190, read at its last bundle (2026-12-09T07:21:32Z), its final reading

Build 1006 the whole run, from 2026-12-08 06:08Z to the bundle (25.2 hours): 9,898 laws, 9,279 drawn blind in four
batches (2,291, 2,288 and 2,199 of 2,500 in batches 2 to 4, so a progress reading) and 619 in class work; 102,928 run
attempts, 276.1 core-hours. **All ten predictions hold** (`tools/study_190_reading.py`): P1 50.2% drawn at zero
temperature (band 47.0% to 54.0%); P2 and P3 above 187's census at every size (zero temperature 91.6% to 94.2%
certified at 64 to 4,096, equilibrium 64.0% to 75.6% at 64 to 1,024); P4 every chain row with its seed's end and
verdict; P5 no law left live whose last buy made no work; P6 no classed law reads another dimension from empty or
random, the most common class under 916 "keeps fcc" (48 of 106); P7 no idle minute in the last hour (100 seconds in
all); P8 no frozen law mapped ring by ring; P9 the 3 laws mapped had their terms switched off first; P10 1.7% of the
core-hours in runs that gave their slot up. By decision 5 below this is the blind mapping confirmed.

- **The fleet**: the blind draw 246.9 core-hours (87%), class work 24.9, the push 10.6; one stop of 39 minutes on the
  8th (a fleet shutdown, outside P7's hour). 1,077 runs of 677 seeds, of 205 laws, ran again in another campaign
  (11.9 core-hours, 4.3%: 1030's work). 12,785 longer chains (991), 84.8 core-hours, 61% of them certified, 1,357
  past their size's budget, up to 16 times (1009 makes the budget a hard maximum in the blind draw).
- **The science**: 124 finds, 118 scoring on a lattice start, six from empty or random, all lines (d 1.06 to 1.25);
  106 laws in 19 classes; the three lucky hits are a threshold passed (S190-C4-G859, S190-C3-G21796: one piece at
  mean degree 2.1 to 2.4) and a reading rising with N (S190-C7-G246, d_V 1.74, 2.24, 2.64): no space.
- **The two dexes** (`tools/dex.py classes`, `register`): dex 190, 106 laws, 13,809 runs each with its verdict, on
  seeds 6 to 8; dex 187, 376 laws, 74,032 runs none with a verdict, on seeds 0 to 2 (197 of 2,175 law-sizes on 3 to 5
  alone); no law in both; 9 of 190's 19 classes share their eight words with one of 187's. Today's press on the two
  (here only) keeps 190's numbers but classes 187's laws on unverified readings (133 of 152 classes): its `read_part`
  does not keep prior apart as a folder does (1028).

## What changed

- **A dex uploaded on the Dex page** (`operations/imports.receive`, `services/api/focus_route.upload`, the web front
  streaming it): "upload a dex or study bundle" beside the import folder, admin only, same origin, sent as
  `application/octet-stream` up to 4 GiB; the name kept (letters, digits, `.`, `_`, `-`), never replacing a file the
  folder holds, its first bytes zstd's, read whole before it is renamed into place, the part file gone on any
  refusal. The upload writes an event in the folder's trail; the controller reads a dex in at its next pass, within a
  minute, as if put there by hand.
- **Each dex read in keeps its own read-in** (`operations/register.py`, `reads`): its mode, why, host, when and its
  progress, laws judged of its own; the dex check judges a law beside its own record's prior flag
  (`dex_check.prior_laws`, `dex.with_decisions`); a dex read in after a zone was chosen is judged all the same
  (`dex_check.keep` no longer returns before its laws); the sync's title and the dex document say every read-in
  (`dex_groups.check_title_of`, `register.check_of`, `tools/dex.py register`). On 1025 a second dex overwrote the
  first's mode.
- **A dex's laws run again on the seeds its record ran them on** (`operations/recorded_seeds.py`, the flag
  `dex_recorded_seeds`; `DecisionStore.seeds_for`): size by size, lowest first, filled from the campaign's own where
  the record ran fewer; in the dex campaign and the verify only. On 1025 every dex law ran on seeds 0 to 2, so dex
  190's (6 to 8) would have found no chain of its record to compare with, and 197 of 187's law-sizes none either.
- **Each dex's price on the Dex page**: the import list carries each dex's record seconds by size and how many of its
  laws carry a reading of their starts; the row says what reading it again to the study's level costs by those
  seconds, on the folder's workers, and how it will be read.
- **Study 191 designed** (`study_191_design.json`: 190's design on four new search seeds, blind chains' seeds from 9,
  the dex read again to N=16,384), **its criterion committed before any start, the sandbox's included**
  (`study_191_criterion.json`, M1 to M6) **and its reader** (`tools/study_191_reading.py`), run dry on 190's bundle
  before the criterion was committed. The heal-only 191 of 1002, which never started, is replaced; its two tests go.
- `tests/fixtures/committed_readings.json` moved: `study_191_design.json` and `study_191_criterion.json` (made anew
  for the merge, never run before) and `studies.json` (191's entry). No output of a law moves: no engine, probe or
  decision source changed; which seeds a dex's laws run on does (above).
- **Duplicates folded**: the web front's body length read once (`streaming.body_length`), the API's content-type
  check one function for JSON and the upload. Left: the press's own `read_part` beside `prior.kept_apart` (1028).

## The rehearsal: 191 on this tree, both dexes uploaded on the Dex page

Two workers in a schema of its own, from 09:10:58Z: four blind batches, 320 laws; at 18 minutes 351 runs done at
N=64, 240 waiting at 256. **Dex 190 uploaded at 09:31Z through the Dex page in a browser** (Chromium on the admin
link, the file given to the page's file input as the button's chooser gives it): "uploaded dex_190_2026-12-09T07-20-07Z.tar.zst (1.3 MiB): dex of study 190, build 1006, 106 laws; it is read in
at the next dex pass, within a minute"; read in the same second as its upload event (09:31:16Z). **Dex 187 uploaded
five minutes later**, during 190's check, to try the harder order: read in 20 seconds after its upload event, 376 laws
as unverified prior; one check of 482 laws, the register naming each dex with its own mode. The blind draw waited
from the first upload (374 runs done at 64, the same 14 minutes later), the dex's laws first, as the fleet's order
says. Every one of the 174 jobs of dex 190's laws carries seed 6, 7 or 8, none a seed its record did not run at that
size; 482 laws' record seeds noted. No law was judged in the time (two cores: the page said 139 hours left). The folder's
dex written at 09:46:43Z holds 8 of the two dexes' 482 laws, the other 474 held back with a reason, no run without
a verdict. Its bundle of 09:46:20Z, read by `tools/study_191_reading.py` (45 s): **M1 holds** (0 and 20 seconds),
**M2 fails** (below), M3 and M4 not yet, M5 holds so far (4 classes, none of dex 190's numbered otherwise), **M6
holds** (no idle minute; 2.3% of 0.7 core-hours given up). No error or traceback in the fleet's logs; stopped by its
own interrupt at 09:52:19Z (durable state kept), the schema dropped and the folder removed.

**Found: dex 190 is read in as every law, not as recorded.** Its 106 laws carry no reading of their starts (a dex of
1006 writes none; `register.has_reading`), and the register takes a dex as recorded only where they do, on any host.
So on the host every law of dex 190 runs again on seeds 6 to 8 and is compared chain by chain with its record: about
3.4 core-hours by the record's own seconds, about 13 minutes on 16 workers, where one reading a zone would have been a
few minutes. The plan said "as recorded" from the host and the science alone; the dex was not read for it. 191's
criterion and design were committed before this was seen and are not changed: **M2 will read failing on its words
"dex 190 as recorded"**, its other clauses read as written. The Dex page now prices dex 190 as "every law run again:
an older dex, it records no reading of its laws' starts to carry" (it said "at most ... read in as recorded").

## For the operator

1. **Start 191 on 1026 now** (recommended): dex 190's laws all run again, which also tests whether today's engine
   repeats 190's record chain by chain on its own seeds; about 10 minutes more than as recorded; M2 read failing on
   that clause alone, named here before the start.
2. Or hold 191 for 1027, which would read a dex of 1006's readings from its own chains so it is taken as recorded:
   191 starts a build later.

Moment 1, in a new folder on 1026: `uv run python main.py run --allow-host <host> --study 191`; at about 30 minutes
"upload a dex or study bundle" on the Dex page with `dex_190_2026-12-09T07-20-07Z.tar.zst`; once the Dex page says
190's check has ended, `dex_187_2026-12-06T21-43-59Z.tar.zst` the same way (`docs/OPERATIONS.md`, "Study 191, the
merge"). Then a bundle and the folder's newest dex (`export/dex_191_*.tar.zst`) about an hour after 187's upload, a
progress reading; the judged one once dex 187's laws have read to N=16,384 (about 71 core-hours by its record, 4.4
hours on 16 workers).

## The tests

- `tests/unit/test_a_dex_is_uploaded_into_the_import_folder.py`: an upload lands byte for byte under its own name and
  replaces nothing; a bad name, a file not zstd or cut short is refused; through the web process only with the admin
  token, from the page's own origin, as octet-stream.
- `tests/unit/test_a_dex_s_laws_run_again_on_their_record_s_own_seeds.py`: a record's seeds by size, lowest first,
  filled from the campaign's own.
- `tests/integration/test_two_dexes_read_into_one_folder_each_keep_their_own_read_in_postgres.py`: a dex as recorded
  and a prior one read in after a zone was chosen, each with its mode, progress and prior flags, the prior one's laws
  queued on its record's seeds 3 to 5, both judged; the import list counting their laws with a reading (2 and 0).
- `tests/unit/test_study_191_draws_blind_and_reads_two_dexes_in_as_they_arrive.py`,
  `tests/integration/test_study_191_starts_blind_and_reads_a_dex_uploaded_while_it_runs_postgres.py`: 191's design,
  criterion and reader; a folder on it starts four blind batches and reads a dex dropped later to 16,384 on its seeds.
- `tests/ui/dashboard_smoke.js`: the upload, each dex's price, an older dex read whole, two dexes' register line.

## Verification

5161 passed, 41 skipped in 2038.59s (3 lanes at once)
