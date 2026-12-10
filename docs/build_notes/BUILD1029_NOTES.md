# Build 1029: the Dex page is the register, with the merge

**Type: the Dex page, at the plan of 1026 (its fourth row)** ("there should be an upload button perhaps on the dex
page itself", 2026-12-09 08:36; the register on the Dex page planned since `docs/agent/PLAN_1007.md`'s 1008). Made on
1028. No engine, no schema, no frozen source, no decision changes; no output of a law moves; nothing changes what the
fleet runs (the press is a page action that writes a file; the phases are words), so no start in the sandbox.

## What changed

- **What the register is doing**, under the sync: import (the dex in hand, else how many were read in and the last),
  classing, a class explored (the zones searched now, each with its class), export (the dex being written or the last
  written), merge (the press under way or the last).
- **The classes, each with its centre and bounds** (1024's table): every write of the folder's dex keeps its class
  table for the page (`dex.class_rows`, in `dex_written`): each class's eight words grouped by word, its laws, its
  centre linked to its law page, the near laws and the widest, and the bounds of each parameter over its largest
  signature with its terms and dynamics. The Top page's board (zones by the outcomes their starts reach) stays.
- **The merge button**: this folder's newest dex (ticked) and the dexes of the import folder ticked are pressed into
  one (`do: merge`, `focus_route.merge_dexes`), on a thread of its own, one at a time (`dex_pressing`), into the
  export folder as `dex_<studies>_merged_<utc>`, a name the folder's pruning never takes; what was made is kept in
  `dex_pressed` and said: laws, classes, chains, the parts, each later part's classes matched by their words to those
  before it, what was kept apart as unverified prior. Fewer than two parts, or a name the import listing does not read
  as a dex, is refused.
- **One press** (`operations/dex_press.py`): `tools/dex.py make` and the page run `dex_press.press`; the tool's own
  reading of its parts and its class matching (`matched`) are the press's.
- **The sync's phases said for each dex read in** (`dex_groups.dexes_of`, `register.progress_of`'s `ended_utc`): under
  the read and verify phases each dex with its mode, laws judged and when its check ended. The class phase begins where
  the first verify ended or the second size began, and ends no earlier than the last dex's check; the zone phase begins
  where the first zone was chosen. On 1027 a dex read in later showed class and zone as not begun.

## The run here

The page's press on the dexes sent today (`dex_191` of 14:06:04Z as the folder's newest, `dex_190`, `dex_187` ticked):
15 seconds, 485 laws, 21 classes (377 laws in none), 16,932 chains; dex 190's 19 classes all matched by their words;
424 laws kept apart as unverified prior (187's 376 and 48 the 191 dex of 14:06 still held as prior). The class table
the page reads: 27 KB.

## The tests

- `tests/unit/test_the_dex_page_is_the_register_and_merges_the_dexes_ticked.py`: the page presses the folder's newest
  dex with a dex of the import folder (written beside it, the folder's class numbers kept, prior kept apart, the
  pruning leaving it); a merge needs two dexes named in the import folder and runs one at a time on its thread; the
  class table the write keeps.
- `tests/unit/test_the_check_s_time_left_is_priced_from_the_record_and_the_phases_share_one_timeline.py`: a dex read
  in later keeps the class and zone phases the first began, each dex said with its own check.
- `tests/ui/dashboard_smoke.js` (1029): the register's five lines, a class with its centre and bounds, the merge
  offered only with two ticked and the body it sends, a merge under way, each dex under its phase.
- The PostgreSQL test of a folder's write: the flag carries the class table.

## Duplicates folded

The press's own reading of its parts and its class matching in `tools/dex.py`, now `dex_press`'s.

## Verification

5173 passed, 41 skipped in 1618.57s (3 lanes at once)
