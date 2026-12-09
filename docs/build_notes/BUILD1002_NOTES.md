# Build 1002: every law of a dex classed from its own readings, the class table, each law's trail

**Type: a change to what a dex holds, and the plan from 1002** (the operator, 2026-12-07 16:57: "updated roadmap
please for the coming next 8 builds ... more critical stuff that has to do with verifying the data structures and
pipelines themselves ... deserves priority ... main goals remains stabilizing around a specific dex format"; "these
zones again/still?? yeah I think we do better by unifying these different names under a class ... observed & recorded
finite size scaling behavior over a fixed interval (x4) ladder"; with 189's bundle of 15:53:20Z and its dex of
15:58:19Z). Made on 1001. No engine, no schema, nothing the fleet runs; what the folder writes into its dex each hour
changes, and the names the pages give laws follow it.

## What the data said

Read on 189's bundle by `tools/study_189_reading.py`: P1 to P5 hold, the stall of 188 gone; P6 not yet, no law
classed; P7 "374 runs queued and 0 running at 15:53:01Z", read at the instant of the bundle, ten seconds after the last
run finished at 15:52:51Z, so the fleet stopped for the bundle and stalled nowhere (the reader reads P7 over the last
hour from 1005). Of 40.7 core-hours in about 3.25 hours, the zone search took 22.4 (55%) mapping frozen zones (Z1, every
ring alike to 0.8 and no boundary; Z2, alike to 0.1 with 8 boundaries; a third in focus), the blind draw 16.2, and
preemption lost 0.84 (2%). Of the blind draw's chains, 39% end with no edges and take 3.5% of the chain time.

**Why 189 had no class.** The folder classes only laws read in from a dex: its grouping (`dex_groups.keep`) acts in
a study that read a dex, so a blind study never classes its own laws, however many of them read at 4,096 and
16,384. Dex 189's 141 laws all did, on 3 seeds.

## What changed

**A law's class read from its own readings** (`dex_groups.conditions_of_readings`, `read_from_readings`): a law's
readings at N=4,096 and N=16,384, each start's numbers as the dex keeps them (`per_start`, made back into the shape
the class reader takes by `rung_starts.sides_of_per_start`, the inverse of `per_start_of`), read by the scheme in
force as the folder's class reading reads its runs: the conditions at 4,096 and the states at 16,384 as `above`, both
said `from: its recorded readings`. Where the folder read a law itself (a dex read in, `dex_groups`), its reading
stands (`dex.conditions_held`).

**The class table** (`dex.with_classes`, `class_table`, `gsd-class-table-1`), in every dex the folder writes and every
one `tools/dex.py make` writes: a class is a law's eight settled words, numbered as the names' registry first numbered
them, so its number is the C of the law's name on every page; each class with its words, its members, the regions its
members' zones mapped and the outcomes they reach; the laws not read at both sizes from every start listed as **not
classed**, the class a law begins in. The folder notes the numbers for the pages at each hourly write, as before, now
for every law the table classes.

**Each law's trail** (`dex.trail_of`, `with_trails`, `gsd-law-trail-1`): at each size, its seeds and how many are
certified, refused (by the refusal's name) or unjudged (prior runs with no verdict), the first and last UTC a run of it
was recorded and the sources that ran it; and its classes over time, a line each time its class changes (its number,
its words, the dex's time and the folder that wrote it; a law that leaves every class gets a line `not classed`),
carried from dex to dex by `merge`. The register keeps both (`register.LAW_KEPT`).

**`tools/dex.py classes <dex>`**: a dex's laws by class, read so where the dex did not class them, `--json` for the
table.

## Through the dexes the operator sent

| dex | laws | classed | classes (eight words) | outcome classes | the largest |
|---|---|---|---|---|---|
| 189 (15:58:19Z) | 141 | 141 | 7 | 4 | C1, 69 laws: bcc kept, fcc dark, the rest empty (region Z2); C4, 49: triangular kept, fcc dark, the rest empty (Z1) |
| 188 (10:03:56Z) | 56 | 56 | 2 | 2 | C1, 55 laws: triangular kept, the rest dark (Z1) |
| 187 (21:43:59Z) | 376 | 375 | 142 | 92 | C1, 60 laws: triangular kept, the rest dark (Z1, Z12) |

Each was made again with its classes (`tools/dex.py make`), read back and made again: every law's trail, class
history and number, and the class table, the same (the made dex's time, its sources and its zones' verification
naming the new dex, as any dex made again). Dex 187's 142 classes from 376 laws are the reason a class's tolerance comes
next: two laws keeping a lattice at exponents a hair apart are two outcomes today (the merge into the smallest set,
1008). Reading dex 187's classes takes about 1.3 s, its class table 1.1 s.

## The plan from 1002

`docs/agent/PLAN_1002.md`: 1003 the dispute protocol and the heal of dex 187; 1004 classing by knockout first, the
folder classing its own laws live; 1005 the fleet's order said and measured, study 190 designed; 1006 Home the blind
map; 1007 the Dex page the register, Top with the Explorer; 1008 189 and healed 187 merged; 1009 predicting before
running; 1010 the handover. The heal's design (study 187h) and a focus that begins from a dex's entry, begun on the
way to 1002, wait on the branch `heal-wip` for 1003.

## The sandbox

A study of 189's design started on this tree in a folder of its own (`.study_classes`, a schema of its own, two
workers, 900 s), ran and stopped clean; its dex, written at the end by `dex.write_folder`, holds no law yet, none
having read at 16,384 in 15 minutes on two workers, so the class table is shown on the dexes the operator sent
(above) and the folder's own write by the integration tests that write a folder's dex (the seeded study's now holds
every law of it in its table and every law's trail).

## The tests

`tests/unit/test_a_dex_classes_every_law_from_its_own_readings.py`: a reading's starts back into the class reader's
shape; a law classed from its readings at both sizes and not without the top one; a trail counting seeds by verdict;
every law in the table, its number its name's C, its line written once while its class holds; a law that moves class
or leaves every class saying so; the tool reading a written dex.

## Verification

5032 passed, 41 skipped in 2151.78s (3 lanes at once)
