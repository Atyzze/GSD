# Build 1094: the dex runs one size at a time from the smallest up, and the pages say how far it is and when it ends

**Type: the order the dex's laws run in; what Home, Dex, Top and a law's page show under study 194** (the operator,
2026-12-16 19:42: "there isnt even an ETA provided as to how long the dex will take to sync , the top page doesnt even show
the progress, and the home page also doesnt show anything in the now researching box anymore"; 19:55: "why is there no +
button for the empty start colum? and where is the GB/MB size? ... we cna clearly see up to 4kN finished but plots only show
up to 1kN? ... and why the start type names being repeated in the progress colum"; 20:08: "when verifying the dex, doesnt it
make most sense to work from the bottom up ... dont start the N256 ones until the N64 ones are confirmed ... anywhere we have
to wait more than our regular 4s interval, we want a progress bar + an eta :) seeing a different progress bar here per N rung
feels ... off"). Made on 1093. 194's design, its criterion and its laws are untouched: the same runs, in another order.

1093 was sent without its pages being opened under 194's way of running: no blind campaign, a listed one and a dex. Each of
the first three faults below is that.

## The order of the dex's runs

- **Before**: 48 laws of the dex were open at a time, each as far as N=4,096, and every
  larger size waited for all of them. Six sizes crept along together, so no size ended and no time could be read off one.
- **Now** (`operations/bottom_up.py`): every law is open from the start and no law of the dex starts a size before every
  law has run the one below and been compared with its record there. The worker's claim already knew a largest size for a
  dex being verified (`work_groups.VERIFYING_FLAG`); 194 now sets it, size by size, on every pass of the controller.
- **A worker with none of those runs left takes the listed laws**, so the end of a size leaves nothing idle.
- **What cannot hold the rest up**: a law that ended; a law that differs (named at once, on Dex and Top); a law that is not
  going on though nothing of it is queued (two minutes); a comparison that does not come (ten).
- **The comparison keeps up**: each law is compared at every size it finishes (it was once, at its end), every 15 seconds,
  for six seconds at most.
- A folder of 1093 goes on where it is: laws ahead wait, the rest catch up from N=64.

## The pages

- **The Dex page's strip is steps again**: the import, the re-run, the listed laws, each with its bar, its share of the work
  and when it is done. The sizes are one line under it: those done with the time they took, the one open with its laws, its
  seeds under comparison and its end, those ahead with their end.
- **The time left** (`operations/eta.py`): the seeds still to run at each size times what a seed took here, its run and then its probes,
  which hold the same workers, once 15 have run; before that its record's time and what a seed took here beyond its record, or
  the last size's grown with N. The end told to the operator at 19:45 on the 16th had counted the runs alone; in the sandbox
  the probes add 35 to 110% to them, by size and law.
- **An expected time is also a check**: a size keeps the time it was expected to take when it opened (from the first size whose
  time has a basis here: none before N=1,024 has been timed), and the page says when
  it is taking more than one and a half times that, or when no seed has ended for longer than three usual ones. A dex being
  written says what is left by the last write, and when it is past twice that.
- **Top** says the same line above its classes and, in each class, how many of its laws have run again and up to which N.
- **Home** showed nothing: it took campaign 1 alone as the study, and there campaign 1's laws wait. A study that lists its
  laws is now all its campaigns, and the headings say "the dex and the listed laws" where they said "the blind draw".
- **A law's page**:
  - every start has its +, empty too: a seed of empty runs with random beside it, the run it is checked against;
  - a seed of some starts only has its bar in the column of each start it runs, no name beside it; the progress column holds
    the seeds of every start;
  - the memory is said wherever a run recorded it: a start whose graph ended with no edge had no price, so no number; with
    fewer than two sizes from N=1,024 it is what the seeds that ran there held;
  - each start is drawn on its own seeds (`observability/start_by_start.py`), as 194 lets it climb. Law 4fb0 at N=4,096 had
    one seed of three whose random start was not at rest, and the page hid all eight starts for it; seven are drawn now, and
    the line under the plots names the one that is not.

## What it does not change

- **The class letters of such a law still read refused.** They are the dex's, by the operator's word of 2026-12-08 10:16 (a
  law with a start unread has no class), and changing them changes what the dex says of every law.
- **The start from empty still stops its law** where it is itself not at rest (`every_chain._decide_every_chain`): asked of
  the operator on 2026-12-16 at 19:08, not answered yet, so not built. 1093's notes said 85 of the 272 laws that 193's check
  stopped: it is 76, 21 of them with another start at rest.

## Waits with no bar or no time yet

Looked through at the operator's word of 20:08. A bar and a time: the steps of the dex, its sizes, a class on Top, a seed under
way (Home, a law's page), a law's size, the writing of the dex, an upload (a share, no time). **Not yet**: the start of the
folder in the terminal, its calibration and the reading of a dex put into `import/` (words only); a study bundle being made
(its steps and shares, no time); a page that loads for longer than four seconds (Explorer counts its campaigns, the others
say "loading"). They are named in `docs/agent/NEXT_BUILD.md`.

## Outputs of a law

None move: no engine, probe, estimator or frozen source changed; which job a worker takes next did.

## Started in the sandbox

- **The whole dex 193 on two workers**, begun on 1093's order and taken up on this one: all 710 laws opened within three
  passes, the five laws ahead waited, N=64 went on alone.
- **Seven of its laws from a fresh start**: N=64 ended, was compared, N=256 opened within a pass, then N=1,024; the listed laws
  ran in the gaps; seven of seven matched at each size.
- **Laws 3d37, c2b9 and 4fb0**, the three pages the operator sent: 4fb0 drawn to 4,096 on seven starts, the memory said in all
  three. Home, Dex and Top opened in a browser on both folders.

## The tests

- `tests/unit/test_the_dex_runs_one_size_at_a_time_from_the_smallest_up.py` (new): when a size opens, what holds it and for how
  long, what a worker is offered, the laws opened at once, when a size is late, the strip's three steps.
- `tests/integration/test_study_194_starts_its_list_and_the_focus_starts_nothing_by_itself_postgres.py`: on a database, N=256 not
  claimable while one law runs N=64 or is not compared, then open; a law that ended holding nothing back.
- `tests/unit/test_the_dex_run_again_says_when_it_is_done_and_how_far_it_matches.py` (new): the time left, the laws matched so
  far, Top's counts, Home's campaigns.
- `tests/unit/test_the_law_page_draws_each_start_on_its_own_seeds.py` (new): which starts are drawn, and that the score, the
  class and the starts' reading stay as they were.
- `tests/ui/dashboard_smoke.js`, `tests/ui/candidate_smoke.js`, `tests/ui/door_check.js`: the same parts as drawn.

## What the operator does

Stop 194, unpack 1094 over its folder, start it with the same command. Everything run is kept; a seed under way goes on from
where it was saved.

## Verification

5582 passed, 41 skipped in 2020.67s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.00s (0:03:03)
