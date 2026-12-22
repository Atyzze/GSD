# The running list: what to fold, rename or drop

Status: open, part of the roadmap from 1122; each build takes items off it and adds what it meets

The operator, 2026-12-21 16:27: "lets make cleaning up structures/logic as equally as important as getting the task done, half the effort should go to
zooming out and seeing where things can be simplified/folded into less code to get the same core functionality with less resources/time used is a
win we should nearly always go for"; "keep/append a seperate tab open for things to go through basically and treat them as part of the general
roadmap"; and never "at the cost of accuracy/robustness". Backward compatibility may break where that simplifies, schemas and names included.

## What a run of one start leaves behind

* The engines' one run of several chains: `run_one_shot` without `only`, `more_given`, the rooms of a chunk and `cut_alone`, `_given_record`,
  `engine/chains.every_twin_ended` and the chains "carried": only tests and the parity vectors still run several chains in one call.
* `sampling_contract.seed_policy` (tied or islands): with one chain a run neither bears on anything.
* `certified.chain_alone`, `read_alone`, `cut_alone`: how a start's verdict was read out of a shared run. Records of before 1123 are read by tools alone.
* `seed_chains.chains_json`: a list of one chain; the columns `rows.chain_runs` takes out of it could be the row's own.
* The start `given` is the random start and `tesseract` the 4D one, by two names each in storage, pages and file names; `startSaid`, `sizeName` and
  `START_NAME` say it three times in the pages.
* `CONTROL` flags that hold JSON (`focus`, `mode`, the push list): rows of tables of their own.
* The twin starts: the score still weighs the empty and random starts apart from the lattices (`law_score`), which their word alone moves.

## Names

* A law's codes by study and campaign (`S193-C1-G...`, `law_code.code`, `codes_of`, `graphs`) beside its class number and short id: the second stays.
* The grouping still makes K codes, O codes and class numbers of its own (`universality.found`, `dex_groups`), which no page names a class by since 1127; its zones and outcomes are drawn.
* Campaigns N, S, D and P of the focus, and the ring method (`docs/ROADMAP.md`, "What still carries the past").

## Pages

* `app.js` and `candidate.html` are lines of thousands of characters; the law page is a file of its own with its own copies of helpers.
* Constants of 4,000 ms left in `app.js` and `system.js` (`STALE_AFTER_MS`, the reports' poll, the landscape's).
* The explorer's score column is empty for a law of a campaign the header does not show: it reads one landscape at a time.
* `PUSH_LIVE`, `PUSH_FULL` and the states of a seed, said once in Python and again in the page.
* Colours: near-black fallbacks and one light box went at 1122; the tints that say a state are written out some forty times.

* Said on `/dex/work` as if a dex were being verified, and not so under 196, which draws blind and reads no dex in: "this study runs the laws its design lists and every law of the dex
  read in", "no law is in focus while the dex is verified", and "put a dex in the import folder below", where that box stands above. Seen on a trial of 196 (2026-12-22).

## Tools and readers

* `films.costs` and `push.cost` each fit a time by size their own way; `run_forecast` tells one (1129), by start.
* A film's last frame is read twice, for its cover and for its thumbnails (1132).
* A film's `shortest_path` is a third of a stage's time at 4,096 nodes; a breadth-first search by bits would do.
* The readers of studies 188 to 193 in `tools/`: 196's reader stands on 193's; which of the others are still run (`docs/TOOLS.md`).

* Report 23, the hang autopsy (which laws cost most and what stopped them): since 172's reader left at 1131 no code and no page opens it
  (`tests/unit/test_report_audit.py`, `UNREAD`). It goes, or a page shows it.

* The shares of the work groups (`work_groups.in_shares`, `set_shares`, a design's `groups`): where a folder has a focus, as each has since 861, the fleet takes
  its work in one order and reads no share.

* Named once and never used: `chain_record.chain_names`, `chain_list.has_more`, `course.LATE_READ`, `space_score.PROPERTIES`, `degree_prediction_extended.PREDICTOR_CONTRACT`,
  `frozen_paper.NOT_AT_ZERO`. Used by tests alone: `calibration_core.run_probe_ladders` (90 lines), `strata.reweighted_rate`, `research/law_paths.py`, `research/runaway_energy.py`.

## Found and taken off

* **1133**: the Top page's copy of how far the check is, with its route's part; the strip of steps where a study lists no laws of its own; one of two lines of ends; the four sort buttons. Eight starts'
  time no longer stands for one run's in `eta` and `dex_groups._by_size`.
* **1131**: the notes of 823 to 1120, five tools with their modules and tests (`docs/agent/TOOLS_ARCHIVED.md`), the roadmap's ten builds.
* **1129**: the law page's trend and the second price beside it; the proof's own tool and pass, one now with the forecast's.
* **1128**: `tools/frozen_on_paper.py` and the shadow's own store of a word a law and lattice, its budget a pass and its hold on the study's state: one list of moves answers for every law.
* **1127**: the page's merge of dexes with its claim, process, route and tests; the scheme's name and the grouping's class numbers on two pages.
* **1126**: 104 classes that were a start short of a reading; the Dex page's two class tables; Home's leader panel, its bar of the study's hours with route and reader, and ten checks
  of panels no page had; 17 functions and constants of the pages nothing called; six readings of one query.
* **1124**: a Python started twice a run; the quarter seconds a worker slept past its child's end; the program's files read whole five times a run to see that they
  had not changed; both children's command lines.
* **1123**: `chosen_starts.py` and the start list in a job's spec; the pair of twins in the certificate, its thresholds, four settings, a bucket, a class and a
  decision fact; `lattice_chains_meet`; the counts that multiplied by the starts; four of five readers of a campaign's start names;
  `tools/twin_split_reading.py`. 91 source files, 1,437 lines in, 2,311 out.
* **1122**: the lock and count that kept films to one, the work counted beside the mode, a film's second file name, the law page's second clock, the
  progress column's functions, the header's blur, the averaging of every law's probes on each reading of one law.
