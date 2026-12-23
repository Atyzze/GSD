# The code here, the data in the dex

Status: a plan. Only its first part is done: the lists of laws left the tree on 2026-12-23 (PR 162). The rest waits for the operator to look at it.

**What they decided** (2026-12-23 12:25): "the project shouldnt contain laws, thats bias that doesnt belong in it, known laws are for in the dex, perhaps there needs to be a second category in it, the callibration
table itself should be in it as well, its our main source of truth/data basically whereas the codebase itself should be as data-agnostic as possible, proper bifurcation basically"

## The dex, in three parts

1. **Laws found**, as now.
2. **Laws with a known answer**: a law, the shape it is started from, and what a right instrument has to say of it, with the formula or proof that says so.
3. **The calibration table**, and the numbers worked out from it.

Half of this is there already. A dex has carried the calibration table since its third contract (`calibration/probe_calibration.json.gz`), and a new folder takes the table from the dex in its `import/`
before it looks at the copy in the tree (`calibration/suite.py`, `from_a_dex` before `from_the_seed`). A law put in by hand is a plain file in `import/` too. So the tree's copies are second copies.

## What data is in the tree

| What | Size | Who reads it | Where it goes |
| --- | --- | --- | --- |
| the calibration table (`calibration/seed_table.json`: 27 shapes, 2,584 cells) | 6.9 MB | a new folder with no dex; six files of the program that open it by name; 22 tests | part 3 |
| numbers worked out from it (`resources/calibration/`, 7 files, `calibration/probe_windows.json`) | 85 KB | the probes, the score, the decisions | part 3 |
| laws with a known answer: the five controls, 13 laws that lock lattices, three criteria that spell their laws out | 40 KB | the controls; study 198 starts from the 13 | part 2 |
| notes and trials about single laws of dex 195 (`dex_195_notes.json`, 220 laws; `cap_trials.json`, 174) | 127 KB | a law's own page | part 1, in the law's entry |
| what the instrument and the engine read on known shapes and laws (15 readings) | 1.0 MB | the score, the start checks, the pages that quote them | beside part 3 |
| speed and memory of the operator's computer (`price_of_a_move.json`, `census_memory.json`) | 15 KB | forecasts of time and memory | measured by each computer for itself |
| readings no program opens (47 files) | 6.0 MB | people, and the test that holds their hashes | an archive beside the dexes |

**What stays**: the engines, the probes, the formulas, the way each of the 27 known shapes is built (a rule, whose true dimension is mathematics and not a measurement), the settings a study is drawn
with, the register of studies, and the criteria and designs (117 files, 0.8 MB): those say what was asked before a run, and hold no result.

## In which order

1. **The second copy of the table goes.** The program reads the folder's own table, the tests a small one they make for themselves. The file is not one of the frozen sources, so the science keeps its name and no
   study notices. A folder with a dex starts as it does today. One with none measures the table itself: 8 hours on the operator's computer (31 workers, 2026-11-18).
2. **Laws with a known answer become a part of the dex**, and the controls are read from there. The 13 laws leave once study 198 has started with them.
3. **What is known of single laws** moves into their entries.
4. **The numbers worked out from the table** are worked out from the table in force, or travel with it. They are frozen sources: moving them changes the name of the science, and a study then runs a dex's laws again
   instead of taking them as read. So this goes with the next study that changes the science anyway (the random curve), never before.
5. **The readings no program opens** go into the archive, their hashes staying in the tree.

**How it is held**: `tests/contract/test_the_tree_holds_no_laws.py` names the files with laws that still wait, and each step takes names off that list. At the end one more test: the program starts, draws and runs on a
folder of resources with nothing in it but settings.

## What is theirs to choose

- **A folder with no dex**: it measures its own table (8 hours, and nobody's data but its own), or it refuses to start until it is given one. Advised: it measures.
- **Step 5**: whether the old readings may leave at all. They are the evidence for what the documents say. Advised: yes, as one archive whose hash the tree keeps.
