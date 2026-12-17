# Reading study 189, and what it says for the builds after 1007

Written at 1007, the handover, for a session that opens the archive cold: 189's bundle of 2026-12-08T06:00:18Z read
with this tree's tools, what each number is, the command that gives it again, and what it says to do next, beside
the dex of 05:41:57Z. That dex first arrived as text: the chat's upload asked for its "text encoding" and every byte
that is not text was replaced (2,824,008 times `ef bf bd` in 12,306,203 bytes; a zstd archive begins `28 b5 2f fd`).
Sent again at 07:34 inside an archive of its own, it came whole: 6,790,656 bytes, nine members, 812 laws, 103,232
chains and 15 regions (`tools/dex.py show`), made by 998 at 05:41:57Z.

## What 189 is

188's design on four new search seeds, blind from an empty register, on 998 (`study_189_design.json`, its criterion
P1 to P7 in `study_189_criterion.json`, read by `tools/study_189_reading.py`), in `/data/projects/GSD/189/main` on the
operator's host from 2026-12-07 12:37:37Z. Its first bundle (15:53:20Z) was read at 1002; the one read here covers
17.4 hours, all on 998. The operator started study 190 on 1006 in a folder of its own on the morning of 2026-12-08
("I have just started 190 on build 1006", 07:10 local).

## The commands

    python3 tools/study_189_reading.py <bundle> --json <reading.json>    # P1 to P7, and the seeds' end times
    python3 tools/dex.py classes <bundle> --top 30 --json <classes.json>  # every law of the bundle classed
    python3 tools/start_table.py <bundle> --measure all                   # each start of the blind draw, size by size

Where the fleet's time went and what the focus mapped are read from the bundle's `tables/chains.ndjson.gz` (each
chain's `seconds` and its seed's `recorded_utc`, summed by seed and campaign) and `focus.json` (`done`: each law it
mapped, its kind, began and ended); the numbers below were read so at 1007.

## What it read

**The criterion.** P1 holds: 2,346 of 4,742 blind laws at zero temperature, 49.5% (the band 47% to 54%). P2 holds:
93.0% to 94.2% of sizes certified at 64 to 4,096, against 187's 73.7% to 87.3%. P3 holds: 66.0% to 79.1% at 64 to
1,024 (the bars 46.4% to 49.4%). P4 holds: 525,448 of 525,448 chain rows carry their seed's end, verdict, rule and
time. P5 holds: no law live whose last buy made no work. P6 is not yet: 998 classes no law of its own (1002 classes
them from their readings, below). **P7 fails, and the fleet never stalled**: 422 runs queued and none running at
05:59:32Z is the bundle's own pause (its reports are made on a quiet fleet, resumed at 06:00:14Z). The seeds' end
times say it (`seeds ending`, since 1007): 65,726 seeds ended from 12:37:43Z to 06:02:27Z, the longest stretch with
none 2.0 minutes (05:58:55Z to 06:00:57Z, the pause), none of five minutes or more; at 15:53 the same, 1.3 minutes.
P7's words stand, as every committed criterion's do; 190's P7 reads the hour before the bundle from its runs.

**Where the fleet's time went** (engine hours, each chain's seconds summed; 89.7 in all):

| campaign | what | seeds | engine hours | share |
|---|---|---|---|---|
| 1 to 4 | the blind draw | 47,202 | 39.4 | 44% |
| 5 | the neighbourhoods of the law in focus (N) | 17,768 | 45.6 | 51% |
| 9 | the push to the N limit (P) | 151 | 2.6 | 3% |
| 7, 6, 8 | the controls, more seeds (S), the zones' edges (E) | 605 | 2.2 | 2% |

The focus mapped 16 laws, **14 of them frozen** (a graph that does not move from its start), into 14 of its 15
regions: 41.3 of campaign 5's 45.6 hours were spent while it mapped a frozen law, 12.2 on one alone
(S189-C3-G1213, 14:57 to 16:38 on the 7th). In the hours it held the fleet the blind draw nearly stopped (15:00:
8.1 of 8.2 hours; 02:00: 6.0 of 6.5). Since 1004 a frozen law is parked, its terms switched off before any ring:
190, on 1006, should not spend these hours, and its P8 (no frozen law mapped) and P9 (a mapped law carries its
knockouts) judge it.

**The blind draw** went from 1,257 laws at 15:53 to 4,742 (47% of its 10,000), its seeds 16,882 at 64, 13,062 at
256, 12,319 at 1,024, 3,934 at 4,096, 813 at 16,384 and 192 at 65,536. A chain's median seconds at 65,536 run from
0.9 (empty) to 4.6 (bcc), its 90th percentile from 31 to 47 s; a seed's median memory is 60 MiB at 64, 150 MiB at
16,384 and 448 MiB at 65,536 (`tools/start_table.py`).

**What the laws do.** 866 laws score above zero (`finds.json`), 814 of them campaign 5's. 780 score on a frozen
chain and 75 on a lattice they kept: the dimension read (2 to 4) is the start's, not one they grew; 864 of 866
"remember" their start. **Seven laws grow anything from empty or random, all of them lines** (d 1.0 to 1.3), in
campaigns 8 and 9, settled at 65,536 (35 pushes settled there by the ceiling rule). Two laws hold fcc and melt every
other lattice, and make nothing from empty or random. No law of 189 grows a graph of 2, 3 or 4 dimensions from
nothing.

**Classes** (`tools/dex.py classes <bundle>`): 835 laws read at 4,096 and 16,384 in 27 classes, against 140 in 7 at
15:53. **Every law classed at 15:53 has the same words now**: a class holds as the data grows. The three largest
(194, 192 and 187 laws) leave every start empty or dark but one lattice, which they keep (bcc in one, triangular in
two). 14 classes (92 laws) turn a lattice into another structure or leave it unsettled: in five (70 laws) only the
fcc start, in nine (22 laws: 8, 6, 2 and six alone) several lattices at once. Those nine are the ones to read first.
**The numbers moved**: the 68 laws of C1 at
15:53 are C4 now, the 49 of C4 are C1, and so for every class. A bundle carries no names register, so a reading of it
numbers its classes in the order it meets them. The dexes do the same: 998 classed nothing, so its dex carries an
empty class register (`kept_names.class_numbers` is `{}`), and dex 189 of 05:41:57Z read by `tools/dex.py classes`
gives 812 laws in 26 classes under the bundle's numbers of 06:00 (C4 the 194 that keep bcc), the dex of 15:58:19Z
the 15:53 bundle's (C1 the 69 that keep it). Since 1002 a folder keeps its class numbers from one dex to the next
(`names.save` after each dex is written; `tests/unit/test_a_law_is_named_by_its_class_and_its_hash.py`), so 190's own
dexes should agree with each other: the first two of them say whether they do.

## What it says to do

1. **A class keeps its number wherever it is read.** A reading of a bundle takes its numbers from the bundle's own
   class tables or the register it carries, and a reading with no register (189's, 998's and before) numbers its
   classes by when each was first known, so the same class is the same C in every reading of one folder. First in
   1008 (`docs/agent/past/PLAN_1007.md`): the dex as register stands on it.
2. **Read the fleet from its runs, never at a bundle's instant**: the bundle pauses the fleet for its reports. 1005
   reads the hour before from the runs table (whole minutes since 1006); a bundle without one, as 998's, is read from
   its seeds' end times (1007).
3. **Watch 190 for the hours 189 spent on frozen laws**: its first bundle read by `tools/study_190_reading.py` (P8,
   P9, P7 from the runs) and `tools/start_table.py`; on Home, the fleet's last hour.
4. **The score credits a start kept**: 855 of 866 finds score on a frozen chain or a kept lattice. Whether a find
   should need growth from empty or random is the operator's to decide (a score changes on their word alone); the
   class words already tell a start kept from a structure grown.
5. **Read first, in a dex of 189**: the nine classes that turn several lattices into another structure, the seven
   laws that make lines from nothing, and the two that hold fcc alone.
6. **A file sent in the chat is checked before it is read**: its first bytes (`28 b5 2f fd` for a zstd archive), then
   its members; a file that arrived as text is asked for again, wrapped in an archive of its own if the upload asks
   for an encoding (the dex of 189 came whole so; the same exporter's dex of 15:58:19Z, with the same header, had not
   been asked about).
