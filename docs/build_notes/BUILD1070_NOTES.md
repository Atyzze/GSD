# Build 1070: the import folder reads itself, and the register says what a dex record owes

**Type: how a folder reads its import folder, and the register's contract; no engine, no frozen source, no score and
no decision** (`docs/agent/PLAN_1068.md`, its row 1070, as adjusted at 12:19; the operator, 2026-12-12 10:24, words 3
and 5). Made on 1069. No frozen source moves (`tools/science_freeze.py`: 0 drifted).

## Why

The operator, 2026-12-12 10:24: "The import folder is fully automatic: every dex and study bundle there is read in,
re-run, healed and merged into the folder's dex with no tick or button; the synchronize button and the ticks go.
Taking a file out of the folder lets it go, keeping the readings already taken." And: "Give every register entry that
applies to dex records a version and a requirement." On 1069 a dex in the folder was read by itself, a study bundle
only once ticked and synchronized, nothing was let go when a file left, and a study bundle brought only its laws that
scored; the register named a version for 16 of its 38 entries and a requirement for one.

## What changed

- **The folder reads itself** (`operations/imports.py`, `settle`, `gsd-imports-3`; the controller's dex pass and a
  study's start call it). A file is taken once its stamp has stood one pass, so one still being copied is not read
  half; a file that cannot be read is said once, with why, and holds nothing back; a file taken out lets go of what it
  brought (`study_seed.release`), its readings kept, but only a file the folder has seen there since 1070
  (`import_seen` in the focus), so a record read in before and gone since is kept on the upgrade; put back, it is
  taken again (`study_seed.choose`); a file of the same name with another laws table lets the old go and reads the new
  (`study_seed.seed` reads a let-go record again when its sha256 differs). `dex.absorb` reads study bundles beside the
  dexes, one file at a time under the dex check as dexes were (1027): a study bundle's laws are judged as a dex's,
  and the next file waits until they are; taking the one in hand out lets the next be read.
- **All a bundle's laws** (`study_seed.read`): a study bundle's laws that scored nothing come in too (`laws_only`),
  each run here again. A whole study's bundle is a second blind draw's worth of laws (192's: 10,538): put in on
  purpose. 193 starts with the dex alone (decision 6 as adjusted).
- **A dex the folder wrote is refused** (`study_seed.own_dex`, from the dex's `made_by.folder_id`).
- **No tick or button** (`resources/ui/map.js`): each row of the import folder says taken, waits a pass, let go or
  refused; the synchronize button, its action (`do: synchronize`) and `imports.synchronize` are gone, and the merge
  ticks with them: the folder's dex is the merge of everything taken.
- **The register's contract 4** (`resources/register/measurement_register.json`,
  `observability/measurement_register.py`): every entry says how it stands to a dex's records: 23 `of every reading`,
  each with the version of the code that reads it and its requirement (three seeds, in force from 1071), 1 `of
  central laws` (healing, its step `heal`), 14 `not of a dex record`, each with why. `dex_gaps` holds that an entry a
  dex carries a value of is never said outside it; `steps` draws the Dex page's strip from the file (import, re-run,
  classify, bounds, push, then each entry of central laws, then dex written), so a second requirement is a step with
  no page edit (1072 draws it).
- **Central work keyed by requirement and version** (`operations/central_work.py`, `gsd-central-work-2`): a central
  job's stage carries both, so two requirements on one seed are two jobs; a job queued before 1070 is still known as
  under way by the requirement and version it carries.

## The tests

- `tests/integration/test_the_import_folder_reads_itself_postgres.py`: a file still being copied is read only once
  it stands unchanged one pass; a bad file beside a good one is said once and holds nothing back; a folder that cannot
  be read lets nothing go; a file of the same name with other laws lets the old go and reads the new; a record whose
  file left before the folder read itself is kept; a dex this folder wrote is not read into it.
- `tests/integration/test_a_seeded_folder_focuses_on_its_best_seeded_law_postgres.py`: a bundle taken out of the
  folder leaves the focus and the map, its readings kept, and put back is taken again (it was ticked and synchronized).
- `tests/unit/test_every_register_entry_of_a_dex_record_has_a_version_and_a_requirement.py`: every entry its scope,
  version and requirement; an entry a dex carries cannot be said outside it; the steps drawn from the register, a
  second requirement a step; two requirements on one seed are two jobs.
- Changed with what they check: the study-176 seeding test (all its laws), the central-laws test (the stage), the
  register's own (the `dex` field), the Dex page's smoke and its progress row (no ticks, no merge).

## Started in the sandbox

193's design was started here on 1070 with an empty import folder and no dashboard, its controller reading the folder
by itself (schemas `st1070` and `st1070b`, two workers), the operator's files put in and taken out by hand:

- **Half copied**: the study bundle of 08:54Z written half, left 90 seconds, then whole: nothing was read while half,
  and it was taken 30 seconds after it was whole (its 10,538 laws into the seeded campaign, 28 regions).
- **Study bundle first, then the dex**: the dex waited in the folder behind the study bundle's check ("being
  verified: 0 of 10,538 of its laws judged"), one file at a time as the dex check reads them.
- **A bad file beside them** (4 KiB of noise named as a dex): listed as unreadable with why, nothing else held back.
- **Taken out**: the study bundle let go in 10 seconds, its laws and readings kept; the dex was taken 10 seconds later.
- **Replaced under its name**: the dex of 10:31Z replaced by the dex of 08:41Z under the same name: the old let go and
  the new read in 80 seconds, its laws table's sha256 the other.
- **Put back**: the study bundle taken again in 10 seconds, its regions back.
- **Restart**: the run stopped and started again: the same records two minutes later, nothing read twice.
- **The dex first, then the study bundle** (`st1070b`): the dex taken in 40 seconds; the study bundle waited behind
  the dex's check (293 of 606 judged three minutes later).

Both folders and schemas were removed.

## What the operator does

Before applying 1070 to a running folder, look in its import folder: every dex and study bundle there is then read
in by itself, and a study bundle with all its laws (a whole study's is a second blind draw's worth). Take out first
what should not be read; what was read in before 1070 and is no longer there is kept. 1070 changes nothing else a
running folder runs, so 192 need not take it; 193 starts on 1071 with the dex alone in its import folder.

## On GitHub

`build-1070`, as #109: on `main` if #108 (1069) is merged by then, else on `build-1069`; the released tree with
`import/README.md` beside it.

## Verification

5442 passed, 41 skipped in 1486.47s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.43s (0:03:03)
