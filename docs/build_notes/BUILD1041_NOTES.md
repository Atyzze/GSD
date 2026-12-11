# Build 1041: the dex of a folder written again, past the claim a build before 1039 left

**Type: the dex's writing and the Dex page** (the operator, 2026-12-10 20:04, with a screenshot of the Dex page on
1040 at 20:03: "we still cant export the new dex ... and until we do, we cant start the new clean study"; "please
produce new build that fixes this and the gui misalignment as well"). Made on 1040. No engine, no schema, no frozen
source, no decision rule and no output of a law moves.

## Why 191's dex could still not be written on 1039 and 1040

The page at 20:03:24 read "writing the dex… step 1 of 3 … 2h58m45s so far", with no part of the step and no pid. A
claim of 1039 or later always names its process (`dex_writer.mark`) and, once the writer reads, the part it is in;
this one named neither, so it was written by 1038, whose write ran as a thread of the API and claimed with no
process. Its start, 17:04:39, is the hung write 1039's notes report ("1h13m so far" at 18:18). The thread ended when
the API was restarted on 1039 and 1040; its claim stayed in the folder's database.

1039 freed a claim whose process is gone, but a claim with no pid was never "gone" (`dex_writer.gone` answered
False), so it held as a write under way until it was four hours old (21:04:39). Until then every write was refused:
the controller's hourly turn saw a write under way and passed; "write the dex now" answered "a dex is already being
written"; and "stop and write again" refused, "the write under way runs in a process this page cannot stop (pid
None on None)". Nothing of 1039's writer had run at all.

## What changed

- **A claim that names no process holds nothing** (`dex_writer.names_no_process`, `dex_writer.gone`): with no
  process to ask, it is set aside at once. The Dex page says it as a write that never finished ("a write claimed at
  step 1 of 3 named no process ... set aside, never finished", `dex.ended_unfinished`), and the next write, the
  controller's within a minute or a press on the page, starts its own writer process and replaces the claim.
- **The progress rows keep their parts apart** (`system.css`, `.study-live-camp`): the label's column was 2.4em
  wide, made for a campaign's number, so "writing", "merging" and "bundle" ran under their bar; and the writing row
  has four parts in a grid of three, so "stop and write again" fell to a line of its own inside the 2.4em column,
  its words running out of its border (the screenshot's circle). The label's column now takes its label's width (a
  campaign's number still 2.4em), and the dex's writing row has a fourth column for its button, at the row's end.

## What it means on the host

Install 1041 on 191's folder: within a minute of the controller's first pass the claim of 17:04 is set aside and a
writer process starts (its pid in the claim, its part said live). The write before it took 6m53s for "own" and 8 s
for the archive (15:39, 1038). The dex lands in `/data/projects/GSD/191/main/export`; it is the dex 192 reads in.
If a write is slow, the page now names its part and the part's time; "stop and write again" works on any claim of
1039 or later.

## What did not change

- A claim of another host still lapses after four hours; a claim of this host whose process is gone is freed at once.
- The merge press (`dex_press`) still runs as a thread of the API with a claim that names no process, the way the dex
  write did before 1039: a restart of the API during a merge holds the merge button for four hours. Moving it into
  the writer's process (the old mechanism made general) is left for a build of its own.

## The tests

`tests/unit/test_the_dex_is_written_every_hour_a_seed_was_read_and_says_its_steps.py`: a claim that names no process
holds no write (not under way, said as set aside, the page's press starts a writer at once); the hourly write is not
held by one; "stop and write again" replaces one. Each fails on 1040's code.
`tests/integration/test_a_study_is_seeded_from_a_dex_and_writes_its_own_postgres.py`: with such a claim in the
folder's PostgreSQL, a press on the page starts a real writer process that writes the folder's dex.
`tests/unit/test_a_progress_row_keeps_its_parts_apart.py` with `tests/ui/progress_row_check.js`: the Dex page's
writing row and merge row, drawn by `map.js`'s own functions with `system.css` in Chromium at 1,024, 1,440 and 1,887
px, keep each part inside its box and on one line, the button beside the words; and the check, given 1040's rule,
says the label runs past its box and the button falls to a line of its own.

## Verification

5266 passed, 41 skipped in 1738.55s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.28s (0:03:03)
