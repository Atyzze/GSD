# Build 1091: the law's page one table, one seed a press, and what 193 says

**Type: the law's page and what a press runs; what a running study does by itself does not change** (the operator,
2026-12-16 10:36, with 193's dex of 09:14Z, its bundle of 09:26Z and three pictures: the controls "still feels like two
separate tables, they should be merged into 1 ... yellow = we want gone, also the +3 seeds buttons ... no ... just 1
seed and a simple + button will do ... and have the table be dynamic mostly in its progress colum to show active on
going seeds for that rung/start"; "why are some of the plots only showing up to 64k? despite the dex having records up
to 1M"). Made on 1090, ahead of the plan's row 1091, whose reading of 193 is below.

## What changed

- **One table** (`candidate.html`, `#sizeTable`): N, progress, then a column a start, the trend over N its last row.
  The block of a whole seed beside it (its time, growth, memory, growth, push), the lines "its push ended" and "past
  N=", the +3 buttons and the push to a far size are gone. What a whole seed takes is in progress's mouse-over.
- **A + a place, one seed a press**: in progress one more seed of every start, in a start's cell one more seed of that
  start, with the chain from empty and its random twin. Both reach one size past the deepest the law ran whole
  (`push.opened_at`, `push.next_seeds`): the seeds done at the size below climb first. A size above is refused with the
  deepest named. A push with the reserves given up is no longer offered on the page.
- **Progress moves**: one bar a seed not yet read, named with its start when it runs only some, its bar and clock
  moving every second, the count going up as its probes finish.
- **"no time" was wrong** (`operations/start_costs.py`): a run started again after a stop gave its last stretch or
  nothing, and a run two campaigns hold was counted twice. A chain's time is now its whole run's
  (`whole_seconds`), each run once. 23b6 at 65,536: 2.2 to 2.5 minutes for empty and random, 4 to 4.7 for fcc.
- **The plots span one range** (`tcDexSizes`, `tcDexLacks`): the dex kept seven numbers a start (the four probes, mean
  degree, largest piece, reach), so curvature, energy, triangles and squares stopped at this folder's 64k without a word.
  They now share the range and say "not in the dex" where the number was never kept; a dex written from 1091 on keeps all
  eleven (`rung_starts.PER_START`). A dex already written cannot gain them.

## What 193's dex and bundle of the 16th say

- **The heal steps wait on the push list, not on a fault.** 64 laws need their own six seeds to 16,384; all 64 were put
  at the end of the list on 2026-12-15 at 22:10Z, 107 laws waiting and 39 done, and none had run. One of the two slots held a law at a million nodes (4 to 6.6
  hours a seed). At the pace so far (37 laws in 32 hours) the list needed about four more days.
- **Healing**: 140 of 625 worker hours (22%), 1,733 replays. 56.0%, 44.2% and 30.7% of damages restored at 1,024,
  4,096 and 16,384; ten times longer 58.4% and 46.3%. 24 classes slower, 15 stopped, 11 open. A kept lattice almost
  never mends (1 of 40 at 16,384). It does not say what a start does higher up: the words at 4,096 hold at 65,536
  on 53 of 55 starts where every damage restores and on 34 of 39 where none does.
- **Low sizes say high ones**, on 193's own runs under the floor, 180 laws that reached 65,536 (a chosen group):

  | from | the start's word is the same at 65,536 |
  |---|---|
  | 64 | 72.2% |
  | 256 | 86.1% |
  | 1,024 | 93.6% (1,170 of 1,250) |
  | 4,096 | 96.0% (1,201 of 1,251) |
  | 16,384 | 98.2% (1,223 of 1,246) |

  From 1,024, empty holds 224 of 225, kept 73 of 76, dark 517 of 538, a line 350 of 380, another 6 of 31. A start with
  one word at 1,024 and 4,096, not "another", keeps it at 65,536 in all but 24 of 1,171 (2.0%), and skipping its 65,536
  would have spared 77.8 of 102.1 engine hours. Found on these runs, so it is a proposal to be judged on others.
- **The list of behaviours**: a start does one of five things (empty, kept, a line, another, dark), and no sixth was
  seen. As eight words a law, 6,553 blind laws at 1,024 fall in 125 classes; ten hold 97.2%, 85 were seen once, and the
  next law is new with a chance of 1.3%.
- **Dotted points above 65,536 on a law carried from 192 stand on runs cut short** (23b6: 240 moves a node there, 7,680
  here): its line reads 1.05 to 1.09 there and 1.000 here. Of the imported cells 471 of 986 at 65,536 ran less than half
  as long as the size below; of 193's own 5 of 643. Where both exist (16 starts) no word differs.
- **A correction**: it was said on the 15th that every law that makes a line prefers degree 2. Over all blind laws at
  1,024 139 do and 165 do not; those fade (21 of 148 at 4,096, 1 of 46 at 65,536). It holds for lines that last.

## What it does not do, and why

- It does not close 193 or change 194: both wait for the operator's word (`docs/agent/NEXT_BUILD.md`). 194 as committed
  waits on the same two-slot push and carries the heal steps.
- The counts above were read in the session; their reader is 1092's, with the rule frozen before 194 runs.

## Outputs of a law

None move: no engine, probe or estimator source changed. A dex's readings gain four numbers a start.

## The tests

- `tests/ui/candidate_smoke.js`, `tests/ui/door_check.js`, `tests/unit/test_the_door_in_a_browser.py`: the one table, a
  + a place posting one seed, a bar a seed, no push to a size, the plots on one range.
- `tests/unit/test_each_start_s_time_is_read_one_seed_a_size_and_projected_from_its_trend_over_n.py`: a stopped and
  resumed run's whole time, a copied run once.
- `tests/unit/test_each_start_s_numbers_are_kept_with_its_rung.py`: the eleven numbers.
- `tests/integration/test_seeds_of_chosen_starts_run_apart_postgres.py`: a seed of every start one size past the
  deepest, the size after it refused.

## What the operator does

Apply it with a restart. Nothing a running study does by itself changes. Then one decision: whether 1092 closes 193
and commits 194 again without healing (`docs/agent/NEXT_BUILD.md`).

## Verification

5547 passed, 41 skipped in 2017.71s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.30s (0:03:03)
