# What the rules turn away

Status: half done, stopped on 2026-12-23 to hand over. 16 of 28 parts of the test have run; the rest is listed at the end. No rule was changed.

**What they asked** (2026-12-23 09:44): "makes me worried there might be other similar 'bugs' hiding that were simply not aware of, how would we most effectively make sure that there arent any such left in the code?"

**How it is done** (`tools/rule_check.py`). Laws are drawn at random for each rule, among those the rule refuses, and run all the same. Beside them, laws whose end a formula tells (terms of the degree only, one resting
degree; `research/degree_prediction.py`) are run to see that the engine gets there. The bars were committed before any of these laws was drawn (`rule_check_criterion.json`); the reading is `rule_check_judged_1.json`.
A law **holds a middle degree** when one of its starts ends neither empty nor at the cap at N=1,024, stays there eight times as long, and ends alike at 4,096.

## The draw refuses laws it has no reason to refuse

| Rule of the draw | Laws it refuses that hold a middle degree, zero temperature | at a finite one | By the test's bar of 5% |
| --- | --- | --- | --- |
| none (laws it keeps) | 27 of 100 | 41 of 100 | |
| "no sparse phase" (43% of all draws) | 17 of 100; by the formula 195 of 1,000 | 7 of 100; by the formula 28 of 400 | loses laws at zero; not settled at a finite one |
| "no lowest energy" (3% of draws) | 6 of 100; by the formula 121 of 1,000 | 13 of 100; by the formula 111 of 400 | loses laws at both |
| two terms only ever drawn with a plus sign | by the formula 181 of 1,000 | by the formula 113 of 400 | loses laws at both; not run yet |

The formula's shares are for laws of degree terms alone, at N=65,536; the runs are of laws of any terms.

**Why each reason fails**
- **No sparse phase.** The reason is disorder: a larger graph gains more of it by adding edges, so a cost that grows only in proportion loses in the end. At zero temperature disorder counts for nothing. At a finite one it
  loses only when the graph is large enough for its weights: strong weights still hold at 65,536. `what_the_blind_draw_fixes.md` said the rule is right at a finite temperature; that was too strong.
- **No lowest energy.** The energy of these laws falls without end, but often only past the 32 neighbours at which every run is stopped. Below that they can have a place to rest.
- **The plus sign.** `|d - k|` and the fourth power of the degree are never drawn with a minus (`_POSITIVE_ONLY_OPS`). Those that would fall without end are caught by the rule above already, so this one only removes laws
  that pass every other. It stood in no document.

## The engine ends where the formula says, given time

| | runs off the formula | bar of 1% |
| --- | --- | --- |
| zero temperature, N=1,024 | 4 of 374 | fails |
| a finite one, N=1,024 | 5 of 336 | fails |
| zero temperature, N=4,096 | 1 of 104 | holds |
| a finite one, N=4,096 | 8 of 100 | fails |

The 18 runs were run again 20 times as long, after the test: all went to the formula's degree (one to 0.94 and 0.95 where it says 0.98). All had a high share of swaps or of local moves, which add and remove few edges. So
they were not finished; the test gave every law the same length, where the fleet waits for rest.

## Every rule there is

| Rule | Its reason | What is known |
| --- | --- | --- |
| no sparse phase, no lowest energy, the plus sign | above | they lose laws |
| complexity at most 7 (12% of draws) | the operator's choice | not run yet |
| the same term twice (10%) | two weights on one term are one weight | loses nothing but a law drawn another way |
| as many tries to add as to remove | none written | shifts 4 to 7 starts in a hundred when drawn uneven (`what_the_blind_draw_fixes.md`) |
| stopped at 32 neighbours | a denser graph is no space, and costs | whether such runs would rest or come back: not run yet |
| called at rest | the energy has stopped moving | in a try-out 6 of 94 such runs moved on when run longer, all with an energy that is flat (triangles alone, squares alone): not run yet |
| said on paper never to move | a proof | in a try-out 0 of 31 wrong; not run yet |
| stopped when empty, in pieces or at the cap at three sizes in a row (one law in ten goes on) | none of them scored | in a try-out 1 of 38 laws empty at three sizes was not at 4,096; in pieces: not in the test |
| stopped at N=4,096 when no probe reads anything (none goes on) | of 195's laws it would have stopped 81, and none scores | that was read on laws a dex had already picked, and a law can have a class with no score: **the first rule to look at next**, on 197's bundle |
| a size that costs more work than its budget is not run | price | not looked at: dear laws are read at fewer sizes |
| eight starts, three seeds, sizes in powers of four | the ruler | the seeds agree on 90% of starts; a start's word is read from their mean, and how far they lie apart has no say |

The other gates of the ladder record and stop nothing in 197.

## To go on

    python3 tools/rule_check.py --rows <folder> --json graph_scale_dynamics/resources/readings/rule_check_judged.json

Every finished part is kept in the folder and a second call goes on from there. The rows of the 16 finished parts are on the branch `rule-check-rows` (they hold laws, so they stay out of `main`); unpack them first. The
16 took an hour and a half on two cores; the next one, the complexity limit, had not ended after half an hour. Left: the complexity limit, the plus sign as runs, called at rest (3 parts), stopped at the cap (2), the paper's proofs, and the same end at three sizes (2).
The test cannot say whether the lost laws make a class the dex lacks: that takes the probes, in a study.

**What follows for the draw** is a setting for a new study, never for 197: the three rules off, and of whatever a rule still refuses, a share drawn and run all the same, so that the next wrong rule shows itself.
