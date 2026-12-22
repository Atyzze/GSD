# The running list: what to fold, rename or drop

Status: open, part of the roadmap from 1122; each build takes items off it and adds what it meets

The operator, 2026-12-21 16:27: "lets make cleaning up structures/logic as equally as important as getting the task done, half the effort should go to
zooming out and seeing where things can be simplified/folded into less code to get the same core functionality with less resources/time used is a
win we should nearly always go for"; "keep/append a seperate tab open for things to go through basically and treat them as part of the general
roadmap"; and never "at the cost of accuracy/robustness". Backward compatibility may break where that simplifies, schemas and names included.

## With 1123, a job a start

* `job_creation.start_list` and `chosen_starts` (a seed's starts written into its job's spec, found again by a text search of every spec): a job names its one start.
* The forced pair of empty and random (`index == 0 or name in ...`), the refusal "tick one start beside empty", the budget the starts of a seed share.
* `seed_chains.chains_json`: one row a chain, not a list of eight in one row; `rows.chain_runs` and every reader that takes the list apart.
* The start `given` is the random start and `tesseract` the 4D one, by two names each in storage, pages and file names (`film.SHOWN`).
* `CONTROL` flags that hold JSON (`focus`, `mode`, the push list): rows of tables of their own.

## Names

* A law's codes by study and campaign (`S193-C1-G...`, `law_code.code`, `codes_of`, `graphs`) beside its class number and short id: the second stays.
* Four names of a class: class numbers, K codes, "scheme 916" words and zones, on the Dex and law pages (1126).
* Campaigns N, S, D and P of the focus, and the ring method (`docs/ROADMAP.md`, "What still carries the past").

## Pages

* `app.js` and `candidate.html` are lines of thousands of characters; the law page is a file of its own with its own copies of helpers.
* Constants of 4,000 ms left in `app.js` and `system.js` (`STALE_AFTER_MS`, the reports' poll, the landscape's).
* The explorer's score column is empty for a law of a campaign the header does not show: it reads one landscape at a time.
* `PUSH_LIVE`, `PUSH_FULL` and the states of a seed, said once in Python and again in the page.
* Colours: near-black fallbacks and one light box went at 1122; the tints that say a state are written out some forty times.

## Tools and readers

* `tools/frozen_on_paper.py` rebuilds every lattice for every law; a table of move signatures by term set does it once (1128).
* `films.costs` and `start_costs` each fit a time by size from the folder's own runs; `push.cost` a third way.
* A film's `shortest_path` is a third of a stage's time at 4,096 nodes; a breadth-first search by bits would do.
* The readers of studies 172 to 193 in `tools/`: which are still run (`docs/TOOLS.md`).

## Found and taken off

* **1122**: the lock and count that kept films to one, the work counted beside the mode, a film's second file name, the law page's second clock, the
  progress column's functions, the header's blur, the averaging of every law's probes on each reading of one law.
