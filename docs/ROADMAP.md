# GSD roadmap

What is open, in order; how builds are paced; and the constraints every build keeps. What the data settled is
`docs/RESEARCH_METHOD.md`; the operator's standing decisions are `docs/HISTORY.md`, "The operator's standing decisions".

## The thread

**A complete list of what these laws do, and what says it early**: "to optimally classify/index/identify all the observed behavior and to see if we can find
anything reliable to help predict higher N behavior faster/earlier ... or instead simply arrive at a complete description/list of all observed behavior" (the
operator, 2026-12-16 10:36). Three steps:

1. **The dex made right**: every law of it read at every size from every start, on runs long enough (194, read at 1099; then 195, on 1107), and only the laws
   a probe reads kept in it (1104). From 1107 every chain also says what its moves did to the start it was given.
2. **The same landscape with something new in it, compared by itself** (2026-12-17 11:16: "We can see whether or not anything changed in the landscape at all"): a
   directed graph with a complex number on every edge; the curvature term, kept out of the draw since 2026-11-15, they asked about again on 2026-12-15. Since 2026-12-20 they are of two minds about directed graphs ("Questions for the operator").
3. **The paper from the dex**: its claims, their readers and what each lacks are `docs/paper/SKELETON.md` (1089).

November's plan for the paper (three studies A, B and C, A a blind draw of 100,000 laws) was not taken back, and has no date: the dex goes first since 2026-12-12, and 193's
10,000 laws are the newest full draw. It stands whole, with its rules for A, in `docs/agent/past/ROADMAP_BEFORE_1098.md`, "The thread".

## Questions for the operator

Only what nobody but the operator can say, in plain words; a question leaves when it is answered, the answer going to `docs/HISTORY.md`, "The operator's
standing decisions". **Before a question is asked** it is looked up there, in `docs/agent/HANDOFF.md`, "Settled", and in the last design that met it (1097 asked
one settled since 170). Those asked before 1098, with their defaults, which stand: `docs/agent/past/ROADMAP_BEFORE_1098.md`.

* **Does a law parked because it made no work count as ended in 195's reader?** (asked at 1120.) Law 679b013f2996 was parked at 64, its seeds
  there all run and nothing in flight, its last decision a hold; the readers count a law as ended only by a decision to stop or finish it, so 195
  reads "1 still going" and is never judged. Advised: yes (a law ends where its decision stopped or finished it or its state is terminal): every
  bar then holds, and the reading is committed with the landscape against dex 194. The readers are held by the science freeze, so it is their word.
* **Which group comes after 195** (asked at 1112)? The pictures come first, on their word of 14:41; after them, advised: the fewest edges a
  space needs (known answers, no study), then the paper.
* **Directed graphs: keep, park, or drop?** They had them next after 195 (2026-12-17 11:16, "thats for later" at 13:10) and are now of two
  minds (2026-12-20 12:54: "im having conflicting thoughts about doing directed graphs afterwards"). Advised: park them behind the
  pictures and the known answers of sparse spaces, which are cheaper and say more about the laws already in the dex. Default: parked,
  not dropped.
* **The parked ideas** (group F below): close each with its reason, or keep it parked. Default: kept parked.
* **Is a small test of the trap from empty wanted?** (asked 2026-12-16 09:11, no answer yet.) The square lattice is the lowest energy of law P1 and no run from
  empty reaches it. Running the same law at several temperatures that trade places (tempering) is the standard remedy; a script on P1 alone, a few hours
  here, would say whether what the studies call "nothing grows" is the laws or the way they are run. Advised: yes.
* **A new, longer passphrase** in one file above the studies' folders. Advised: yes, soon. Default: the one in force stays.
* **Does the score credit a start a law only kept?** It does (855 of 866 of 189's finds). Default: as it is; a score changes on their word alone. Nothing of 194 or 195 rests on it.
* **Does the score's dimension take the walk dimension in its median?** It does (`law_score._d_at`), where the words take the space probes alone (the outside review of
  2026-12-18). Default: as it is; a score changes on their word alone.

## Planned builds, in order

1099 to 1106 were made in one run on the operator's word (2026-12-19 01:15); 1107 and 1108 on their word of 14:23 that day; 1109 on the
roadmap of 19:42, agreed at 20:14; 1110 and 1111 on their word of 2026-12-20 00:23. **1112 is the handover build** (12:54: "make 1112 and
also make it the handover build because it seems like until all dex results are in, there isnt much left to do, so might as well focus
on doing a clean proper handover at the same time"): it records why seeds wait while slots stand free, and puts the roadmap in groups.
1113, on their word of 14:41, plans the film of a run; 1114 (15:49) makes its standard procedural; 1115 (16:40) makes it a tool of the tree and hands over.
1116 to 1119 on their word of 21:45 ("agree with all recommendations, start building please"): the fix of the free slots first, then the films, one made
at a time, each build delivered as its archive and a pull request; 1120 (11:30) gave them a slot when the mode had nothing, 1121 (13:13) set the
law page right.
No gate and no skip rule on the dex in any of them (2026-12-19 00:57). The order inside group A is set; which group comes next waits for
their word ("Questions for the operator").

**A. Finishing study 195**, before anything else:

1. **195's final reading**: once every member is read at 65,536 or has ended, T1 to T8 judged on the criterion committed at 1107, and nothing
   else (`tools/study_195_reading.py`); the landscape against dex 194 (`tools/landscape.py`, the compare page). Read at 1120 on the bundle of
   2026-12-21 11:26: every member ended; with a law parked for making no work counted as ended every bar holds; on their word (below).
2. **The claims that stop while seeds wait**: named by 195's bundle of 2026-12-20 20:49 (the dex's open size barred every claim above it
   while one law ran late seeds below it) and mended at **1116** (the open size leads, never bars). What is left: the next bundle after 1116
   is applied should show no stretch of free slots but the restarts (`tools/fleet_reading.py`, "every claimable seed above the size the dex
   was open to").
3. **The readers 1110 did not hold**, each in shadow, judging nothing (the build map of 2026-12-19, decisions 3 to 5): each seed's own word
   from its own probe values; the words read with each start's moves and ending, as the folder reads them; the law page pooling a run's
   seeds with the dex's; each table at its own grain with one joined view.

**B. Pictures**, next while 195 runs (the operator, 2026-12-20 14:41: "for now lets bolt on this last additional thing to this project"):
the film of a run from its first move to its last, made by running the seed again, no graph stored
(`docs/roadmap/pictures/the_film_of_a_run.md`). **1115** the film made by a tool, refused where its end is not its record's (built); **1117** the film
as queued work, one made at a time beside the study's work (built); **1118** a button beside each start's "+" on the law page (built); **1119** the films on the home
page's "Now researching" (built); **1121** each film a download kept in the folder's `video/`, a made film's button asking whether to download it or
make one of another seed (built). Then all eight starts side by side, and the largest N the host allows (a compiled layout: today's
holds N by N arrays, 34 GB each at 65,536).

**C. Science after 195**, each a build or a study of its own:

- **The fewest edges a space needs** (12:54): known answers of sparse lattices, a curve of the least mean degree each dimension is read at by
  size (`docs/roadmap/science/the_fewest_edges_a_space_needs.md`). No study.
- **The first laws read again** (12:54 and 13:09): E4D1's saved graphs read by the four probes, its graph half run as a GSD law
  (`docs/roadmap/science/the_first_laws_read_again.md`); waits for E4D1's driver and engine or its data folder.
- **The trap from empty**: a tempering test on P1 (asked 2026-12-16).
- **Directed graphs with a complex number on every edge** (2026-12-17 11:16): known answers for the probes on directed graphs first, the
  spectral dimension among them; then the eight starts; then the term, off at zero with the same random numbers drawn in the same order,
  so that the landscape before and after is compared by itself (1096). Proposed at 1112 to park behind B and the known answers of
  sparse spaces; their word decides (above).
- **The curvature term** back in the draw (kept out since 2026-11-15, asked about again on 2026-12-15).

**D. The paper**: the skeleton's figures drawn in the tree (`docs/paper/SKELETON.md`), then its claims as prose, from 195's final dex.

**E. Upkeep**, none under a running study where it changes what a fleet runs:

- **Waits still without a bar or a time** (2026-12-16 20:08): the folder's start in the terminal with its calibration and the reading of a dex
  in `import/`; a study bundle being made; a page that takes longer than four seconds to load.
- **The host's hours around a run** (measured at 1087, `docs/roadmap/cleaning/the_cleaning_road.md`): at N=64 and 256 a job spends more of its
  time around its chains than in them, 5% of all core hours.
- **A consolidation build**: the notes of 823 to 1112 (290 files) folded into `docs/HISTORY.md`'s eras ("Build cadence" below), on their word.

**F. Parked**, each with its file in `docs/roadmap/`, to be closed with its reason or kept, on their word: the far road (the open network, a
shared mapping effort, every folder its own seed); the C and assembly engines and a lean Rust engine; a release path for pages; the healing
board and laws designed for healing (no keeper or central law mended a damaged lattice, 924 to 945); the quantum walk beside a reading;
whether the probes see eight dimensions; the square lattice's hysteresis; the random start across sizes; the gates to tune, a lattice called
before it runs and a law stopped empty (the dex runs gated nowhere, 2026-12-19 00:57); the cleaning road.

Taken out on 2026-12-19: the web upload of a dex or a study bundle (20:56; the import folder is the one way in, 1109); the end graphs of the build map's decision 6 (no end graph is stored, 2026-11-11) and a seed list in 195's design
(195 had started; its bundle shows which seeds each member ran).

What every build from 885 made: its own notes; as one list, `docs/agent/past/ROADMAP_MADE.md` (885 to 960) and `docs/agent/past/ROADMAP_BEFORE_1098.md` (961 to 1097).

### What still carries the past

The cleanup the operator asked for (2026-11-18 16:43: "ALL old data we want GONE"; 2026-11-20 03:09: "all references
to studies/data older than 169 out") ended at 829. What carries the past now is this history, the build notes, the
archive pointers (`docs/agent/NEXT_BUILD.md`, "Known blockers") and these rows, each for a build that may touch code:

| Area | What it keeps alive | Where | What to do |
| --- | --- | --- | --- |
| The ring method (886 to 889) | rings at radii, boundary lines halved, the settings on the Dex page's "focus's settings" | `operations/focus.py` (`neighbours`, `_add`, the stages after `NEIGHBOURHOOD`), `study_map.py` | Reached when a law is taken by its score, not by the zone rule: a folder with no dex, or a law the blind draw found once the zones run out; since 913 it takes no law the dex's zones hold (parked, searched or passed over). Keep until the zone rule takes every law; then remove with its settings |
| The focus's three campaigns | N holds a zone's central law only (910), S the lattice control only (911), D nothing since the depth worker's own law was retired (893) | `focus.campaigns_for`, `depth_next` | Made at every study's start. When the ring method goes, the search's campaign and the N-push's are enough |
| A claim's size and a timing's machine (908) | written into every dex, read by nothing since 909 | `operations/dex_claims.py`, `operations/hosts.py` | Kept as the dex's record: read again when scores are reproduced and when a seed is priced across machines ("Next, in order", items 4 and 5) |
| Three judges of a step | the condition of the eight starts decides (913, `conditions.alike`); the curves (`likeness.alike`, `curves`) and the fingerprint (`light`) are kept beside | `operations/zone_search.py` | The two beside go once study 182's P4 and P5 hold; the curves stay the judge where no condition is read |
| Lines on how the chain moves | switched off in the plan (913, `search.kinetic_lines`); the path, the 50% checks at rest and the knockouts of locality and swap are kept | `zone_search.lines_for`, `_dynamics_off`, `KINETIC` | Removed once a study at rest has run without them and nothing asked for them back |
| Calibration remnants | `noise_floors_analysis-4.0.0.json` (used for every table since 4.0.0, and through the control-family match a deep decision's lane) | `research/noise_floors.py`, `graph_scale_dynamics/resources/readings/` | The frozen floors stay until the floors are each law's own errors (asked with 805: the installed table's own d_V floor is 4e-16). Kept, read at 802: `calibration/baselines/276-certified.json`, the cost check's reference (`tools/baseline.py`), and `probe_windows.json`, current (measured again at 805, unmoved). |

**Searches that find the rest:** `gesd` (none left in the code or the readings since 829), `RETIRED`, `LEGACY`, `ACCEPTED_`,
`OLD_`, constants named `*_FROM = 6..` or `7..`, `before 7` and `since 7` in code and tests, `study_16`, `studies 16`,
`159`, and the build numbers inside test names and fixture names. **Not ours, so it stays**: the code that measures known
answers, which is run again rather than deleted.

Whichever build a bundle of the operator's reaches reads it first. **A pilot's bundle** is read against its design's
criterion with the readers `docs/OPERATIONS.md`, "The pilots", names; its reading opens that build's notes and goes
nowhere else, and the folder is then theirs to delete.

### The pilots beside the builds

Studies 169 to 172 are the pilots; none before 169 is kept (the operator, 2026-11-18 16:45: no pilot on probes
about to change; 2026-11-20 14:20: "this is our baseline"). **The rules** (2026-11-13 19:58): a
pilot's folder stays on the build that started it and is deleted once read; what it is read for is committed before it
runs and no law of it is a finding; no build waits for a pilot or is made for one beyond a design file, and a
difference nobody declared is fixed first in the next build; a run answers something a coming build needs. Their part
a build: a new folder, one command, one bundle. Since 806 no clock ends a seed, so a study run twice gives the same
bundle on any machine. Each build's notes say in their first line whether it may be started for a pilot.


## The tree of ideas

Every idea or feature not yet in the code has a file of its own in `docs/roadmap/` (since 1050; how the tree works:
`docs/roadmap/README.md`): the measurement register, healing, the readings along a run and the graph archive in
`docs/roadmap/measurements/`, the instrument, the dashboard, the fleet, the science, the cleaning road and the far road
each in its folder, and from 1112 the pictures. This page keeps what a build being released owns: the thread, the operator's questions, the
planned builds, the standing constraints and the cadence.

## Standing constraints

Not to be re-litigated; a build that breaks one says why in its notes. The operator's own are `docs/HISTORY.md`,
"The operator's standing decisions"; these are the engineering rules every build keeps.

**Code and release**

* **A tree is self-contained**: what a new study starts from is in the archive
  (`tests/unit/test_a_tree_reads_nothing_outside_itself.py`).
* **A folder's scratch outlives a restart, and a superseded folder's does not.**
* **Nothing is kept in RAM without a ceiling and a place to overflow** (the scratch is half the host's RAM, moved to
  disk past 60%). A write that can fail belongs inside the `try` that gives the work back.
* **The Rust engine is the default, in the lane too.** `GSD_ENGINE=python` skips its cases only when set on purpose.
* **Only `tools/package_release.py` produces an archive.** If the gate will not run, fix what stops it.
* **No Python file over 100 KB and no function over ~400 lines.** The offenders are an allowlist that forbids silent
  growth: a build that grows one raises its bound and says why.
* **Every archive that leaves this machine bumps the build number**, its notes ending in `## Verification` with the
  token `GATE_RESULT`, which the release tool replaces with the full-lane line.
* **A projection between a producer and a report carries new fields by default** and names what it drops.
* **A concept that can grow is imported, never retyped**; a set of names is derived from its enum.
* **Every periodic interval is whole ticks of `domain/cadence.py`** (`tests/contract/test_one_tick.py`).

**Contracts and campaigns**

* **A recorded contract does not change without a reader for the old one** while a live database holds it.
* **A change a live campaign cannot satisfy is a bug in the build.** Silence never selects the dangerous configuration.
* **`schema.sql` has no in-place upgrade**: an edit strands every live database; prefer an existing table.
* **Depth is earned, and the operator sets how strictly.** Held laws are released only into an empty simulation queue.
* **Limits are population definitions, not tuning knobs.**

**Measurement and selection**

* **Three seeds a rung is a floor.**
* **Frozen and fingerprinted sources change deliberately**, re-anchored with evidence that no measured output moved.
* **The score is triage**: only rungs above the connectivity floor, and a usable top rung inside the tolerance.
* **A stop rule is not adopted until its loss is measured on the audit sample**, judged on what its predicate reads.

**Evidence, reports and tests**

* **A field is read from where it is written**; a report field is only as real as the SELECT that fills it.
* **A report that examined nothing must not look like one that found nothing.**
* **A measurement is not shipped until something has read it end to end on real data.**
* **Every dashboard render function ships with a smoke case that runs it with real rows**; a repository method with
  a case against a live database.
* **A guard protects the thing, not the thing next to it**, and a refusal names a recovery that exists.
* **A collector** runs from the project root with no required arguments, never writes to the database, records its
  failures inside its zip, samples on the four-second tick and prints the zip's path last.
* **Two environments only**: the research host and the agent sandbox (`docs/agent/TARGET_ENVIRONMENT.md`).

## Build cadence

Feature and fix builds change what the fleet does or shows. Consolidation builds change no behaviour: they fold the
notes of every build but the ten before them into a few lines of `docs/HISTORY.md`'s eras and keep their own notes
and those ten in `docs/build_notes/` (the operator, 2026-11-19 22:05; each build's notes stay in its own archive);
rewrite every standing document to say what is true now; check the documents against each other and the code; and
prune this roadmap. A feature or fix found on the way is recorded here.

Consolidation builds: when one is felt to be needed, on no schedule (the operator, 2026-11-24 10:22): when the notes
pile up or the standing documents drift, never in the middle of a fix a live folder waits for; the operator can call
one or skip one. A consolidation changes no behaviour and says so in its notes' Type line. At 1098 the notes of 823 to 1098 are all still in the tree
(276 files, 1.6 MB): folding them is the next one's work.

`tests/unit/test_build_cadence.py` reads the line above, holds that no line plans the next one, and holds a
consolidation to changing no behaviour.
