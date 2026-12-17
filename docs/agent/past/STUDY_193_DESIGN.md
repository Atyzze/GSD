# Study 193, proposed: 192's draw again, at a run length that does not fall with size

Status: proposed at 1061 at the operator's word of 2026-12-12 00:56 ("it is time to design study 193 as well, 192 has
seen enough builds to warrant it"); **committed at 1066**: `graph_scale_dynamics/resources/readings/study_193_design.json`,
its criterion `study_193_criterion.json` (R1 to R7) on the design's hash, read by `tools/study_193_reading.py`. The
decisions as taken there are at the end of this page. Every number below is computed at 1061 on the bundle
`study_192_2026-12-11T23-40-06Z` and the dex `dex_192_2026-12-11T23-53-06Z` unless it names another source; the
criterion's own numbers are the committed reader's (R4's step count differs from the 9.1% below, which a session
computed and no reader in the tree repeats).

**In one sentence**: 193 is 192's blind design on new search seeds with one thing changed, how long a chain runs, so
that a trend over N is a trend of the law and "certified" means the numbers the dex reports have stopped moving; dex
192 is read in at its start and every law of it run again under the new rule, which is the test of the rule itself.

## Where 192 stands, and what it cannot say

Read at 1061 with the readers committed beside each criterion (`docs/build_notes/BUILD1061_NOTES.md`): **C1, C2, D1,
D2, E3 and E7 hold; E6 fails; E1 and E2 are not judged and E4 and E5 are left out, as at 1055**. D1 and D2 are judged
now: 361 of 369 finite-temperature blind laws rise in mean degree (98%, the bar 90%) and 28 of 264 at zero temperature
(11%, the bar 20%). E6 is worse than at 14:38: 49.41 of the last hour's 276.0 core-hours went to runs that gave their
slot up (17.9%, the bar 5%). The healing of the central laws has only begun: of 67 centres none holds all three sizes,
8 hold some, 59 none, so this upload is not yet the plan's Transfer 2.

192 started on 1041 and has taken 1049, 1054 and 1060 while it ran: its early laws have no course, no archived graph
and no healing, its late ones have. And three things its data shows that it cannot mend in itself, since a study's
criterion and rules are not changed once it runs:

1. **The run length falls with size.** The operator's session of the 11th (`docs/roadmap/fleet/the_budget_tied_to_size.md`,
   read from the dex of 18:26Z): of 410 laws with probe readings at two or more sizes, 109 have a start whose largest
   sizes ran fewer moves a node than a smaller size did. On the bundle of 23:40Z the chains off the cap ran, at the
   median, 1,856 moves a node at 1,024, 1,920 at 4,096, 960 at 16,384, 480 at 65,536 and 240 at 1,048,576.
2. **A certified chain is often still moving.** A chunk ends where the run's length has doubled, so a run's last two
   course points are the run at half its moves and at its end: the doubling the operator asked about is in the record
   already (`tools/doubling_reading.py`). Of 890 certified cells off the cap (a law at a size from the empty or the
   random start, three seeds, 386 laws), 230 changed not one edge over their last doubling; in 472 every seed's mean
   degree moved the same way (a quarter would by chance), 254 by a paired test with false discoveries held to 5%; 455
   moved by more than twice their seeds' error, by 0.0059 in mean degree at the median against an error of 0.0004. Of
   the 135 with the doubling before on record, 96 moved the same way in it too. By size the share where every seed
   moved the same way is 48% at 4,096, 57% at 16,384 and 68% at 65,536, where the median run is 240 moves a node
   against 960 below. Where a probe was read at both ends of the doubling (few chains: the probes along a run are
   read only while cheap), d_V moved past its seeds in 9 of 12 cells, in 8 by more than 0.1.
3. **Three seeds cannot rank hundreds of laws.** The session's count: 22.6% of 2,955 last-step probe readings clear
   three standard errors where about 4% would by chance; held to 5% false discoveries a step needs about 5.2.

What the certificate compares is not what the dex reports: at zero temperature a chain is at rest when its energy fell
in its late window by at most 1% of its whole fall (`scaleflow/equilibration.py`, `REST_LATE_DESCENT_SHARE`), and its
structure may drift within bands of 0.025 to 0.25; neither asks whether the mean degree, the largest component or a
dimension moved against the spread of its seeds.

## What 192's own laws say of each change

**How much of a size trend is the budget.** Steps between two sizes read by one probe on one start (the larger size
4,096 or more, neither at the cap), counted where the step is more than three combined standard errors:

| probe | the larger size ran fewer moves a node | matched or more |
|---|---|---|
| d_B | 72 of 790 (9.1%) | 42 of 1,792 (2.3%) |
| d_s | 126 of 873 (14.4%) | 252 of 2,750 (9.2%) |
| d_V | 139 of 829 (16.8%) | 468 of 2,323 (20.1%) |
| d_w | 35 of 711 (4.9%) | 81 of 1,852 (4.4%) |

So the budget makes d_B's steps four times as common and d_s's half again, and it does not make d_V's: a fifth of
d_V's steps clear three errors at a matched length. A matched length will remove part of the trends, and the reader
says which.

**What the floor costs.** On every chain 192 ran (87.4 h of chain time in 271.9 h of simulations): a floor at the
most moves a node any smaller size from 1,024 ran, for the same law and start, adds 47.9 h of chain time (55% more;
4,400 cells, 23.0 h of it at 65,536 and 10.1 h at 1,048,576), about a sixth more of the fleet's simulation time. A
fixed 1,920 moves a node from 1,024 up adds 44.8 h and touches 33,590 cells. The session priced the same repair on the
dex at 37.6 h for the 109 laws with a probe reading at stake and 47.9 h for all 235.

**What reading rest on the last doubling costs.** At most one more doubling for a cell that moved: about half the
cells (455 of 890), so up to half again of the chain time of the cells a class, a push or a zone's edge rests on, and
nothing in the blind draw, where it is recorded only.

## The design

| | 192 | 193 |
|---|---|---|
| the blind draw | 190's grid, eight starts, base block 64 to 4,096, deep to 65,536, three seeds, four batches of 2,500 laws, 174's gates | the same, on four new search seeds |
| the run length | each size by its own multiplier and the certificate | from 1,024 up, never fewer moves a node than the most a smaller size from 1,024 ran, for the same law and start; a budget in work follows its floor |
| at rest | the certificate | the certificate, and beside it the last doubling of what is reported (mean degree, the largest component's share, each probe read at both ends): frozen, within its seeds, or still moving. A class, a push and a zone's edge read a cell only when it is not still moving; a cell still moving runs one more doubling, twice at most, then is refused as still moving. In the blind draw it is recorded and refuses nothing |
| the course of a run | the empty and the random start, from 4,096, in the bundle | every start, from 1,024, in the dex |
| seeds | three | three; six from 4,096 on a class's central law and on a pushed law |
| the dex read in | dex 191, uploaded while it ran, as recorded | dex 192, in the import folder at the start, every law run again at the new run length to the size 192 read it |
| the fleet | as built at 1041 to 1060 | as built at 1062 to 1064: no run queued where no worker may take it, a preemption that loses less |
| unchanged | | the terms, the grid, the starts, the gates, the score, analysis 5.3, the classes' rule, the central laws' healing |

One thing is changed on purpose, the run length and how rest is read; the seeds and the dex read in are there to
measure it. A comparison that changed two things at once is a mistake this project has made before
(`docs/LESSONS.md`).

## The criterion proposed, each bar with where it comes from

Committed with the design, before any start, on the design's hash (1066).

- **R1, the floor holds**: no chain from 1,024 up ran fewer moves a node than a chain of the same law and start at a
  smaller size from 1,024. The test of the session's item 1.
- **R2, the rings** (law 23b6e2e4, 65,536, three seeds at its floor): the large-N reading was the budget if the extra
  edges fall to 15 a chain or fewer and the mean degree to 2.0003 or less (the session: its rate at 1,024 to 16,384
  predicts 5.0; 56.1 today); it is the size if they stay at 40 or more; between the two it is not judged.
- **R3, the course tells what a longer run finds** (the test that settles the doubling for good): of dex 192's cells
  run again here at twice or more their recorded moves a node, (a) at least 95% of those frozen in 192's course end
  within two of their seeds' errors of the recorded mean degree, and (b) at least 60% of those whose every seed moved
  the same way end further the same way (96 of 135 did over the doubling before, 71%). Both held, a cell's course is
  its doubling test and no chain is run again to know it; either failed, the reader says on which cells.
- **R4, d_B's excess**: of the steps 192 read across a budget drop, d_B's share past three errors falls from 9.1% to
  at most 4.6%, twice the matched steps' 2.3%. d_s, d_V and d_w are reported.
- **R5, the lead** (law 2d87fd91 of C67, triangular start, pressed to 1,048,576 by the operator): a d_B step under
  +0.06 reads settling, +0.12 or more does not (the session's bars); judged only if pressed.
- **R6, the fleet**: at most 5% of an hour's core-hours in runs that gave their slot up (E6's bar); no push waiting
  longer than ten minutes on seeds no worker holds; no run queued two hours while workers take a later tier.
- **R7, the blind draw again**: D1 and D2 as committed for 192 hold on the new pool, and E7.

## What it costs on the host

192 took 25.3 hours from its start to the bundle of 23:40Z for 271.9 h of simulations on 16 workers. 193 to the same
depth: that, a sixth more for the floor, and the dex read in (33 core-hours as the Dex page prices dex 192 to 16,384,
and the 48 h of the repair above it), so about a day and a half to two days. A pressed law at 1,048,576 is 14 to 21
hours and about 10 GiB a seed on the page's price, beside it.

## What it will not answer

Whether any law makes a space: 192 says none does, and a longer run does not change what a law's slope leads to
(`docs/WHERE_WE_ARE.md`, "The trap from empty"). Why 8 of 189 runs at 1,024 do not reproduce to the bit and why 78 of
281 repeat readings differ: build 1065, before 193's criterion is committed, since a reading that does not repeat
cannot test a floor. New terms, directed edges and the laws made for healing stay on the roadmap.

## The decisions, each with what is advised

1. **What 193 is.** Advised: 192's draw again on new seeds with the run length mended and dex 192 run again in it
   (above). Or: only the repair of the under-run cells in 192's own folder, about two days less, and 192's baseline
   then holds two run-length rules. Or: a new question first (directed edges, laws for healing), and the run length
   stays as it is in every study after.
2. **The floor's form.** Advised: the most a smaller size from 1,024 ran, read from the law's own runs (47.9 h more
   on 192's runs, 4,400 cells). Or a fixed 1,920 moves a node from 1,024 (44.8 h, 33,590 cells, a number chosen by
   us).
3. **Where the last doubling acts.** Advised: it refuses for a class, a push and a zone's edge, and is recorded in
   the blind draw. Or recorded everywhere, acting nowhere, until R3 is read: cheaper by up to half the chain time of
   those cells, and 193's classes then rest on cells still moving, as 192's do.
4. **Seeds.** Advised: six from 4,096 on central and pushed laws (about 120 laws on 192's count), three elsewhere.
   Or three everywhere.
5. **Dex 192 at the start, every law run again.** Advised: yes, it is R3's test. Or uploaded later as recorded, as
   191 was in 192, and R3 waits for a repair of its own.
6. **When.** Advised: after 1064 is applied to no folder but 193's own, and once 192 has given Transfer 2 (healing
   held at 4,096 for most central laws) and its numbers are locked; 192 then stops. Or beside 192, each at half the
   host.
7. **C67 to 1,048,576.** Advised: pressed in 192 now, where its triangular start already ran a matched 1,920 moves a
   node at every size from 1,024 to 262,144, so R5 is read without waiting for 193.

## As taken at 1066

The operator said at 02:58 to go on to the handover; the decisions are taken so, each open to their word before 193
starts, since nothing starts without them.

1. As advised: 192's draw again on four new search seeds, the run length mended, dex 192 run again in it.
2. As advised: the floor from 1,024 read from the law's own runs (`limits.run_length_floor_from: 1024`; since 1066 the
   floor reads a campaign's `limits`, where a design puts it).
3. **The other option**: the last doubling recorded everywhere and acting nowhere. R3 tests whether a cell's last
   doubling tells what a longer run finds; a rule that refused on it before R3 is read rests on the reading it tests.
4. **The other option**: three seeds everywhere. Six on central and pushed laws would be a second change beside the
   run length, and the design changes one thing on purpose.
5. As advised: dex 192 in the import folder at the start, every law read again under the floor to N=16,384.
6. As advised: 193 starts when the operator has 192's numbers and says so; 192 then stops. Started once in the
   sandbox at 1066, the floor armed in every campaign and acting on no job: 193 waits for it to be read where a run
   ends (1066's notes).
7. The press of C67 to 1,048,576 is the operator's, in 192; R5 is read wherever it is pressed.

## Changed by the operator, 2026-12-12 10:24, 11:09, 12:19 and 12:27

Decision 4 goes back to its advised option ("Six seeds on every class's central law, so 193's decision 4 goes back to
the advised option, and its design is committed again before it starts"): six seeds from 1,024 on every class's
central law and from 4,096 on a pushed law (1071). The classify step's read at 16,384 goes from one seed to three
(1071). The design and its criterion are committed again at 1071 on 192's newest dex and bundle, the first commitment
kept beside it, before any start, and rehearsed in an isolated folder: R3 judged through 16,384, each missing doubling
of its cells scheduled explicitly as a validation that touches no primary run and no floor, the replay to 65,536 an
extension; R2's law `23b6e2e423c7` scheduled explicitly to 65,536; E7 within R7 scored and shown in observation, a
miss stopping nothing (192 itself misses 2); R6 reading the operator's push above the zone's work; 193's folder
starting with only the dex, the study bundle the reference (`docs/agent/past/PLAN_1068.md`, decisions 3, 4, 6 and 8, as
adjusted at 12:19). Decision 3 stays as taken at 1066: recorded only.

At 12:27 ("lets make the blind draw just 1 campaign instead of 4, and set it to 10k laws, it feels cleaner"): the
blind draw is one campaign of 10,000 laws on one new search seed, in place of four batches of 2,500 on four, the grid,
the starts, the gates and the total unchanged; committed with the rest at 1071.

## Committed again at 1071

`graph_scale_dynamics/resources/readings/study_193_design.json` and `study_193_criterion.json` are the second
commitment (criterion committed 2026-12-12T13:57:42Z on the design's sha256 `8f73acfb...`); the first is kept byte for
byte as `study_193_design_1.json` and `study_193_criterion_1.json`, and the second names it under `replaces`. What
moved, each by the operator's word:

| | first (1066) | second (1071) |
|---|---|---|
| the blind draw | four campaigns of 2,500 laws, four search seeds | one campaign of 10,000 laws, one new search seed (12:27) |
| the classify step's read at 16,384 | one seed | three seeds (`focus_plan.search.second_seeds`; 10:24) |
| central and pushed laws | three seeds | six on every class's central law from 1,024, its healing on six, and on a pushed law from 4,096 (`focus_plan.search.six`; 10:24, decision 4 as advised) |
| healing's summary | its words and the worst standardized gap | beside them the damage put, the worst probe, its absolute gap and pooled spread, the largest component's share whole and damaged, the edges removed and added (decision 2) |
| R2 | read wherever the law reached 65,536 | the law pushed by the design to 65,536 once read in (`focus_plan.search.push_first`) |
| R3 | its cells run again at twice their moves | the same through 16,384; a cell short of its doubling scheduled at 1076 apart from every primary run |
| R7 | D1, D2 and E7 judged | D1 and D2 judged; E7 scored and shown, in observation |

Unchanged: the grid, the starts, the ladder, the budgets, the gates, the score, the run-length floor from 1,024, the
dex read in at the start (the newest, of 10:31Z, or one the operator sends after it) and every law of it read again to
16,384, the last doubling recorded and acting nowhere.

## Committed a third time at 1072

The operator, 2026-12-12 17:42 and 17:56 ("yes to all, make 1072 please"), on 192's bundle of 16:22:50Z and dex of
16:42:03Z (`docs/build_notes/BUILD1072_NOTES.md`, "Why"). `study_193_design.json` and `study_193_criterion.json` are
the third commitment; the second is kept byte for byte as `study_193_design_2.json` and `study_193_criterion_2.json`,
and the third names it under `replaces`, the first under it. What moved:

| | second (1071) | third (1072) |
|---|---|---|
| the blind draw's `nothing_read` | recorded below 16,384, a tenth let through there | acts from 4,096 and lets no law through (`campaigns[0].draw_engine`); in 192, 550 laws that read nothing to 4,096 took 70% of the hours at 16,384 and none scores |
| a let-through | drawn again at every size | lasts one size: a law the same gate holds again one size up stops there (`let_through_once`); a gate that holds nothing back is never spent; in 192, 50 laws let into 65,536 that way, none scoring |
| the focus's campaigns and the dex read in | 174's gates | the same, built on the blind entry without its draw engine |
| the folder's dex | every reading | none on fewer than three seeds (`dex_readings.seeds_at_least`), each counted under `held_back` |
| R3 | a missing doubling scheduled at 1076 | at 1077, the plan's 1076 one number on |
| R7 | D1 and D2 on every size a law ran | the same; a law the gate stops at 4,096 read to 4,096 (192 so read: D1 97%, D2 10%) |

Unchanged: everything else of the second commitment, `starts_apart_twice` recording and holding nothing back (it let
R2's law and 8 other scoring laws through in 192), and every bar.


