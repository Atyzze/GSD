# GSD roadmap

What is open, in order; how builds are paced; and the constraints every build keeps. What the data settled is
`docs/RESEARCH_METHOD.md`; the operator's standing decisions are `docs/HISTORY.md`, "The operator's standing decisions".

## The thread

**A complete list of what these laws do, and what says it early**: "to optimally classify/index/identify all the observed behavior and to see if we can find
anything reliable to help predict higher N behavior faster/earlier ... or instead simply arrive at a complete description/list of all observed behavior" (the
operator, 2026-12-16 10:36). Three steps:

1. **The dex made right**: every law of it read at every size from every start, on runs long enough (194, read at 1099; then 195, on 1107), and only the laws
   a probe reads kept in it (1104). From 1107 every chain also says what its moves did to the start it was given.
2. **The same landscape with something new in it, compared by itself** (2026-12-17 11:16: "We can see whether or not anything changed in the landscape at all"): the
   curvature term, then one more; directed graphs last of all (2026-12-22 00:44).
3. **The paper from the dex**: its claims, their readers and what each lacks are `docs/paper/SKELETON.md` (1089).

November's plan for the paper (three studies A, B and C, A a blind draw of 100,000 laws) was not taken back, and has no date: the dex goes first since 2026-12-12, and 193's
10,000 laws are the newest full draw. It stands whole, with its rules for A, in `docs/agent/past/ROADMAP_BEFORE_1098.md`, "The thread".

## Questions for the operator

Only what nobody but the operator can say, in plain words; a question leaves when it is answered, the answer going to `docs/HISTORY.md`, "The operator's
standing decisions". **Before a question is asked** it is looked up there, in `docs/agent/HANDOFF.md`, "Settled", and in the last design that met it (1097 asked
one settled since 170). Those asked before 1098, with their defaults, which stand: `docs/agent/past/ROADMAP_BEFORE_1098.md`.

* **The parked ideas** (group F below): close each with its reason, or keep it parked. Default: kept parked.
* **Is a small test of the trap from empty wanted?** (asked 2026-12-16 09:11, no answer yet.) The square lattice is the lowest energy of law P1 and no run from
  empty reaches it. Running the same law at several temperatures that trade places (tempering) is the standard remedy; a script on P1 alone, a few hours
  here, would say whether what the studies call "nothing grows" is the laws or the way they are run. Advised: yes.
* **A new, longer passphrase** in one file above the studies' folders. Advised: yes, soon. Default: the one in force stays.
* **Does the score credit a start a law only kept?** It does (855 of 866 of 189's finds). Default: as it is; a score changes on their word alone. Nothing of 194 or 195 rests on it.
* **Does the score's dimension take the walk dimension in its median?** It does (`law_score._d_at`), where the words take the space probes alone (the outside review of
  2026-12-18). Default: as it is; a score changes on their word alone.

## Planned builds, in order

**The ten builds 1122 to 1131 are made** (`docs/agent/past/ROADMAP_MADE.md`, its last section). Half of each build's effort went to folding, and goes on doing so
(`docs/roadmap/cleaning/the_running_list.md`); schemas and names may break; accuracy never gives.

**Now, 1133 to 1142**, approved on 2026-12-22 at 13:39 (`docs/HISTORY.md`). A bundle the operator sends is read first by whichever build is open; half of each goes to folding.

| build | what | done when |
|---|---|---|
| 1133 | the Dex page opens on how far the check is; the dex to 4,096 unless a larger size is pressed; headers sort; "hit d32 cap" for "full" | made |
| 1134 | Home opens on Workers, whatever they run; C0 for what is not classed; the law page says what a class lacks and once why a law scores, and "hit d32 cap"; campaigns named by their work | made |
| 1135 | every start gets its sizes to 4,096, a run goes on until it rests or its budget ends, one that ends its budget moving has that word; one press gives every start of a size a seed or a film; study 197, 196's laws again | made |
| 1136 | every archive a zip, read and written in one place; an older `.tar.zst` reads where the host has zstd, and `tools/to_zip.py` makes it a zip; `tools/apply_build.py` puts a build in a folder | made |
| 1137 | the dex made small: each run once, the archive as check numbers, every table by its parts; notes on the 220 outliers, a place for a law kept as one line; a law at the cap archived only where a trial says it runs away: ten come back; dex 195 is 16.9 MB of 34.8 | made |
| 1138 | **how far a law can go in every parameter**: each weight's edges worked out from single moves and written as inequalities of the weights, for all 822 laws at zero temperature; every parameter also run, by the fleet itself where a study asks; on every class's and law's page | made |
| 1139 | study 198: 197's rules, **every law with a class swept in every parameter by the fleet**, the centre of every class first, and **the 13 laws that lock lattices no law of the dex does**, put in by the program; the complexity limit stays 7; its criterion W1 to W7 and its reader | made |
| 1140 | **a law's end told before it runs, in shadow**: what is locked for certain, the rest from the nine classed laws nearest to it on paper: 82% of dex 195's starts right from laws of other terms, 46% by the commonest words; **the terms that make each class and each end, and the ones never seen to**; the gate goes on after a restart whatever its cut | made |
| 1141 | **the classes as regions of the weights** at zero temperature, by formulas alone: 22 regions hold the 543 laws of dex 195 read from all eight starts, and in each the commonest class has two laws in three; a bundle of 197 or 198 is read first by whichever build is open when it comes | made |
| 1142 | **one run of a sweep answers for the weights beside its own**: at zero temperature a run says between which values of each weight it would be the same to the bit, so those are not run and an edge is closed in by proof; every law as drawn on five seeds. The stored "full" and "kept" keep their names while 198 runs | made |
| 1143 | **what stood open on 2026-12-23, in one build** (the operator, 19:11): films to their chain's end, laws written by hand, the second sampler, the knots | made |
| 1144 | **no budget** (the operator, 2026-12-23 19:46 and 20:00): a chain ends by what is observed of it alone (its energy, edges, degrees, pieces, largest piece, junctions and the share of its moves taken), and study 199 asks for it; a run that a budget cut goes on in rounds, and the dex takes the longer run | made |
| 1145 | **where 198's hours went** (the operator, 2026-12-24 02:02): a stop is quick and leaves nothing in RAM; no run is stopped for one that cannot start; the dex's next size before the blind draw; long chains take their share and no more; a told time counts the seeds that still run. **one run a seed, and study 200** (the operator, 2026-12-24 02:44): a run ends where its graph has settled and the probes read that graph; a video adds no sweep; every start is drawn; the law's page has one control panel. **What went round in 199's videos** (03:27): a video steps aside only for a seed that can start, goes on where it was, can be cancelled; the dex's even laws get theirs by themselves (03:32, 03:43); a log keeps its time and stands in `export/`. **The random source** named in every record and swapped by a design, and **the base assembly engine for every term** (02:02) | made |
| 1146 | **the quiet phase, and study 201** (the operator, 2026-12-23 20:15, 2026-12-24 07:45): an engine that makes no refused move, swaps included, on a random source of its own; a run goes over to it and back as its graph asks, to N=1,024; none ends for standing still above the lowest energy of its law. **What 200's first morning showed**: a file taken out of `import/` stops its runs; videos go slower where the graph changes most and settle at their end; a press takes the waiting seed; laws written by hand are saved, uploaded, found, and join the dex where they end as no other does | made |
| 1147 | **long runs share the workers as they were meant to** (201's log of 2026-12-24 16:28), and **the small things** (the operator, 15:45, 16:17): the pages' buttons, names and videos, a law's own address, the log made by itself; a quiet change three times cheaper at N=1,024; the readers of closed sheets and of runs that go round, asked by nothing yet | made |

**The next eight, 1148 to 1155: the laws that fold sheets, and the operator's hand on every run**, asked for on 2026-12-24 at 17:49 ("can we start planning the next coming 8 builds please?"), from what they wrote at 15:45, 16:17, 17:09, 17:42, 17:49 and 18:07. Five builders work side by side and one merges (`docs/agent/briefs/SIDE_BY_SIDE.md`);
a part that is ready goes in first, so the numbers may trade places. No dex and no blind draw is run beside it.

| build | what | made by | done when |
|---|---|---|---|
| 1148 | **study 202, `a283415b` alone**: `import/` holds that law's file and nothing else (the JSON its page saves is read), no blind draw, every start, many seeds, N=64 and 256; each end named from its links. The lowest energy of `ad81c988` told to the program | study 202 | **made** (`docs/build_notes/BUILD1148_NOTES.md`); its start is the operator's |
| 1149 | **the engine for sheets, switched on** (planned as 1152; its part was ready first): N=64 and 256 on 512-bit registers, the quiet engine's runs to the bit, compared again at the start of every run | the engine | **made** (`docs/build_notes/BUILD1149_NOTES.md`) |
| 1151 | **the operator's work first**, the newest first, the rest saved and gone on with later; one run paused, gone on with or ended by hand; **`blob.zip`**, every unfinished run, at each stop and pause, read in by the next folder | the operator's work | **made** (176, 181; `docs/build_notes/BUILD1151_NOTES.md`): a stopped fleet's blob in an empty folder ends every run as if it had not been stopped |
| 1150 | **the dex maps a law by itself, study 203** (the operator, 2026-12-24 22:22; the first part of what was planned as 1154): what its seeds do, each parameter moved until that is lost, the fastest law between those edges | who merges | **made** (`docs/build_notes/BUILD1150_NOTES.md`); its start is the operator's |
| 1150 | **the videos in a box of their own** on a law's page, between class and controls, every one in `video/`, "generate for all seeds" that makes none again; by itself only for a class's central law, once confirmed | the pictures | **made** (180); pressed twice it asks for nothing the second time |
| 1150 | **a window into a run**: its graph and curves so far, how far above the lowest energy, a video so far with the sweep in its name, pause, go on, end | the pictures | **made** (182, and 185: the sweep under a video's plot); a video so far ends on the saved graph, link for link |
| 1153 | **the race, and fewer changes for the same ends**: engines and ways side by side on the same seeds, to their ends, in the log; back and forth worked out in one, a move that turns a link, copies at several temperatures | fewer changes | two races read (1151, 179): for `a283415b` nothing beats the sheet engine; for `ad81c988` turned links and traded temperatures together do, 3.8 times |
| 1154 | **the map, study 203**: on the fastest of them, every ingredient of `a283415b` and `ad81c988` moved until the sheet is lost; **a real torus or not**, told from the links with its Betti numbers, read and never steered by (on a law's page since 1153) | who merges | every edge with its error, on seeds enough |
| 1152 | **larger: study 204** (the first part of what was planned as 1155): an engine that draws its moves, and `a283415b` at six temperatures to N=4,096 | the engine's session and who merges | **made** (186; `docs/build_notes/BUILD1152_NOTES.md`); its start is the operator's |
| 1155 | **larger, and the stream**: whether a sheet from nothing holds at 256 and 1,024, read by the four probes; the log and the dex as rows added when they are final; a sheet law classed by itself | all | shares of seeds by size; nothing is made on a press any more |

**What the sizes rest on** (a sandbox core, 2026-12-24, two seeds a law, no finding): a change costs 1.3 ms at N=64. `a283415b` came to its closed sheet in 3,761 changes on one seed; 80% to 99% of its changes are swaps, where `ad81c988` makes 98% additions and deletions. A quarter to a half of all changes go straight back to the graph before the last, and only 29% to 64% of
the graphs passed are new. All 4,096 counts of common neighbours at N=64 take 0.4 microseconds with 512-bit registers. So the price of a change is the largest thing to win, going back and forth is worth two to three times, and what better moves and temperatures give is not known until they are raced.

| later | what | done when |
|---|---|---|
| after | the quiet phase past N=1,024; a run that goes round ended with proof; a class read at the largest size where all starts have settled | a change at N=4,096 under 50 ms, or a plain no |

**What 1144 and 1145 leave open.** A chain that ran under the old rule and was called at rest too early is found only by running it again, as 200 does with the dex; nothing marks such a reading in an older folder. In a dex campaign of 199 the decision
engine still buys a cut seed one long run by itself (`longer_chain`) and parks the law where that run is cut too; under `limits.one_run` no run is cut, so it does not arise. A law's larger sizes wait for its smaller ones (`SMALLER_SIZES_ENDED`), so a law with one start that takes days
stands at that size: look in the first log of 200 at how many laws wait so, and for how long. Philox has made short runs only, each the reference's to the bit: a study that asks for it wants the 14 known laws of the Boltzmann check on it first. 198's W3 asked for a lock at every
size where the 13 laws were made to lock at N=4,096 (`lattice_locks.AT_N`): the next criterion asks for it where `frozen_paper.untouched` says it holds.

**The dashboard's passphrase login** (2026-12-23 19:30: a press answered "refused: not found"): on 1146 all six addresses the pages press take the passphrase, so it could not be shown again; a refusal now names the address it was asked at. Ask for that line if it comes back.

**Then step 1 of the operator's order**, with these already known not to work or not to be worth it: a rule that ends a run on its own looks alone (528 wrong of 6,368 on 195); any rule tried at a finite
temperature; capping a run at two to four times its told length (it spares 1 to 3 of 422 core hours). What is open: an ETA that states its range and keeps it; a forecast by class once a class has laws
enough; the length of a start that goes on moving, which is where the hours are (229 of 280 certified core hours at 65,536 in 195).

**One switch waits on their word**, in a design's `limits`: `runs_end_as_told` (1130; 196's Q2 rules it out there). `proved_starts_run_short` (1128) is on in 197.

**Whether the terms decide the ending**, asked on 2026-12-22 at 20:03 and read the same evening on the 822 laws of dex 195 at zero temperature, each ending as the study of dex 195 worded it. The balance of the
couplings decides, more than which terms there are. Write a node's energy as a function of its degree alone (the terms of `degree_screen.node_terms`); where it is least at degree 0 the law empties, at 1 it
ends in pieces, at 2 in strings, at 3 or more in a web. With nothing fitted that is right for 78% (76 of the 81 laws made of degree terms alone); the commonest word is right for 42%, which terms and with
what sign for 52%, and a forest on everything for 79%, each on sets of terms it had not seen. Where it fails: laws least at 0 that a reward for triangles or squares holds together (70 of them webs). Never seen
though expected: strings with a negative degree anchor (0 of 66 laws, 6 expected), the cap with a positive cube term (0 of 123, 6 expected). 162 of the 165 laws that lock the triangular lattice alone carry
a penalty on induced squares. The dex holds only laws a probe read, so the blind draw's own rates are 197's to say.
**1140 does it start by start** (`research/ends_told.py`): the nine nearest laws on paper tell 5,026 of 6,105 starts right, each from laws of other terms than its own; 5,401 where laws of its own terms may help. 697 of 697 where it is certain,
2,905 of 3,111 where nine tenths of the nearest say one word. A forest on the same numbers gave two points more on the first form of the test and was left: it can name no law. The 13 late endings are told right at 17 of 19 starts; the
laws that never rest, at 39 of 75. **Which terms make which end** (`classes/links.py`), by sets of terms: the triangular lattice stays under a cost for induced squares (52 of the 57 sets that keep it, 11 by chance); bcc never does under one (0 of 93, 16 by chance),
but where squares are paid for; the random start hits the cap under a cost for unequal neighbours (15 of 22, 4 by chance); a degree anchor that costs all but bars an empty end (2 of 134, 32 by chance).

**What the bold parts rest on** is another session's study of dex 195 (its handover, sent on 2026-12-22 at 16:08; the pack `handover_dex_195.zip` is the operator's and not in the tree). Checked here before
it was taken in: its seven tests pass on this tree, its table of moves counts the same from its own runs (no local moves: 171 of 416 held lattices lost; local moves 95%: 147 gained), and its dex of 250 laws
opens with this reader, no archive mark changed. Its times at 65,536 (about 500,000 sweeps for the two late laws) are drawn out from 128 to 2,048 nodes.

**After 1131, in the operator's order** (2026-12-22 00:44, `docs/HISTORY.md`). Each step begins when the one before it is done; what "done" means here is proposed, theirs to change.
Study 196 is the ground for the first three: "not really studying anything new just yet, just reconfirming the existing code/dex-results basically".

| | step | done when |
|---|---|---|
| 1 | **Time and thermalization told ahead** for every class, start and size: "near perfect etas ready for all classes and observed behavior including perfect thermalization prediction across the rungs and starts" | on laws not used to make it, every ETA's stated range holds as often as it says, and no forecast of a run's length called a run ended that was not; what cannot be told is named with its reason. Where it stands after 1130: a start that cannot move is told with no wrong call; a run's time at 65,536 typically within 1.13 times; its length too short in 0.8%; no range is stated yet |
| 2 | **One last update of the blind draw's gates**: laws "whos behavior is already known & classified, we can then safely skip" | the earliest size and marker at which each known class is told is written down, tested on laws read whole, with no wrong call; a share still runs whole as the check |
| 3 | **The loop until nothing new shows**: detect a new behaviour, map its boundary, time it, class it, find its earliest marker, skip it from then on, by itself | "nothing new shows up anymore even after a week of this self-updating loop": a week of draws with no new class and no unexplained outlier |
| 4 | **The curvature term back in the draw, then one more term**, "just to confirm the mechanics of the dex automatically updating itself" | the loop of step 3 runs dry again with each term, no hand on it |
| 5 | **Targeted sweeps** "to really lock in all the stats/data" | every class's ranges and numbers have the errors asked of them |
| 6 | **The engines against each other**: "iterate through different engines/programming languages and compare their speed/resource usage over re-verifying the entire known dex set of classes to a fixed degree" | the same chains to the bit from each engine (`engine/`, `engines/engine_rs/`, `engines/engine_c/`, `engine_asm/`), with time, memory and energy by class and size in one table that a new engine is added to |
| 7 | **Directed graphs**, and only then | begins with the probes' known answers on directed graphs (below, C) |

**The schemas thought through again**, "somewhere in there": "a near-tabula rasa rethink/migration from the existing schemas to perhaps newer better more fitting to the current functionality ... always just
planned migrations instead". Proposed place: between 2 and 3, before the loop fills a folder for weeks, with a migration that carries a 196 folder over and is tested on its bundle. The list it
starts from: `docs/roadmap/cleaning/the_running_list.md`, "What a run of one start leaves behind" and "Names".

What came before: `docs/agent/past/ROADMAP_MADE.md`, and each build's notes.

**A. Left of study 195**, read and closed at 1124:

1. **The landscape against dex 194**, which is on the host (`tools/landscape.py <dex 194> <dex 195>`, or the compare page).
2. **The claims that stop while seeds wait**: named by 195's bundle of 2026-12-20 20:49 (the dex's open size barred every claim above it
   while one law ran late seeds below it) and mended at **1116** (the open size leads, never bars). What is left: the next bundle after 1116
   is applied should show no stretch of free slots but the restarts (`tools/fleet_reading.py`, "every claimable seed above the size the dex
   was open to").
3. **The readers 1110 did not hold**, each in shadow, judging nothing (the build map of 2026-12-19, decisions 3 to 5): each seed's own word
   from its own probe values; the words read with each start's moves and ending, as the folder reads them; the law page pooling a run's
   seeds with the dex's; each table at its own grain with one joined view.

**B. Pictures**: the film of a run (`docs/roadmap/pictures/the_film_of_a_run.md`), made at 1115 to 1126. Left: all eight starts side by side.

**C. Science after 195**, each a build or a study of its own:

- **The fewest edges a space needs** (12:54): known answers of sparse lattices, a curve of the least mean degree each dimension is read at by
  size (`docs/roadmap/science/the_fewest_edges_a_space_needs.md`). No study.
- **The first laws read again** (12:54 and 13:09): E4D1's saved graphs read by the four probes, its graph half run as a GSD law
  (`docs/roadmap/science/the_first_laws_read_again.md`); waits for E4D1's driver and engine or its data folder.
- **The trap from empty**: a tempering test on P1 (asked 2026-12-16).
- **Directed graphs with a complex number on every edge** (2026-12-17 11:16): known answers for the probes on directed graphs first, the
  spectral dimension among them; then the eight starts; then the term, off at zero with the same random numbers drawn in the same order,
  so that the landscape before and after is compared by itself (1096). Step 7 of the order above, by their word of 2026-12-22.
- **The curvature term** back in the draw (kept out since 2026-11-15, asked about again on 2026-12-15): step 4 of the order above.

**What 1140 to 1142 leave open** (moved here from `docs/agent/NEXT_BUILD.md` at 1147):

**What 1142 leaves open.** A finite temperature: there the random number sets each move's bound, so a run's range is narrow (13% of runs told, against half and more). The temperature, the locality and the share of swaps are still stepped.

**What 1141 leaves open.** The regions where a law should empty by its degrees, or lock nothing and end as a web, hold many classes. What tells those apart is not the lock and not the least degree: look at the cheapest move from each start that can
move (its sign alone puts 466 of the 543 laws right, but in 137 regions, 75 of them of one law), and at how far a start gets before it stops. A region with one class is where a law need not be run at all: `docs/roadmap/science/known_before_it_runs.md`.

**What 1140 leaves open.** The told ends are in shadow (`operations/ends_shadow.py`): look first at "told before, since" on the Dex page of the folder that sends a bundle, on laws of the blind draw, which the test on dex 195 could not show.
If it holds there, the use is the draw: laws told, with nine in ten, to empty from every start need not be drawn ahead of others. A criterion first. Beside it stands the other session's exact way (`research/run_range.py`): one run says for
which laws it stands, to the bit. The two answer different questions: this one says what is likely for any law, that one what is certain for a few.

**D. The paper**: the skeleton's figures drawn in the tree (`docs/paper/SKELETON.md`), then its claims as prose, from 195's final dex.

**E. Upkeep**, none under a running study where it changes what a fleet runs:

- **Waits still without a bar or a time** (2026-12-16 20:08): the folder's start in the terminal with its calibration and the reading of a dex
  in `import/`; a study bundle being made; a page that takes longer than four seconds to load.
- **The host's hours around a run** (measured at 1087, `docs/roadmap/cleaning/the_cleaning_road.md`): 5% of all core hours were spent beside the chains, at N=64 and
  256; since 1123 a start is a job, eight times as many. About halved at 1124; 196's first bundle says what is left.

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
| Calibration remnants | `probe_windows.json` | `calibration/` | Current (measured again at 805, unmoved). The noise floors left with the older score, and the cost baseline with the numbered reports |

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
one or skip one. A consolidation changes no behaviour and says so in its notes' Type line. The last one is 1131:
the notes of 823 to 1120 folded, 298 files.

`tests/unit/test_build_cadence.py` reads the line above, holds that no line plans the next one, and holds a
consolidation to changing no behaviour.
