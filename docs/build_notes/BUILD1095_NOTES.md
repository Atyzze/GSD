# Build 1095: the dex keeps every plot of a law's page and draws it the moment it is read in; every start counts the same, for 195

**Type: what the dex keeps and shows, and a rule of the engine that is off until a study's design turns it on.** Made on 1094.
**Study 194 decides exactly as on 1094**; on 1095 every dex it writes keeps all sixteen plots of each law it has read again.

Two things the operator asked for on 2026-12-17:

- 11:16: "we want the dex to be able to store/recover the full first 16 plots, like that triangle and square count that was lacking
  etc? Let's fill in the blanks shall we? So that on import of dex, within seconds, we should be able to browse all the candidates".
- 10:44: "Yes.", to: "Shall I go with option 3 and build the change for study 195, leaving 194 as it is?", option 3 being the
  change made after 194, which "finishes under the rule it started with"; before it, 2026-12-16 19:09: "since when did we bias
  any of the starts? I thought we treated all of them equally".

# Part 1: the dex and the sixteen plots

## What was missing

| plots | kept in a dex before | drawn after an import before |
|---|---|---|
| mean degree, largest piece, reach, the four probes, the Einstein check | yes | no plot at all until the law had run again here |
| triangles, squares, curvature, energy a node | since 1091: dex 193 has none of them | the same |
| sweeps to rest, the energy gap, the checks | never | the same |
| how much of its start each chain keeps | no, though reach and degree give it | the same |

The page read the dex this folder had written last, and a folder writes out only laws it has run again itself. So a law read in
from a dex showed "no measured seed to read yet" until the fleet came to it, whatever its file held.

## What it does now

- **The page reads the files in `import/` themselves**, beside the folder's own dex (`dex_law.imports_of`, `joined`): a reading
  the folder wrote stands before the file's, and everything from the file is drawn dotted, "not verified here". The API
  reads a new file ahead of the first click (`keep_reading_ahead`).
- **Every size of every law keeps its run** (`observability/rung_run.py`, the field `over_run`): for each seed the sweeps from
  which each start stayed at rest, every check, how it ended; and the widest energy gap over the run. The analyzer writes it with
  the size's summary, and a dex and a bundle carry it. Sizes measured before 1095 are filled from their own seeds at the next
  write of the dex.
- **Blanks of older readings are filled** where this folder read the same seeds to the same numbers (`register.shared`): an
  imported reading takes the numbers it lacks and keeps its own.
- **The share of its start a chain keeps** is read from its reach at the page, so older dexes draw it too.
- **The Dex page lists every law read in** (`dex_law.listing`, `/api/focus/dex-laws`, the fold "browse the laws of the dex" under the
  strip): its terms, what its eight starts became at the largest size they were read at, its sizes, its zone; sorted on a press,
  filtered by typing ("square: kept"). Before, no page listed a law of an import until the folder wrote its own dex, about two
  minutes in, and then by class alone.
- **The law page draws all sixteen** with no seed run here, also for a law this folder never took in. A plot names the sizes an
  older dex lacks, and no longer says so of a probe that was refused or a count past its ceiling.

## Measured

- Dex 193, 710 laws and 8,912 readings: read in 1.5 s, then 23 ms a law on average with the fleet at work, the slowest 0.5 s.
- What the page draws from the stored run against what it draws from the seeds, six laws at 64 to 4,096, 3,394 values: the widest
  difference 0.05%, the rounding to four digits.
- A size's summary grows by about a tenth (some 1 KB).
- A fresh folder with dex 193 in `import/`, two cores, the fleet at work: the first law drawn 7 s after the dex was read in, all
  710 asked one after another in 12 s; the list on the Dex page in 2 s, a law opened from it in 2 s.
- A dex written by this build, its laws run to 4,096, put into another fresh folder: every size run on this build drew all sixteen
  plots with nothing run there; the sizes above it, from dex 193, said what they lack.
- The comparison proposed for later, its noise: 197 laws of dex 193 read twice at N=4,096 on wholly other seeds, 5 of 836 starts in 3
  laws ended in another word.

## What dex 193 still lacks

Its 8,912 readings carry no triangles, squares, curvature, energy or run: they were made before a dex kept them, and neither the
dex nor 193's bundle holds them. Study 194 runs every law of it again to N=65,536, and that fills them; the sizes above, which 9
laws have, stay without them until a press on those laws' pages runs them.

# Part 2: every start counts the same, for 195

## What was unequal

Since 1018 each start of a law in group A climbs on its own certified seeds, but the law climbed on its chain from empty: a
start not at rest drops out and the others go on, while empty not at rest, after its one longer run, stopped the law and all
eight starts with it. In 193 that stopped 607 laws with another start at rest short of the degree cap: 582 of the 10,000 drawn
blind (145 of them with random at rest), 21 of the 272 the check of dex 192 stopped, 4 in class work.

## The rule

`engine.policy.any_start_climbs` (`decisions/every_chain.without_empty`, `gone_on_without_empty`), read only in group A:

- Empty not at rest at N, its longer run done: the law is decided on its other starts at rest there, by the same gates. The
  first of them in the design's order leads, random where it is at rest; the next size is bought for those at rest alone
  (`facts.starts`), and the decision says since which N empty is out (`facts.empty_out_at`) and which start earned it.
- Empty is then out for good, as any start is that was not at rest at a smaller size.
- The law stops where no start is at rest. A start filled up to the degree cap goes on beside another and never keeps a law
  going alone.
- Empty keeps its one longer run first: it brings every start of the law along and gives some laws all eight.

## What it costs and what it does not give

- **Empty still runs** in every later seed of such a law, with random beside it: a seed's certificate compares the two, so no
  seed runs without them. A seed ends when every chain in it passes its checks; with empty never at rest it runs to its ceiling.
- **No full class**: a dex gives a class only where all eight starts are read (the operator, 2026-12-08 10:16). Such a law gives
  readings, start by start, and no class.

## How 195 uses it

- Its design says `"engine": {"any_start_climbs": true}`. No design of 195 is committed here: 194's result decides what it asks.
- `tools/stopped_by_empty.py <bundle>` names the laws to begin with: those a bundle's study stopped with empty not at rest and
  another start at rest, the size and the starts. Run on 193's last bundle it gives the counts above.

## Why 194's decisions are untouched

- Its design does not name the field, the field is off by default, and off it is left out of the rules' fingerprint: 194's
  fingerprint is `3e449670c67f62e9` in 1094's tree and in this one.
- The freeze is taken anew (`tools/science_freeze.py --write`) for `decisions/engine.py` and `decisions/every_chain.py` alone; no
  engine, probe or estimator moved, and the science a reading is made under is the same.

## Outputs of a law

None move: with the field off every decision is the one 1094 makes, and what the dex keeps more is read from the same seeds.

## Started in the sandbox

A study made for the sandbox alone, 194's design with the field on, its dex six of the laws the reader names, two workers:

- **20a1** (empty out at N=64, only the start from square at rest) and **2d03** (out at 256, the seven others at rest) went on
  to N=16,384, which was running when it was stopped; 1094 stops both where empty was out.
- **17ad** went to N=1,024 and stopped there, no start at rest short of the cap.
- **d1e5**, **dae5** and **efd9** read empty at rest here, two of them after the longer run, and went on as on 1094.
- Five of the six matched the dex as far as N=4,096, none differed. Home, Dex, Top and two of the laws' pages opened.

## The tests

- `tests/unit/test_a_dex_keeps_what_every_plot_of_a_law_draws.py` (new): the run of a size, a really packed dex read from its file
  with every value, blanks filled only from the same reading, the folder's own reading first, the read-ahead.
- `tests/ui/dashboard_smoke.js`: the list, sorted and filtered. `tests/ui/live_law_check.js`: the page of a law held only in the dex.
- `tests/ui/candidate_smoke.js`: all sixteen plots of a law no seed of which ran here, and the sizes an older dex lacks.
- `tests/integration/test_each_start_s_numbers_fill_the_rung_summaries_written_before_postgres.py`: the run filled beside the starts.
- `tests/unit/test_a_law_goes_on_while_any_start_is_at_rest_where_its_design_says_so.py` (new): who goes on, who leads, when the
  law stops, empty staying out, its longer run first, a start at the cap, a law being classed untouched, a recorded decision
  replaying, 194's fingerprint.
- `tests/unit/test_a_bundle_names_the_laws_the_start_from_empty_stopped.py` (new): the reader.

## Verification

5598 passed, 41 skipped in 2222.64s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.07s (0:03:03)
