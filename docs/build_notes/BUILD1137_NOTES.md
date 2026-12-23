**Type: the dex kept small (contract gsd-dex-5): each run once, the archive as check numbers, every table by its parts; notes on outliers and a place for laws kept as one line; ten laws back from the archive. No reading moves.**

# Build 1137: the dex made small

The operator, 2026-12-22 12:09: "can we please cleanup the dex, I feel it keeps growing due to saving data from previous studies?"; of the outliers, the same day: "without ever throwing away the outliers". The
fifth of ten builds approved at 13:39 and 16:08 (`docs/ROADMAP.md`), with the handover of the study of dex 195 in it. No schema change; it opens a folder of 1123 to 1136 and goes over a running one. **A dex
written by this build needs this build or a later one to read it.** An older dex reads as before, and is small once a folder has written it again.

## What changed

- **Dex 195 is 16.9 MB where it was 34.8.** Of its 217,165 runs 188,857 are left: a seed's shorter run goes where a longer one of the same start is held. The runs of the archive's laws are left as the numbers a
  run again is compared by.
- **It is read in about half the time**: a table is read once where it was read three times.
- **The 220 outliers have their notes**, on their laws' pages and in the dex, and are kept whole whether they are in the archive or not.
- **A law can be kept as one line**, its make-up and its class. The compact dex of the study of dex 195 can be put into `import/`: its 810 lines and its notes are carried on, so it can stand in for dex 195.
- **Ten laws are back from the archive.** A start that hits the degree cap may hide its end. Nine were known from the study of dex 195; the tenth, 323f, had no trial and was tried here: from the random start it
  thins out to a star, one node joined to all the others.

- **Nothing is written as a tar any more** (the operator, 2026-12-23 08:39). 1136 said that every archive was a zip and had missed one, the export of the final graphs (`tools/graph_archive.py export`). It is a zip now.

## Measured on dex 195

| | before | after |
|---|---|---|
| size | 34.8 MB | 16.9 MB |
| runs | 217,165 | 188,857 |
| readings | 18,345 | 17,290 |
| laws in the archive | 316 | 306 |

Read back, every one of the 1,060 laws has the same class, the same score, the same archive mark and the same notes. What a study takes from it when it reads it in is the same too: the same 735 laws to run, the same 306 left alone, the
same seeds, each for the same reason. The gate caught a first form in which it was not: an archived law's check numbers lacked the name of the rule its runs were proven under, and a study would have run all 306 again.

The archive of dex 195 held 316 laws by this tree's reading and 318 in the table of its study: the two more have nothing left to read at 4,096 and were read by a space probe above it, so they are in the dex.

## The frozen source that moved, and why

`operations/retired.py`, which says what goes to the archive: a law whose starts hit the cap at 4,096 now needs a trial that says it only runs away. Asked for by the operator (16:08, "go with the advise"); ten
laws come back, none goes in. And a law in the archive keeps the reason it went there for until it is read again: without its shorter runs 14 of them would have had a poorer one.

## Code

- `operations/dex_small.py`, `operations/dex_leaves.py`, `operations/law_notes.py`, `operations/cap_trials.py` (new). `operations/dex3.py`: a table's layout is its contract's; `unpack(parsed=True)` gives rows, not
  bytes. `operations/dex.py`: `members(small=)`, `files(parsed=)`. `operations/retired.py`: `kept_apart` asks the trials.
- `resources/readings/dex_195_notes.json` (220 laws, 255 notes), `cap_trials.json` (174 laws). `tools/cap_trial.py`.
- It lies on 1136 and on main with the other session's 143 to 155 in it; `research/run_range.py` and `tools/known_runs.py` (152, 153) are untouched.
- `operations/graph_keep.py`: `export` writes through `infrastructure/archives.py`.
- `tools/lane_parts.py`: a gate that is run again takes each file that passed, however its lanes are cut; at 1136 the second run cut them otherwise and took almost nothing of the first.
- Tests: `test_a_table_written_down_to_its_leaves_reads_back_as_it_was.py`, `test_the_dex_keeps_each_run_once_and_the_archive_as_check_numbers.py`,
  `test_a_law_that_hit_the_cap_is_archived_only_where_a_trial_says_it_runs_away.py`, `test_a_law_s_note_and_a_law_kept_as_one_line_travel_with_the_dex.py`.

## What the operator decides

Nothing new. 1135 and 1136 are merged; this comes next. This is the first build that comes as a zip: `apply_build.py`, sent with 1136, puts it in.

## Verification

5193 passed, 41 skipped in 2338.58s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.64s (0:03:03)
