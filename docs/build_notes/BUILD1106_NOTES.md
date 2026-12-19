# Build 1106: study 195, committed and tried; a member of the dex runs, whatever its starts did at 4,096

**Type: a study's design, criterion and law list, and one change to what a study of the dex runs.** Made on 1105. This is the build to apply:
study 195 starts on it.

The operator, 2026-12-19 01:15: "keep building until 1106 where we can start study 195 with it, dont stop until that build is ready to go". What 195 is
was decided before (`docs/agent/NEXT_BUILD.md` of 1099 to 1105, "Study 195, what is decided"): the dex's laws alone, all eight starts, to 65,536; no blind
draw (2026-12-17 19:10), no gate and no skip rule (2026-12-19 00:57); a law in the dex where a space probe reads it at N=4,096 or above (01:10, built at
1104); the three rules built for it at 1095 to 1097.

## Study 195

| part | file | what it holds |
| --- | --- | --- |
| design | `study_195_design.json` | the 754 members of `dex_194_2026-12-18T23-20-51Z` (672 a space probe reads at 4,096 or above, 82 not read at 4,096 on three seeds yet), each run again on its record's own seeds to N=65,536 from its eight starts; its 306 archived laws held at import; one blind campaign with a law budget of 0, paused at its start; every gate at a share of 1 and no `gate_from`, in the dex and out; `engine.any_start_climbs`, `engine.one_length_from: 1024`, `engine.no_longer_past_budget`, `limits.run_length_floor_from: 256`, `dex_readings.floor_from: 256`; 194's ladder and budgets; the focus by hand, no zone, no push |
| law list | `study_195_laws.json` | the 754 members, each with its spec, label, last class and sizes; the 306 archived laws, each with its reason (121 read at 4,096 or above and by no space probe, 185 with nothing left to read there either) |
| criterion | `study_195_criterion.json` | T1 to T6 below, committed before 195's first start, with the design's and the list's sha256 |
| reader | `tools/study_195_reading.py` | T1 to T6 on a bundle, held by the science freeze beside 194's reader |

The bars, each from 194's own reading of the same laws (`numbers_from`):

- **T1, the numbers hold**: no member differs from its record on a chain of one seed and one length. Judged at the first that differs, while it runs
  too (the check's running comparisons, `dex_check.run_so_far`). 194: 0 of 710.
- **T2, the archive is not run**: no chain of any archived law. Judged at the first.
- **T3, the floor holds seed by seed** from N=256 (`tools/floor_audit.py`, "missed" at zero). 194, from 1,024: 0 of 8,322.
- **T4, no word outside the six.**
- **T5, read up the whole ladder, no fewer than in 194**: at least 619 members read at 65,536 from some start, at least 402 from all eight; every
  other member named with how it ended.
- **T6, read again**: at least 616 members read by a space probe at 4,096 or above in 195's own runs; every other member named, each a law the compare
  page may show leaving the dex.

T5 and T6 are judged once every member is read at 65,536 or has ended; before, they are counted and not judged. Scored beside them: the shadow's
classes (1105) and the degree predictor. Who leaves the dex and every number that moved: the page "two dexes compared" (1101), or `tools/landscape.py`
on dex 194 and the dex 195's folder writes.

Priced from 194's own runs of the same laws: 352 worker hours for the 754 members in 194; with one length a law from 1,024, about 367; and up to 46 more
if the 82 members not read at 4,096 yet all reach 65,536 (0.56 hours a law read there took in 194).

## Who is in the dex, as 1104 was mended

1104's first release failed (26 tests of a dex read in): it archived a law with no reading at 4,096 at all. 1104 as released judges only a law read at
N=4,096 or above on three seeds (`retired.judged`); a law not read there yet stays in the dex and runs. On dex 194 that puts 82 laws back, 52 of them
laws 194 ran and stopped below 4,096 (41 laws of 194 stopped only because their start from empty refused the size for the seven others, which
`engine.any_start_climbs` mends here). The list, the design's words, the criterion's numbers and its sha256s were written again on it; T5's and T6's bars
do not move, none of the 82 having been read at 65,536 or by a space probe at 4,096 in 194.

## A member runs, though every start ended at rest at 4,096

1104 kept apart, beside its archive, a law with nothing left to read at 4,096 that a space probe read above it, in the dex and not run: two in dex 194
(41a948e02a48, c93e82b21c31, every start empty at 4,096, a space probe reading at a larger size on fewer than three seeds). The first trial of 195 here held
them at import, 390 laws in all, and ran 670. The rule agreed on 01:10 is that a member runs and the archive does not, and 195 is there to verify the
numbers: they run (`retired.runs`). The import now holds only what the archive holds (`operations/study_seed.py`), says how many by each reason
(`retired.beside`), and the Dex page, a law's page and the dex's counts no longer call those two "not run". A mark written before 1104, which has no
`read`, keeps its law a record only as before.

## The trial here

`main.py run --study 195 --workers 2 --wall 1500` in a fresh folder of this tree, `dex_194_2026-12-18T23-20-51Z.tar.zst` alone in its `import/`
(`docs/agent/ENVIRONMENT.md`, section 9), with a full release of 1101 running beside it on the same two cores, on 1104 as first built:

    created Campaign 1 (no law drawn blind: a law budget of 0, paused at its start), study 195
    the dex dex_194_2026-12-18T23-20-51Z ... read in at the study's start: 1060 laws, read again before anything else
    held 388 (203 archive, 185 nothing left), owed 672; the blind campaign paused, no law in it
    83 members compared with their record at N=64 so far, 0 differ

and once more on 1104 as mended, for eight minutes (`--wall 480`):

    held 306 (121 archive, 185 nothing left), owed 754, every held law one of the list's archive and none of them run; the blind campaign paused
    its bundle (study_195_2026-12-19T04-49-03Z): 0 of 754 members read at N=65,536, 754 still going; T1 holds so far, 14 of 14 members matching
      their record; T2 holds so far, 0 chains of the 306 archived laws

The first trial's bundle (`study_195_2026-12-19T02-27-02Z`) read by `tools/study_195_reading.py`: a progress reading, T1 to T4 holding so far, T5 and T6
not judged.
The same reader dry on 194's last bundle gives T5 619 and 402 and T6 616 of 754, its bars by construction, and T2 failing on the chains of the archived
laws, which 194 ran. The trial's folder and schema are removed.

## How to start it

In a new folder on 1106, with `dex_194_2026-12-18T23-20-51Z.tar.zst` alone in its `import/` before the first start:
`uv run python main.py run --allow-host <host> --study 195`. 194's folder may be stopped first and kept.

## Tests

`tests/unit/test_study_195_runs_the_dex_s_members_alone_and_was_committed_before_it_starts.py`: the design's campaigns run on the three rules with no
gate holding; the list is 754 and 306, every spec its id; the criterion holds the design's and the list's hashes and names its reader; T1 fails on a
member that differs, while it runs too; T2 on a chain of an archived law; T3 only on a missed seed; T5 and T6 against their bars.
`tests/integration/test_study_195_starts_only_its_paused_blind_campaign_and_its_dex_postgres.py`: 195 starts with its blind campaign paused and no law
drawn, and its dex campaign runs on the three rules. `tests/integration/test_a_dex_s_law_with_nothing_left_to_read_is_not_started_until_it_is_pressed_postgres.py`:
a member every start of which ended empty at 4,096 runs; `tests/unit/test_a_law_with_nothing_left_to_read_is_kept_as_a_record_and_not_run_again.py`:
the import's words by both reasons, and a mark of before 1104.

## Outputs of a law

None moves: nothing under `engine/`, `scaleflow/`, `measurements/` or `decisions/` changed. `operations/retired.py` and the new reader are held by the
freeze (1103): `tools/science_freeze.py --write`. The pinned readings gain the three files of 195 and `studies.json` (`tests/fixtures/committed_readings.json`).

## Verification

5658 passed, 41 skipped in 1980.65s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.90s (0:03:03)
