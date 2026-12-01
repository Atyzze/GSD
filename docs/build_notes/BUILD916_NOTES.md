# Build 916: the zoning by what holds at two sizes, a loop that does not wait or idle, study 183

**Type: a study build, on the operator's word of 2026-12-01 12:28** ("agree with all recommendations", on the design
put to them from study 182's bundle of 10:15Z) and of 12:01 ("a new study 183 to design, take all data from 182 to
redesign 183 from scratch [...] main aim is to reduce the amount of zones where possible and to make sure its all
automatically fully mapped and checked for cross overlap/universality between all of them"). Made on 915. It carries
what was built as 916 on 2026-11-29 and never released (the zoning's state, the paper's shadow, forecasts, an edge
followed, hand pushes first). Study 182 is not touched. No score, kind, gate, decision or probe reading of any law
moves: no frozen source is touched, and the gate's science freeze holds them.

## What study 182's last bundle showed

Read with `tools/study_182_reading.py`, `tools/schemes_compared.py` and the scripts of the session
(`docs/LESSONS.md`, "From the session of 916"). Every number is from the bundle of 2026-12-01T10:15:43Z, by 913's
reader unless said.

| what | number |
|---|---|
| 182's criterion | 4 of 7 hold; edges (P4), the blind draw after the zones (P6) and "nothing above a line from empty" (P7) fail |
| the zoning | 42 zones mapped in 14.9 hours, 129.6 of 238 core-hours offered used, 16,734 runs |
| then | one search (zone 48, S182-C8-G2551) waited on its last edge from 01:55Z of 11-30 to the bundle, 32 hours; 13 of 16 workers idle, about 420 core-hours; the blind draw ran no graph |
| a start's word at 4N is its word at N | 64: 77%, 256: 76%, 1,024: 83%, 4,096: 84% (3,840 starts), 16,384: 90%, 65,536: 92%, 262,144: 98% |
| a law's whole class at 16,384 is its class at 4,096 | 24% of the 480 laws read at both; 7 of 42 zone centres |
| by word, 4,096 to 16,384 | kept 99%, empty 98%, dark 88%, full 83%, a line 82%, another 52% |
| centres that only keep at 16,384 | 12 of 42; 19 of 42 keep or read nothing that holds at both sizes |
| edges held at 16,384 | 83 of 213 by 913's judge (39%), 67 of 137 by 915's (49%) |
| is it the degree alone | no: in 217 of 288 dex laws two lattices of one degree fare differently (bcc kept where the tesseract is not: 129; triangular where cubic is not: 81) |
| above a line from empty or random | six starts in five laws read 1.5 to 1.7 at 16,384 and rising: S182-C8-G385, its steps S182-C10-G15166, G15406, G15442, and S182-C8-G709; nothing listed or pushed them |

The 480 laws read at both sizes are zone centres and edge laws: near an edge by construction, the hard end of the
dex. Why zone 48's last edge was never read is **not found**: both its laws have every run and every reading in the
bundle's tables, so `zone_search.run_whole` stayed false on a queue the bundle does not carry (a probe or an
evidence rebuild left queued or leased is the suspect). 916 does not need the cause to stop it happening: see 3.

## What changed

**1. A class is the words that hold at two sizes** (`observability/schemes.py`: scheme `916`, classer `settled`,
zoner `settled-class-in-term-set`; `operations/dex_groups.py`: `second_size`, `above_of`). After the check, every
dex law not parked by its words at 4,096 is run in the edges' campaign to N=16,384 on one seed (the plan's
`second_n`, `second_seeds`). A start whose word at 16,384 is not its word at 4,096 is **unsettled** and names
nothing. A class is then: what empty and random make, which lattices are kept, what the rest end as ("keeps bcc;
the rest another dimension"). A class that only keeps, or in which nothing holds, is parked; one zone is offered a
settled class a term set. No zone is chosen before the second size is read; a law not read within
`second_wait_hours` (6) keeps its words of 4,096 and says so. Once the zoning has begun the parked laws are read at
16,384 too, sixteen at a time, and a keeper whose words change is classed again. On 182's data this is 37 classes
where the eight words gave 150, and about 23 zones where 42 were mapped (an estimate from its centres).

**2. A zone's laws carry its name** (`zone_search.named`, `zone_name`; `focus.recoded`). The central law of zone 7
is `S183-Z7-G0`, the laws its search makes `S183-Z7-G1` onward, given when they are made, so no hex stands where a
law has not run in the campaign it was made in (the cause of `S182-C5-7d3517ab`). The push list, the N-push, the
zones and the law page's title use it; a law's campaign code stays as its second name. A dex law keeps the code it
came with.

**3. No wait without a name and an end** (`zone_search.why_not_whole`, `stalled`, `give_up`; the plan's
`wait_hours`, 2). When a search waits on laws that have nothing queued and nothing running, the page says which
test holds it (no run queued at a size, probes queued and not taken, its readings being put together, with since
when) and when it will be given up. After `wait_hours` the unread step closes its line, the unread edge is recorded
"not read" with the cause, and the search ends with what it has. The cause is in every bundle (`focus.json`,
`waits` and each search's `gave_up`).

**4. The zoning is done when the choice has nothing to choose** (`operations/zoning.py`: status "passed over";
`state["passed_over"]`). In 182 five zones were never going to be searched (two written on paper, one the central
law of a zone already mapped, two passed over by the choice) and the page counted them as waiting: "42 of 48" for
ever. A zone whose laws the choice passed over, or any waiting zone once the choice has nothing to choose and no
search runs or stands aside, is now "passed over" and the zoning says it is done.

**5. After the zones the fleet stays busy** (`push_ladder.step`, `beside`, `at_once`; `modes.compute`; the worker's
claim). The push ran one law at a time on three seeds. It now runs as many laws side by side, to 65,536
(`push_side_to`), as half the workers hold while a zone or the blind draw has work (`push_share`), and all of them
when nothing else has; above 65,536 only the first law runs, as before. With the stuck search gone the blind draw
takes what the push leaves, as the fleet's order always said.

**6. Scouts and lucky hits** (`operations/scouts.py`, contract `gsd-scouts-1`, the controller's pass). Every law a
zone search ran, and every blind law decided at 4,096, is looked at once: if its empty or random start reads above
a line it is listed as a lucky hit and pushed one size deeper (to `hit_to`, 262,144, at most). A blind law that
makes or changes something at 4,096 is run to 16,384 on one seed and, if its words hold, pushed to 65,536
(`scout_to`).

**7. Universality** (`operations/universality.py`, contract `gsd-universality-1`). With no run, the central laws
are grouped: two are of one class when every start is in the same state and, where a start reads a dimension,
d_s, d_V and d_w agree within a tenth or three standard errors. Degree is left out on purpose: it is not an
exponent. The Dex page lists the classes, their central laws and how many term sets share each.

**8. Study 183** (`resources/readings/study_183_design.json`, `study_183_criterion.json`,
`tools/study_183_reading.py`). 182's draw on four new seeds; a design may now carry its own plan settings
(`focus_plan`, read by `focus.plan_for`), so 183 runs scheme 916 and every other study keeps the plan file's. Its
criterion has eight predictions, each read from a bundle's `focus.json`.

**9. The pages.** The fleet ladder has a column "most used": the most work one seed has used at each size, marked
where it reached the budget, which is what "cut" counts (`observability/kappa_seconds.py`, read as the timings
are, from the measurements as they arrive). The Dex page says how the second size stands, how many starts changed
their word, the lucky hits, the scouts and the universality classes. The law page's identity block folds away and
stays folded.

**10. From 916 as first built** (2026-11-29): the zoning's state and its end, the paper's word for every lattice
start read with no run and kept beside the runs, what the smaller size foretold of an edge's laws written before
their runs and compared after, an edge that moved followed one step, a central law one size past 65,536 only
where 65,536 was not as told, a law pushed by hand first, the Top page's ten deepest laws, the N-push in red.

## What it does not do

Said to the operator as part of the design and not made in this build; each goes to 917 or after
(`docs/ROADMAP.md`).

- **The dex is verified again in full.** A search reads its centre's own runs in this folder, so a law cannot be
  taken on trust without them; skipping the check for a dex of the same host and science needs the check reworked.
- **The dex's file is as it was** (`gsd-dex-1`): no reading by size marked imported or run here, no universality
  classes or lucky hits in it, exported on the old schedule. They are in every bundle's `focus.json`.
- **The campaigns are 182's**: the four blind ones, the dex's, and N, S, D, E and P made as the focus needs them.
  One "map" campaign for N, S and E is not made. There was no control campaign to drop: 182's design had none.
- **A missing point on a plot does not yet say why.** Why A3 and A4 lack the largest size, why A16 stops at the
  home campaign's sizes and why the curvature's timings stop at 16,384 are not found.
- **One seed at 16,384 is assumed to class a law as three would.** The bundle cannot say: its tables hold means.
  P1 and P3 of 183's criterion are where it shows.
- **Nothing on a host has run it.**

## For the operator

- **Starting study 183**: stop study 182's fleet when its pushes have given what you want and take its bundle and
  dex; in a new folder `uv run python main.py run --allow-host <host> --study 183`, with `dex_182_*.tar.zst` in the
  new folder's `import/`. Expect the check (about an hour for 289 laws), then "every law that is not parked is
  read at N=16,384 on 1 seed" on the Dex page for a few hours, then the zones.
- A bundle is read by `python3 tools/study_183_reading.py <bundle>`.
- The numbers that steer it are in the design's `focus_plan`: `wait_hours`, `second_wait_hours`, `push_share`,
  `push_side_to`, `scout_to`, `hit_to`, `confirm_to`, `surprise_to`.

## Acceptance, line by line

| what | where it is held |
|---|---|
| the settled class, its name, its zones; 915's classes unchanged | `tests/unit/test_study_183_zones_by_the_words_that_hold_at_two_sizes.py` |
| the second size bought on one seed, read, given up after its hours, the keepers after | the same, and on a real database `tests/integration/test_study_183_classes_a_dex_at_two_sizes_before_it_zones_postgres.py` |
| a wait named and given up, the search ending with what it has | the unit test |
| zone names, G0 for the central law, no hex where a name is known | both |
| laws pushed side by side on half the workers, the mode listing them | the unit test |
| a lucky hit listed and pushed, the laws a search ran found for the scouts | both |
| central laws grouped by their states and three exponents | the unit test |
| a zone passed over does not hold the zoning open | the unit test |
| study 183's design, plan, criterion and reader | the unit test |
| the most work a seed used at a size | `tests/integration/test_kappa_seconds_postgres.py` |
| the pages | `tests/ui/dashboard_smoke.js`, `tests/ui/candidate_smoke.js` |
| the full lane green | the Verification below |

## Verification

4428 passed, 41 skipped in 1233.32s (3 lanes at once)
