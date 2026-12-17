# Build 1092: 193 closed, 194 committed again as the list of behaviours and the skip rule

**Type: a study's design, criterion and reader; a focus that starts nothing by itself where a design says so; two pages**
(the operator, 2026-12-16 12:18, to 1091's proposal: "yes and also for the controls overview have the progress bars be on
the right and get rid of the + button in the progress colum and make sure the current finished seed count is its own
colum which goes second after the N"). Made on 1091. What 193 runs does not change: no design but 194's sets the new knob.

## What changed

- **193 is closed** on its dex of 2026-12-16 09:14Z and its bundle of 09:26Z (`studies.json`). That dex reads every class
  as the pinned record of the 15th does (`tools/study_record.py --against`: no law new, no word moved), so the record
  stands.
- **194 lists its laws** (`study_194_laws.json`, drawn by `tools/behaviour_reading.py choose`): 429, by hash. 200 from
  193's blind draw of 10,000; at most three of each class of eight words that draw read at 1,024 (150; 67 are of a class
  seen once); at most three of each class the dex's laws read at 4,096 (79). None of the 309 laws read at 65,536 in 193 or
  in what it imported. Three new seeds a size, 18 to 20, every law to 65,536 under the floor, every gate recording and
  none holding. Priced from 193's runs at about 195 worker hours.
- **A campaign of listed laws** (`study_design.LISTED`) and **a focus kept to presses** (`focus_plan.search.by_hand`,
  `focus.by_hand`): no zone, no class push, no scout or lucky hit, no central law's reading, so no heal step. What held
  193 for days cannot start here.
- **The skip rule, with two checks** (`research/behaviours.py`). A start with one word at 1,024 and 4,096, other than
  another, keeps it at 65,536; a line counts only where its reach more than doubled between the two, a dark start only
  where its mean degree did not fall by more than half. On 193's own runs, where it was found: wrong on 4 of 1,118 starts,
  where the rule without the checks is wrong on 24 of 1,171. On 129 imported laws it was not found on: 30 of 794 (3.8%)
  against 71 of 854 (8.3%); their runs had no floor, and the wrong ones are as common among the long runs (8 of 195) as
  the short (16 of 497). It would have spared 74.7 of 89.4 engine hours at 65,536.
- **Why the checks**: of the 24 wrong starts 16 are lines on three laws at a mean degree near 2.02, rings with a few
  shortcuts, whose reach grew 1.2 to 1.8 times where a line's grows about four: small worlds that 4,096 nodes are too few
  to show.
- **Its criterion** (`study_194_criterion.json`, before any start; the one of 1086 kept as `_1` with its design): S1 the
  rule, at most 1 in 100 wrong (the operator's own number for a gate that is confirmed) and a quarter of the hours spared
  (their number for one worth adding); S2 the rule without its checks, scored; S3 no word outside the six; S4 the classes
  read again on new seeds, scored; S5 the floor by its order.
- **The list, live on the Dex page** (`operations/behaviour_list.py`): the strip is a step a size; under it the words by
  size, the share already settled at each size, the rule's wrong calls by name, and the classes. The listed laws are the
  laws of the dex the folder writes.
- **The law page's table** (`candidate.html`): N, the seeds read, a column a start, progress last with the bars alone. The
  only + is a start's. With no press for a whole seed, a start climbs on its own seeds, one size past the deepest it ran
  (`chosen_starts.not_run_below`); before, its next size stayed shut until a whole seed had run below it.

## What it does not do, and why

- The rule acts nowhere: 194 runs every law to 65,536 to judge it. It is armed, or not, once S1 is read.
- The imported laws' 3.8% says S1 may well fail at 1 in 100. Its wrong starts are then what is read next.
- The table offers no seed of every start. `do: more_seeds` with no starts still gives one.

## A test's bar moved

The gate refused this build once, every other test passed: the capacity lane found the dashboard's database work 161.3 a
minute for fifty viewers against 150.7 for one, past its bar of 5%. Measured again on the same tree, one viewer alone
gives 150.7 to 169.3 a minute over eleven runs, 12% apart, so 5% was inside the measure's own spread and the refusal was
chance. The bar is 15% now (`tools/load_dashboard.py`, `database_share`). One query a viewer's poll would add several
times that, and the other half of the test, no database work in a viewer's request, is untouched.

## Outputs of a law

None move: no engine, probe or estimator source changed. `tests/fixtures/committed_readings.json` holds the new design,
criterion and laws, and the two they replace.

## Started once in the sandbox

A list of four of the 429 laws (one that empties, one that goes dark, two that keep a lattice) on two workers, dashboard
on. Every gate that would have held them let them through; two ended with their ladder complete at 65,536 and the other
two were on their seeds there when it was stopped. The focus took, pushed and asked for nothing; the strip and the list
filled size by size; the folder's dex held the four laws in their four classes. A press of one start at 262,144, one size
past the list's top, ran first and finished; 1,048,576 was refused before it. `tools/study_194_reading.py` read the
tables it made: no wrong call of 16, no chain under its floor in 72 sizes. One fault found and mended: a press that named
no campaign did not know the study's starts.

## The tests

- `tests/unit/test_the_words_a_start_has_at_small_sizes_call_its_word_at_the_large_one.py` (new): the rule and its checks,
  its wrong calls and hours, the classes' count, the draw by hash.
- `tests/unit/test_study_194_lists_its_laws_and_was_committed_before_it_starts.py` (renamed): the list, the gates that
  hold no law, the criterion on its hashes, the reader.
- `tests/integration/test_study_194_starts_its_list_and_the_focus_starts_nothing_by_itself_postgres.py` (renamed): 429 laws
  in, nothing taken, pushed, scouted or asked; the list counted; a design that draws no law blind still starts paused.
- `tests/integration/test_seeds_of_chosen_starts_run_apart_postgres.py`: a start climbs on its own seeds.
- `tests/ui/candidate_smoke.js`, `tests/ui/door_check.js`, `tests/ui/dashboard_smoke.js`: the table's order and its one +,
  the list on the Dex page.

## What the operator does

Stop 193 (its folder kept). In a new folder on 1092, with `import/` empty: `uv run python main.py run --allow-host <host>
--study 194`. Send its bundle when the Dex page says most laws are read at 65,536, or sooner for a progress reading.

## Verification

5559 passed, 41 skipped in 2104.73s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.12s (0:03:03)
