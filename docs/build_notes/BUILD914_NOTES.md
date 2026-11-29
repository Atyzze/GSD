# Build 914: zones side by side, a search that waits on nothing it can buy, and a page that says where it stands

**Type: a study build, on the operator's word of 2026-11-29 12:52** ("go", on the plan of four builds, 914 to 917,
sent that morning), made on 913 from study 182's bundle of 2026-11-29 11:21Z (19 minutes after its check ended) and
its dex of 11:09Z. Study 182 runs on 913 and is not touched. No score, kind, gate, decision or probe reading of any
law moves: no file a law's outputs are computed from is touched (nothing under `engine/`, `scaleflow/`,
`decisions/`, `measurements/`, the score, the starts' reading, the three other engines or the schema differs from
913, and the gate's science freeze holds the frozen sources; `tools/outputs_of_a_law.py --against` 912's record is
run once on the last of the four builds). What moves is when the zone search buys its
runs, how many zones it holds at once, how far a zone's central law is pushed by itself, and what the Map page, the
Dex page and the law page say. The judge of a step is 913's; 915 makes it one of several that can be compared.

## What the operator asked

What they said aloud over study 182's pages, as it was written down for this build (a summary, not their words): no
dead time between zone searches, with workers idle and the page saying nothing runs, so the page explains what it
waits on or the search does not wait; a row of the Dex page opening on the best law, not the last of its list (class
25 showed S178-C11-G820 while the search stood on S176-C11-G94); the focus panel saying which zone is being
explored; what changed between two dexes (182's went from 2.8 to 3.8 MB); a chosen law pushed to a larger N on
demand, with what it costs; and the law page showing a law's class and ranges. In their own words at 12:52, on the
plan's "no push during zoning": "at the end of a zone, to confirm it, we run
the central law and push its N, maybe not all to 1M by default [...] what would be the best tradeoff? and either way
it is configure-able later on easily no?" At 12:56: "push them to github too when finished a build, so that I can
merge it".

## What 182 showed (bundle of 11:21Z)

By its criterion 5 of 7 predictions hold and 2 cannot be judged yet (`tools/study_182_reading.py`): 152 laws parked
in 10 classes, 48 zones offered where 181 had 112, the lattice control parked at the check as "keeps square". The
check ran 10:09:22Z to 11:02:17Z.

**Where the first zone's time went** (S176-C11-G94, 178's Z6; `focus.json`):

| moment | Z | what it waited on |
|---|---|---|
| chosen | 11:02:17 | |
| begun | 11:03:21 | the focus's step, once a minute outside the stages "edges" and "confirming" |
| its laws stand | 11:04:25 | the same minute again, though its three laws were judged from the check's conditions |
| first run bought | 11:04:33 | its centre read where its steps are, alone |
| terms off bought, read | 11:05:35, 11:06:03 | the centre's reading before any term was switched off |
| edges found | 11:12:03 | 21 steps, one a line a round, median 74.5 s a step |
| mapped | 11:18:21 | 9 laws at 16,384, median 238 s an edge, nothing else running |

It used 2.317 core-hours of the 4.3 its 16 minutes offered on 16 slots. At the bundle's moment the fleet's own
diagnosis was `SCHEDULER_UNDERFILL`: 3 of 16 slots active (the central law's push at 16,384), 13 unused, the next
zone in its first minute.

**What a push costs on this host** (the push ladders of 181 and 182, three seeds side by side):

| to N | wall time | memory a seed |
|---|---|---|
| 65,536 | 10 to 15 minutes | 1 to 2 GB |
| 262,144 | 0.7 to 3.6 hours | 4 to 7 GB |
| 1,048,576 | 5.5 to 49 hours | 17 to 29 GB |

A zone's search cost 2.3 core-hours: a push to 65,536 adds a quarter to a third, to 262,144 one to five times the
search, to 1,048,576 seven to sixty times. With 48 zones offered, every central law to 1,048,576 is more compute than
the whole zoning; to 65,536 it is about 30 core-hours in all.

**What 914 leaves for 915**: the first zone found 4 edges and 1 held at 16,384. Its centre's square start reads d_V
2.265 where an untouched square reads 1.999, 0.016 past the quarter, so "another"; its neighbours read 2.24, so
"kept"; at 16,384 all read 2.10. The one edge that held is the random start's mean degree at 0.050 against 0.052,
either side of the "empty" line. Each law is compared with a threshold where the two laws should be compared with
each other. And the curvature panel of the zone's central law (two bands: starts with triangles fallen into complete
clumps of 15 to 22 nodes at kappa 0.95, grids at 0): across the dex 22 of 248 laws clump in some start, 17 of the 63
that reward the plain square count and none of the 70 that reward the square without a diagonal; the state of a start
at 4,096 is told from what is seen at 64 in 82% of 1,984 starts, at 1,024 in 89%; 115 of 147 keepers are fully told
at 1,024 and 14 of 81 changers. Both are 915's: a judge with a margin, and a forecaster.

## What changed

**1. The focus steps every five seconds while any zone is searched** (`operations/focus.py`: `searching`,
`interval_of`, `SEARCHING_INTERVAL_SECONDS` 5.0, was 15.0 and only in two stages): from a zone chosen and not yet
taken, through every stage of a search, and while any search stands aside. A step that takes long rests longer, so
the focus takes at most a fifth of the controller's time (`rest_of`, `STEP_SHARE`). The controller already wakes on
every run and reading that finishes; the minute was the focus's own.

**2. A search buys at once what it can** (`operations/zone_search.py`, contract `gsd-zone-search-6`). On entering
its stepping stage it buys its centre where its steps are read and every term switched off in the same pass
(`_off_put`), and on workers left free the first step of every line (`_first_ahead`), before any of them is read. A
term that then reads alike switched off closes its line though a step was bought ahead (`essential`: only a step
read, or bought in its turn, keeps a line open). On free workers a line's next points are bought to three verdicts
on, breadth first over the lines (`ahead(line, depth)`, `_look_ahead`, the plan's `search.ahead_depth`): 906 bought
one verdict on.

**3. Zones side by side** (`may_step_aside`, `step_aside`, `aside`; `focus._step`; the plan's
`search.side_by_side`, 2). Once every run of its edges at the confirm size is bought, a search steps aside
(`state["aside"]`): the next zone is chosen and begun in the same step, and the search aside is advanced each step
until its edges are read, then ended as before (its zone, its region, its central law). A law of a zone still being
read is passed over by the choice (`dex_check.searched`), the ring method takes no law while a search is aside, and
the fleet's mode counts a search aside as zone work (`modes.zone_work`). `side_by_side` 0 is 913's one zone at a time.

**4. A zone's central law is pushed to 65,536, and deeper on a press** (the plan's `search.confirm_to`;
`push.add(until=)`, `push.ceiling_of`, `push.to`, the action `push_to`). The push list's entry carries `until`; the
ladder ends there by its ceiling rule. A law the operator pushes goes to 1,048,576 as before; "push past" as before.
`push.cost` prices each size of 65,536 to 4,194,304 from the law's own runs at the two sizes below (time between
linear and the cube of N, memory between linear and its square, as the ladder prices them), three seeds side by side.

**5. What the fleet waits on, in words** (`zone_search.awaited`, `waits_on`; `focus.waits_of`, `waits_words`;
`state["waits"]`): for the zone in focus and each search aside, the laws it waits for by part (its own reading, a law
of its zone, its centre beside its steps, a term switched off, a step, an edge), to which size, and their seeds
running and queued; when none is queued or running, that its probes are being read. The Map page shows it under the
law in focus, with the searches aside.

**6. The Dex page opens a row on the centre searched** (`dex_groups.shown`, `centres_of`, `depths_known`; in
`reading`): a zone's and a class's law to show is the centre a search stood or stands on, then the law read to the
largest size, then the best score, and the row says which; its laws are listed in that order.

**7. The focus panel names its zone** (`focus.placed`): the candidate zone's number on the Dex page, its class by
number and name, and the region of the study it was read in from when it is searched again.

**8. A dex says what it adds** (`operations/dex_changes.py`, contract `gsd-dex-changes-1`; `tools/dex_changes.py`):
every dex written carries `changes`, against the dexes and bundles read in: laws new and gone, laws read to a larger
size, laws verified once more, laws classed for the first time or moved to another class, zones new, and the bytes
of each part. Between 181's dex and 182's: the same 249 laws, 248 verified once more, 248 classed for the first time,
the laws' page from 1.53 to 2.02 MB written compactly (conditions 0.26, fingerprints 0.14, seen 0.05, verified 0.04).

**9. The law page says a law's class, zone and what a push costs** (`operations/law_place.py`, contract
`gsd-law-place-1`; `/api/focus/law`; `candidate.html`, `placeBlock`): its class from the condition of its eight
starts, drawn as on the Dex page; each mapped zone it is the centre of, the central law of, a law of, or inside the
edges of, with every parameter's range in its own numbers and which edges held; where its push stands; and a table
of sizes, each with its time, core-hours and memory, and a button that pushes it there.

## What it does not do

- **The judge is 913's.** A threshold a law sits on still makes an edge that is not one; 915.
- **The blind draw still waits for the zoning.** With zones side by side there is zone work in every stage; a blind
  law run on a free worker would also need its probes and decisions scheduled beside the zone's, which the fleet's
  modes do not do. Left as it is.
- **No step is skipped on a forecast**, and the push goes no deeper by itself where 65,536 surprises: 916, once
  915's forecaster has been compared on bundles.
- **Nothing on a host has run it.** The loop's order is tested against a database with readings held back and let
  go (`tests/integration/test_the_first_zone_is_searched_by_stepping_and_halving_postgres.py`), not against a fleet.

## For the operator

- Every mapped zone's central law now goes to 65,536 by itself: one number, `search.confirm_to`, in
  `graph_scale_dynamics/resources/readings/focus_plan_1.json`, read when a study starts. The law page's buttons
  push any law to 65,536, 262,144, 1,048,576 or 4,194,304, each with its cost.
- A study started on 914 is a new study; 182 is not moved to it. The next study starts on the last of the four
  builds that passes its gate.
- Measures to read on that study's bundle: the time from a zone chosen to its first run (a minute and two more on
  182; seconds here), the core-hours a zone uses of those its minutes offered (54% on 182's first zone), and the
  minutes from one zone mapped to the next.

## Acceptance, line by line

| what | where it is held |
|---|---|
| the focus's pace, a slow step's rest | `tests/unit/test_a_zone_search_waits_on_nothing_it_can_buy_now.py` |
| points bought two and three verdicts on, first steps bought with the terms off, an inessential line closed | the same |
| a search steps aside, the next zone chosen then, its end closing its zone once | the same; `tests/integration/test_the_first_zone_is_searched_by_stepping_and_halving_postgres.py` |
| what a search waits on, by stage, in words | both |
| the central law to 65,536, the button to a chosen size, the price of each size | both |
| the row's shown law, the focus's place, the dex's changes, the law's place | `tests/unit/test_a_dex_row_opens_on_the_centre_searched_and_a_dex_says_what_it_adds.py` |
| the Map and Dex pages | `tests/ui/dashboard_smoke.js` |
| the law page | `tests/ui/candidate_smoke.js` |
| 181's dex against 182's | this page, from `tools/dex_changes.py` |
| the full lane green | the Verification below |

## Verification

4392 passed, 41 skipped in 1458.48s (3 lanes at once)
