# Handoff: the state of GSD at build 1160

What is true now, for a context that opens this archive cold. Each fact has one home; the last section says where. **Think from the data, not from this
page**: where the two disagree the data wins, and the page is mended in the same build. How it came to this: `docs/agent/past/HANDOFF_STORY.md` and each build's notes.

## Where things stand (2026-12-25)

- **What is asked.** Whether simple local rules make a graph grow a dimension, keep one they are given, and whether that can be told before a law runs. A law is a few weighted terms of a
  graph's local structure under Metropolis moves, run from eight starts (empty, random, six lattices) at sizes 64 to 65,536 and read by four probes. The operator's
  words for now (2026-12-24 03:09, 03:32): every run "properly thermalized until the end", the dex confirmed so and by eye, "and then once all confirmed, can do endless speed optimizations afterwards".
- **Next are the laws that fold sheets**, `a283415b` and the operator's own `ad81c988`: made faster first, then mapped whole, no dex and no blind draw before that (their word of 2026-12-24 15:45 and 17:09; `docs/agent/NEXT_BUILD.md`). 203's runs go over to the sheet engine at their first look (`gsd-quiet-phase-2`, 1150): a run of `a283415b` at N=64 takes 1 to 2 seconds of a core.
- **The sheet engine makes the quiet stretches to 256 nodes (1149), the babe engine those of `a283415b` to 1,024 (1151)** (`services/worker/quiet_engines.py`), with AVX-512, the quiet engine's runs to the bit; every run compares the two over its first 24 changes and says in its record where it fell back. `babe_draws` (its own random numbers, a millionth of a second a change at 4,096 nodes) makes the runs from 256 nodes on in 204; checked against the exact answer on 7 nodes and against the vector and sheet engines on the same seeds (191, `engines/engine_sheet/measured/two_engines_a_seed.md`). Since 1154 a run's record says which engine made which of its sweeps. At 1155 `gsd-quiet-phase-4` draws babe from its first move at every size, 7 to 10 times sooner to a few million sweeps at 1,024 and 4,096 nodes; no study asks for it yet, and whether one should is the operator's. The engines stand under `engines/`.
- **Study 204 is committed at 1152 and waits for its start, on 1153 or later**: `a283415b` at beta 4 to 7, every start, to N=4,096. On 1152 no sheet was named above 1,024 nodes, so H4 could not have held; a run that ended at 4,096 there says "not read". A pilot says that at 1,024 nodes it levels off above its sheet at beta 4 and goes on where it is colder (in the build's trial at beta 5 to 4 above the sheet's -4,096, from nothing): what holds a sheet has to grow with the logarithm of the size.
- **Study 203 is committed at 1150 and waits for its start**: the dex maps a law by itself (`operations/law_edges.py`, `research/edges_of_a_law.py`): its own seeds say what it does, each parameter is moved until that is lost, then the fastest law between those edges is looked for (the operator, 2026-12-24 22:22). Any law's file in `import/` is mapped, one after the other. No other study asks for it.
- **Study 202 is committed at 1148 and waits for its start**: `a283415b` alone on 64 seeds from every start at N=64 and 256, three on to 1,024 (`docs/build_notes/BUILD1148_NOTES.md`). From 1151 the operator's work goes first, the newest first, one run can be paused, gone on with or ended by hand, and every stop writes the unfinished runs as `export/blob_...zip` (`docs/OPERATIONS.md`, "Your work first").
- **Study 201 runs since 2026-12-24 13:38** (1146); its log of 16:28 is read in 1147's notes: its dex check stood still from 14:00, first by a fault of how long runs share (mended at 1147), then by a law pressed for. It is 200 with `limits.quiet_phase`. To N=1,024 a run makes no refused move while nearly all would be refused (`services/worker/quiet_phase.py`), and none ends for standing still above the lowest energy of its law (`docs/ARCHITECTURE.md`, "The quiet phase").
- **Study 200 runs since 2026-12-24 07:40** (1145): 199's rules and dex check, each seed one run to its own end (`scheduling/one_run.py`); long runs share a quarter of the workers while anything else can be taken. Known of it: it ends about one in fifteen of `a283415b`'s seeds at N=64 too early.
- **Before it**: 199 (1144) had 198's draw and dex check with no budget; 198 (1139) is stopped, its log read at 1145; 197 was never started; 196 closed on 2026-12-23 on its only bundle (`docs/agent/past/STUDY_196_READING.md`); 195 ended and holds its eight bars
  (`study_195_reading.json`): 754 dex laws run again, none differing from its record. Builds 1133 to 1142: `docs/HISTORY.md`.
- **Another session studies the dex** and sends new files by pull requests that are not builds (`CLAUDE.md`, "Several workers, one repository", item 7): list the open ones before a piece of work and before a gate. It has shown that one run says exactly for which other laws it stands
  (`docs/roadmap/science/known_before_it_runs.md`); what the fleet would need for that waits on two words of the operator.
- **What waits on the operator**: to start 203, then 204 (202 is left behind by both); to say whether the race of their fixed-link model beside the lattice law is run, about 4 core hours (`research/fixed_links.py`, in the tree from 1151, not run). The second sampler, the heat bath, is 166 and is in the tree since 1143.

## What a new context must know of the last ten builds

- **A job is one start** (1123): one law, size, start and seed, with its own certificate, budget, length and ending. A seed is its starts joined where it is read
  (`observability/seed_of_starts.py`); whether two starts agree is a reading and stops nothing.
- **A free slot takes**, in order: what the operator started, the newest first (a press, a push, a file in `import/`; 1151), a chain carried on, a run of a law's edges, a film, a dex read in, the blind draw (`scheduling/work_groups.py`).
- **A run is a fork of a process kept ready** (`operations/ready_children.py`, 1124), not a new Python.
- **A class is its number** (1126, 1127): `/dex` lists them, `/class/<n>` is one's page (`classes/pages.py`, `classes/nearest.py`); a law with a start that was not read waits outside. The page of
  the dex's work is `/dex/work`.
- **A film** (`research/film.py`, `gsd-film-10`) is a seed run again on the fleet's engine, no sweep past its run, slower where its degree distribution changes most (`research/film_pace.py`), refused where its end is not its record's. It stops and goes on, can be cancelled, and gives its place only to a seed that can start now; the
  folder makes those of each class's central law by itself once the dex has confirmed it (`operations/own_films.py`, 1150). Any name in `video/` that ends as it was named counts.
- **A law written on the Custom page** is saved and uploaded as a file `import/` reads, and joins the dex by itself where no law ends as it does at N=1,024 (1146). A file taken out of `import/` stops its runs. No study from 201 on puts a law there. To 32 seeds a press (1147).
- **What is told of a run before it runs** (1128 to 1130, `operations/told_ahead.py`): that its start cannot move, how long it needs, how much time it takes, where it could end sooner. Every
  finished run is set beside it. **It is in shadow but for one**: 197 asks for `proved_starts_run_short`, so a start that cannot move ends after two shortest lengths (about 2% of the hours of 195).
  `runs_end_as_told` is asked by none.

## What the data says

- **No law makes a space.** Of 10,000 blind laws of study 193, every one that grows anything from empty or random grows a line; most empty the graph, fill it to the cap or melt the lattices; a
  lattice start is sometimes kept. "Nothing grows" is said of these laws *under these moves*: no run from empty reaches the square lattice though it is the lowest energy of law P1 (854, 923 to 945).
- **Law `a283415b` does make a sheet from nothing, given the time** (1146's trial of study 201): from every start at N=64, and from empty at N=256, one seed: every node of four links, 512 edges, 256 squares, one piece, d_s 2.05, d_V 1.98. It got there between 1.7 and 3.4 billion sweeps, where the operator's videos of 35 million stood at -3.90 and -3.94 a node. What the other starts and seeds do at 256, and any at 1,024, is 201's to say.
- **A budget ended a third of the seeds of some starts while they still moved** (196's law 60c6 at N=64; 21 of its first 100 laws lost a start so): let go on, all came to rest. From 1135 they go on, from 1144 no budget ends them.
- **The balance of a law's couplings tells how it ends in 78% of 822 laws with nothing fitted** (2026-12-22, `docs/ROADMAP.md`, "Whether the terms decide the ending"): the degree at which a node's
  energy is least is 0 (it empties), 1 (pieces), 2 (strings) or 3 and more (a web). 1140 tells each start by itself, right for 82% (`research/ends_told.py`), and says which terms make which end (`classes/links.py`).
- **The dex holds.** 194 ran all 710 laws of dex 193 again and 195 the 754 of dex 194, on their records' seeds: no law differs. 87,318 of 195's chains equal an older study's row to the bit.
- **78 classes hold 628 of dex 195's 1,060 laws**; 293 wait because a start was not read (78 of them fit one class), 139 are not classed. Ten of the 23 pairs of near classes that one number tells
  apart are told by the weight of induced squares, which goes with keeping the triangular start (143 of the 148 laws that keep it).
- **A start ends in one of five ways**: it empties, keeps its lattice, makes a line, does something else, or fills. No sixth was seen (194's S3).
- **A run's time is told within 1.13 times, typically, at N=65,536**, nine in ten within 1.49, from the runs that had ended before it (1129); 0.8% needed longer than told.
- **Some classes are a region of the weights and nothing else** (1141, `classes/regions.py`): 73 of the 77 laws of C3 are the laws that lock the triangular lattice alone and end by their degrees as a web, with one law of another
  class; all 54 of C9 lock nothing and end in strings, with 6 others; all 32 of C26 lock empty and end as a web, with 3 others. Where the graph should empty by its degrees it does not fold so: there 26 classes share one region.
- **A run at zero temperature says exactly for which weights it stands** (1142, `research/watched_runs.py`): on 34 central laws at N=256 more than half of the values a sweep asks for were told so, each was run all the same, and none was wrong.
- **A class's edges in its weights are formulas at zero temperature** (1138, `research/class_limits.py`): a locked start stays while a few sums of weights times whole numbers are above zero. Checked at 889 edges
  of 165 laws: the proof turns at each. What a free start comes to turns where the least degree does; the rest has to be run.
- **How much of a lattice survives depends on the moves as much as on the law** (another session's trials at 1,024, counted again here): of 416 lattices held, 171 are lost without local moves and 39
  with nine swaps in ten; of those not held, 136 are kept without swaps. **Some endings come later the larger the graph**: two laws timed, their wait in step with N. `docs/ROADMAP.md`, "Now, 1133 to 1142".
- **No rule found yet ends runs sooner for much** (1130: about 9 of 422 core hours). Long runs are long because their graphs go on moving.
- **The skip rule fails** (194's S1): wrong on 112 of 3,836 starts (2.92%). Armed nowhere; the operator wants no wrong call (2026-12-19 00:57).
- **The degree predictor holds to 65,536** (`research/degree_prediction.py`, the Gibbs saddle point): a law of degrees alone at a finite temperature, read from empty, 152 of 152 readings of 40
  laws within 0.05. It says such a law's mean degree without a run.

## Settled: not asked again

The operator's answers that a new context is most likely to ask about again, as 1097 did. With their words: `docs/HISTORY.md`, "The operator's standing decisions".

| what | settled |
|---|---|
| A blind law that shows nothing | stopped by the gates `empty`, `disconnected`, `too_dense`, from 170 and 171 on; in 193 they ended 6,114 of 10,000 laws by N=4,096 |
| How much a gate lets through | a tenth; a hundredth once enough laws have confirmed the gate (2026-11-22 15:55; 2026-12-13 11:08) |
| How many wrong calls a gate may make | none: a gate of the blind draw is added only where a test committed first finds no wrong call (2026-12-19 00:57: "no we want 0%") |
| Gates and skip rules on the dex | none; saving compute is the blind draw's (2026-12-19 00:57) |
| How far the dex is checked | to N=4,096, every start and seed, one size at a time; to a larger one when it is pressed (2026-12-22 12:09), which replaces "run whole" |
| Every start's sizes to 4,096 | the default, no button (2026-12-22 20:03), from 1135; beside each size one press starts a seed of every start, another films every start |
| When a delivery stops the work | never: go on with the next build until they say stop or a question only they can answer blocks it (2026-12-22 20:03) |
| A study's number | goes up as often as is useful (2026-12-22 20:03) |
| Which parameters are swept | all of them: weights, temperature, locality and move mix, on the central law of every class first, then on every classified law (2026-12-22 20:03); the machinery is 1138's, study 198 asks for it (1139) |
| A law not classed yet | C0 (2026-12-22 12:09), from 1134; a campaign is named by its work and no longer C and a number |
| Archives | zip, from 1136 (its own archive the last `.tar.zst`); an older one reads where the host has zstd (2026-12-22 12:09, 13:39) |
| A start still moving at the end of its budget | a word of its own, so its law gets a class; no dimension and no score from it (2026-12-22 13:39), from 1135; in study 199 it goes on instead |
| Random numbers | a run may be made on another source than the Mersenne Twister, where its record names the source, and the source is swapped as an engine is (2026-12-24 02:02), from 1145 |
| A stop | moves what is in RAM to the disk at once and leaves no process behind (2026-12-23 14:41, 2026-12-24 02:02), from 1145 |
| When a chain ends | by what is observed of it alone, no budget and no exceptions (2026-12-23 19:46, 20:00, 20:43), from 1144 in study 199, by hand and on film; a folder begun before keeps its rule |
| "Full" | "hit d32 cap" where it is shown (2026-12-22 15:38), from 1133; the stored word goes with the first new study after 198, since its class numbers go with it |
| A law whose starts hit the cap | archived only where a trial at 1,024 with the cap at 96 ends the same, from 1137; the fleet's own cap stays 32 (2026-12-22 16:08) |
| The draw's complexity limit | stays 7; a law worth trying above it is hand fed (2026-12-22 16:08) |
| Outliers | never thrown away, each with its note, kept whole in the dex (2026-12-22, `docs/HISTORY.md`; 1137) |
| What of an older run the dex keeps | nothing where a longer run of the same seed is held; of the archived laws, check numbers and their word (2026-12-22 13:39), from 1137 |
| Who is in the dex | a law a space probe reads at N=4,096 or above from some start; the rest to the archive, never run (2026-12-19 00:57, 01:10) |
| The archive of a folder's rows | the log, on the System page; "log and dex" (2026-12-23 11:49), from 1140; made by itself, never to be asked for (2026-12-24 16:17), from 1147, and a stream that is only added to after that (16:20) |
| What comes next | the laws that fold sheets, `a283415b` and its variations: first a few days on making them faster, then mapped whole, many seeds and every ingredient to its boundary, before any dex or blind draw (2026-12-24 15:45, 17:09) |
| Whose work goes first | what the operator started by hand, the newest first; everything else gives way, saved, and goes on later (2026-12-24 18:07) |
| An unfinished run | goes into neither dex nor log but `blob.zip`, made at each stop and pause and read in by the next folder (2026-12-24 18:07) |
| A law's videos | in a box of their own between class and controls; by themselves only for a class's central law once the dex has confirmed it (2026-12-24 18:07) |
| The end of a video | seen from its curves, no words on the picture (2026-12-24 17:09), from 1147 |
| Which engine runs a study | the one its design names, from 198 on the vector engine, from the folder's first run (2026-12-23 11:46); a folder begun before keeps Rust |
| Comparing two dexes | a page, every row listed, from 1101 (2026-12-18 10:04; 2026-12-19 01:10) |
| When a gate is added | only where it saves about a quarter of the compute; no guessed bar, a count of exceptions (2026-12-13 10:47, 11:08, 13:44) |
| Blind draw or dex | a dex read in first (2026-12-12 22:09; 2026-12-17 19:10); the blind draw whenever nothing else waits, campaign 0 (2026-12-21 15:45) |
| Which starts count | all eight the same; a law goes on while any of them is at rest, from 195 (2026-12-17 10:44) |
| How long a size runs | every size of a law as long as the longest any of them needed, from 195 (2026-12-17 14:47) |
| A longer run where the budget ended the seeds | not bought, from 195 (2026-12-17 16:35); classing is not touched |
| A law with nothing left to read | stays in the dex as a record, is not run; one press runs it again (2026-12-17 16:35, 17:00) |
| What a reading needs | certified seeds, three a size; refused, never flagged (2026-12-06 19:14); a verified reading does not expire (2026-12-07 04:24) |
| Order of the dex's laws | one size at a time from N=64 up, each compared before the next (2026-12-16 20:08) |
| What a chain records beside its run | its own start's edges, counted in the worker after every chunk and at the end, no engine source changed (2026-12-19 14:24, decision 1 of that day's build map) |
| Words inside kept | frozen, flickering, rebuilt as thinned, thickened or rewired; the barrier at 2% on two shares, used only where no start lies between 1% and 4%; read in shadow first, on every lattice start (decision 3) |
| When the richer words reach the classes | at 1111, as tags beside the class of six words, never in its key (decisions 2 and 8; their word of 2026-12-20 00:23) |
| A reader and its calibration table | a bundle or a dex made on another table is refused, not read (1107) |
| End graphs | never stored: what is stored is what computes them again (2026-11-11; recalled 2026-12-19 19:42, decision 6 of the build map withdrawn) |
| Times | stored in UTC; shown and named on the host's clock with its offset (2026-12-19 19:42 and 20:14), pages on the browser's (2026-12-11) |
| The bars of a study | said by their names, not their letters (2026-12-19 19:42) |
| A dex or a study bundle | comes in by the import folder alone; the page uploads nothing (2026-12-19 20:56) |
| Anything one waits for longer than 4 s | a bar and a time left (2026-12-16 20:08) |
| Healing, pushing past 65,536, zone maps in 194 | none (2026-12-16 12:18) |
| Workers | 16, one a physical core, no SMT (2026-11-22 15:38) |
| The Dex page | opens on how far the check is; no upload button; tables sort by their headers (2026-12-22 12:09); the page of its work ten boxes or fewer (2026-12-12 22:09) |
| Words | classes, not zones (2026-12-13 14:31); a chain by its start's name; "they" for the operator |
| Data from before study 169 | out of the tree (2026-11-18 16:43); a finished study's reader leaves once judged |
| Directed graphs | last of all, after the engines are compared (2026-12-22 00:44) |
| What comes after 1131 | in this order: every class's times and lengths told ahead, the blind draw's gates updated once, the loop until a week shows nothing new, curvature and one more term, sweeps, engines compared, directed graphs (2026-12-22 00:44; `docs/ROADMAP.md`) |
| The dex's open size | leads every claim of the dex and never leaves a worker idle: seeds at or below it first, then every other campaign, then the smallest size above it, from 1116 (2026-12-20 21:45) |
| How many films at once | as many as there are free slots, before the blind draw (2026-12-21 16:27) |
| A start | its own work item: asked, run, certified, counted and shown by itself (2026-12-21 16:27) |
| Backward compatibility, schemas included | may break where that simplifies; half of every build goes to folding, never at the cost of accuracy (2026-12-21 16:27) |
| Backgrounds | full black, pages and films (2026-12-21 17:28) |
| A film's thumbnail | its last frame (2026-12-22 00:44), in the file manager itself (08:37) |
| How a build is delivered | its archive and a pull request against `main`, from 1116 (2026-12-20 21:45; `CLAUDE.md`) |
| A film's name and header | the law page's: `law_code.name` ("C9 334e~03cad673~cdca") and its Hamiltonian composition (2026-12-20 13:55, 14:41) |
| A film of a run | made by running the seed again, never from a stored graph (the decision of 2026-11-11 stands); a tool at 1115, queued work at 1117 (`docs/roadmap/pictures/the_film_of_a_run.md`) |

**Before asking anything**: look here, in `docs/HISTORY.md`, and in the design of the last study that met it. Ask only where the answer changes what is built.

## What the session of 1116 to 1131 taught

- **A rule looks better on the runs it was chosen on.** Thirty rules for ending a run sooner were tried on 195; the one with no wrong call there is trusted nowhere until a folder's own runs say so.
- **Where time goes is measured before it is saved** (1128: the 52 core hours of runs that cannot move had mostly been won by 1123 already).
- **A reader is run on a real bundle before it is called ready.** 196's stopped with an error at its last line, which its tests had called only in parts (1125).
- **A number said to the operator is taken back in the next message where it was wrong.** Earlier sessions' lessons: `docs/agent/past/HANDOFF_STORY.md`; the rules: `docs/LESSONS.md`.

## Start here, in a fresh context

Every build is made from the archive before it, sometimes with the operator's words typed above it; `docs/agent/NEXT_BUILD.md` is the page to work from.

1. **Take the newest tree**: the operator's newest archive, made one commit as distributed ("Baseline: Build <N> as distributed"; it carries no `.git` and no
   `var/`), or a clone of `github.com/Atyzze/GSD`: `main`, or the newest `build-<N>` branch while its pull request stands open (1106's since 2026-12-19). Whichever
   `BUILD_NUMBER` is higher is the newer. Bring the environment up by
   `docs/agent/ENVIRONMENT.md`, section 10, and run the full lane once on the untouched tree, detached (about 40 minutes on two cores, nothing else beside
   it): its count is the newest notes'.
2. **Read what the operator sent** first (`docs/OPERATIONS.md`, "Reading what the operator sends"); answer in one plain
   sentence first (`docs/agent/WORKING_WITH_THE_OPERATOR.md`). **A study's bundle is read by
   `docs/agent/NEXT_BUILD.md`, "Reading a study's bundle"**, every reader in order. Then make the next build.
3. **What is live is not touched without their word.** Ask them to apply a build to a running folder only if it fixes
   something the folder runs or shows, or they asked for what it changes. A study's criterion is never revised after
   its run started.

## Switches of a running study

How each works: `docs/ARCHITECTURE.md`, "What the fleet does".

- **Workers** (System page): a lower count stops slots at once, each seed saved where it is; nothing is charged to a law.
- **Pause and resume a campaign** (Campaigns page); **more laws** for a batch that is done: a larger number in its box.
- **A law run again that is a record only**: "run again" on the law's page or in the Dex page's fold (1097).
- **A build over a running folder**: the operator's own `apply_build.py`, then a restart; decisions, queue and readings stay. `GET /api/capacity` names what holds a busy page.

## The instrument on known answers

Judged on the final code:

* **The calibration table** (805): measured whole on the host on 801 under analysis 5.3 (`tools/probe_calibration.py
  --whole`, 2,584 cells, 27 families), the seed's 2,584 cells took 190 hours between them (about 8 hours on the host's
  clock with 31 workers); judged first against the criterion committed before its zip was seen
  (`table_known_answers_criterion.json`, 802), which it passes: every held cell inside its band, the two close-packed 4D
  lattices held from where their own cells read, every graph without a dimension refused from 4,096 nodes. The table's
  rule rests on that criterion and its judged reading (`resources/calibration/table_rule_2.json`). The lock: `python3 -c
  "from graph_scale_dynamics.calibration import fingerprint as F, start_reading as S; print(F.analysis_version(),
  F.estimator_fingerprint(), S.fingerprint())"` prints `analysis-5.3.0 e639334808716378 89f4fed82d9adc27`.
* **The dimension test** (729, read again at 808, `research/dimension_test.py`, `tools/dimension_test.py`): a chain
  shows dimensional behaviour of some d when its reach grows as a power of N and the d that power implies agrees with
  the d its balls read (within 0.4, relative); set on 13 training graphs and frozen, read again on the final probes
  with 9 held-out graphs on fresh seeds, criterion first: every case on every seed
  (`docs/readings/dimension_test_4_judged.md`). The dimension rule's calibration is read from it
  (`research/dimension_rule.CALIBRATED_ON`).
* **The certificate's count** (built at 780, read again at 816, `tools/certificate_known_answers.py`,
  `certificate_known_answers_criterion_3.json`): on AR(1) series of known correlation time every chain's own count
  certifies at 16 a rung with one chain of at most 2 true samples in at most 5.0% of chunks and keeps 98.6% to 99.7% of
  rungs of plenty; no rung is fit at 8. The certificate's other items were judged at 803
  (`certificate_fixes_criterion.json`).
* **The engines on exact Boltzmann measures** (built at 753, read on the engines as 806 left them at 816,
  `tools/boltzmann_known_answers.py`, `boltzmann_known_answers_criterion_4.json`): every one of the fourteen terms keeps
  its measure (260 of 260 cells) and reaches it from empty (112 of 112) on both engines, which give every graph the same
  energy to the last bit, and the control, the toggle's law at twice its energy, is refused in all four cells. It is
  read again whenever an engine changes: at 840, on crate 0.840.0, every number of all 264 cells is the same.
* **The curvature** (built at 752, read again at 816, `tools/curvature_known_answers.py`): the term and the probe are
  Ollivier's curvature on every edge of the lattices without shared triangles, and on the triangular torus read +1/3
  where it is 0; on a random geometric graph in the plane they agree on 47 of 300 edges.
* **Which lattices a law can tell from a random graph** (built at 757, read again at 816, `tools/start_admission.py`):
  all six lattice starts are told by at least one term, the honeycomb and the diamond lattice by none. It reads
  energies, no chain.
* **What settles means for the score** (783, judged again at 817, `tools/score_known_answers.py`,
  `score_known_answers_criterion_3.json`): the margins, twice the widest step of the table's exact lattices, judged on
  seventeen structures on seeds 51 to 53 read by the final probes: every held probe settles (72 of 72), every structure
  held on all four reaches the fifth band (15 of 15), nothing that must refuse settles (20 of 20).
* **The score's rules of 846, in force since 848** (`observability/law_score.py`, `gsd-law-score-8`; criteria 4 and 5
  of `tools/score_known_answers.py`): counted seeds, a piece of half the graph, a step whose reach grows as the
  dimension read and whose next step does not break it. On seeds 61 to 63 they pass every known answer of criterion 3
  again, read strips and tubes only as lines (9 of 9) and soups under half the graph as nothing (3 of 3), and miss on
  trees of long paths (4 of 6 pairs, d 1.1 to 1.4), which the score before them settled alike.
* **The structure rule's blind spot** (537, read again at 818, `tools/calibrate_structure.py --read-chained`,
  `chained_cubic_criterion.json`): chained cubic graphs fool the rule alone in 8 of 9 seeds at the survey's threshold
  and are refused by the three readings together in all 9, at 4,096 to 65,536 nodes; the two Sierpinski fractals
  are not read at those sizes, so by its own rule it does not pass.
* **The starts' known answers** (602's eleven, written for the eight starts at 819, `tools/starts_check.py`,
  `starts_known_answers_criterion.json`): 8 of 11 cases pass on the table's references; the three misses are one
  label, a random graph in the fcc start's chain reading partly kept at 1,024, the class the rule decides by right in
  all three.

## The tree

* **The score** (783, `observability/law_score.py`, gsd-law-score-9 since 856: a lattice chain still at a size, its
  own degree within 5% and at most 0.05 accepted moves an edge, scores 1 as a frozen one does; `docs/ARCHITECTURE.md`): a probe that settles
  between two sizes from 4,096 is a point, all four agreeing by the Einstein relation a fifth (the landscape's 5th band,
  `landscape_worker.BAND_EINSTEIN`), times who (the twins 1, a changed lattice start 0.6, a kept one 0.3) and depth; its
  margins are `resources/calibration/score_margins.json`.
* **The decisions** (`decisions/engine.py`, rules revision 1123): the base block (64 to 4,096, three seeds), then the
  starts decide depth; every gate lets a share run one size past it, learned from the study's own decisions at fixed
  points in the laws' own order (`decisions/let_through.py`, `repeats_a_known_result`), its ledger in the bundle
  (`gates_ledger.json`). The first gate on the base block (`decisions/nothing_read.py`, on unless a design turns it off
  by `engine.nothing_read_gate`) parks at 4,096 a law none of whose chains read any probe. A later seed is priced from
  its law's own peak at that size (`memory.own_earlier_seed_bytes`). No seed is lost (786): a fleet's stop gives its
  workers longer than they give their simulations, a start queues again every seed the last fleet held, a seed whose
  worker vanished runs again and is never charged to its law (`docs/OPERATIONS.md`).
* **The operator's one rule**: every graph must stop changing. Since 1123 a job runs one start, decided by its own certificate (its
  count, drift and structural trend, its rest at zero temperature; its late overlap read from the edges it changed since 85% of its
  moves, no copy) against its own budget in work; whether empty and random land together is read afterwards and refuses nothing
  (`docs/ARCHITECTURE.md`, "The certificate"). A run ends certified, frozen two chunks running (804), at a pass at the cap
  (807), at the degree cap or at its budget, never by a clock.
* **The engines** (engine-3.3.0, the Rust crate 0.875.0; Python and Rust in parity through the engine contract,
  `services/worker/engine_registry.ENGINES`, the plain-data boundary `engine/boundary.py`, `docs/ARCHITECTURE.md`, "The
  engines"): one list of chains in one code path (`engine/chains.py`), the toggle the one local move
  (`dsl.LOCAL_MOVES`), every regime equilibrium or zero temperature, each chain's running energy held to its graph's at
  every chunk's end; **no final graph** (797): a chain's record keeps its graph's edge count and digest
  (`chain-record-4`), the graph had again by running its seed. The sampler is `blind-sampler-2`.
* **The probes and the table's key** (758): `measurements/estimators.py` with `box_covering.py`, `walk_dimension.py`
  and `fits.py`; the certificate (`measurements/certificate.py`) and the reading of a chain's record
  (`measurements/analysis.py`) are outside it (`tests/unit/test_only_the_probes_recalibrate.py`). Analysis 5.3 is the
  only analysis in the code (`measurements/version.py`); a design made on another is refused
  (`operations/study.instrument_refusal`). The decision engine's finite-size tolerance
  (`resources/calibration/finite_size_tolerance.json`) and the d_s margin bands are made from the table, the
  tolerance's fits frozen into the shipped spec; a new folder adopts the seed by measuring one cell a family again
  (`docs/ARCHITECTURE.md`, "Calibration").
* **The eight starts** (769), defined once in `measurements/starts.py`: empty, `random` (a random graph at a mean degree
  drawn for the law), and the lattices `square` (2 dimensions, 4 neighbours), `triangular` (2, 6), `cubic` (3, 6),
  `bcc` (3, 8), `fcc` (3, 12) and `tesseract` (4, 8). A chain is named by its start (756); what reads the starts
  against each other is the starts' reading (`observability/starts_reading.py`), what decides depth by it the starts'
  rule (`decisions/starts_rule.py`). Every lattice start has a band and its own d in the dimension rule.
* **The old names left at 822**: every committed file and bundle is read as written, in today's names; a gate
  renamed at 773 keeps its old label in its let-through's stream (`gates.SALT_STREAM_LABELS`).
* **The bundles are the operator's** and never in the tree; what was read from a pilot's
  is in the notes of the build that read it (`docs/readings/README.md`). A file a historical passage names is as it was
  in the build that held it.

## Where everything else lives

| what | its one home |
|---|---|
| the project on one page, in the operator's words | `docs/WHERE_WE_ARE.md` |
| where the project is heading: zones, their behaviour, how one is mapped | `docs/agent/ZONE_MAP.md` |
| the next build, how to make and release one | `docs/agent/NEXT_BUILD.md` |
| what any build was, one line each, from 823 | `docs/agent/past/BUILDS.md`; the notes of 1121 on in `docs/build_notes/` |
| every finished plan (985 to 1091), study reading, handover and older roadmap, as made | `docs/agent/past/`, its `README.md` first |
| the ideas not built yet, a file each | `docs/roadmap/` |
| a reading exists only where its seeds are certified: the operator's P0, what is made and what is left | `docs/agent/CERTIFIED_READINGS.md` |
| the paper, a working draft resting on the baseline, claiming nothing | `docs/paper/GSD_PAPER.md` |
| how the operator sends, decides and wants answers | `docs/agent/WORKING_WITH_THE_OPERATOR.md` |
| the cold start, and the sandbox's traps | `docs/agent/ENVIRONMENT.md`, section 10 |
| the questions for the operator, the planned builds, the constraints, the cadence | `docs/ROADMAP.md` |
| the operator's standing decisions, with their dates and words; the eras | `docs/HISTORY.md` |
| what a review watches for, lens by lens, and what waits for each | `docs/agent/REVIEW.md` |
| what is known, each number with its source | `docs/RESEARCH_METHOD.md`; `docs/readings/findings.json` |
| every reading in the tree and what it is | `docs/readings/README.md` |
| how to read what the operator sends; the recipes | `docs/OPERATIONS.md` |
| how the fleet decides | `docs/DECISIONS.md` |
| the loop, the child, the scores, the reports; the blockers | `docs/ARCHITECTURE.md` |
| what each tool is for and how it runs | `docs/TOOLS.md` |
| the rules learned by shipping their opposite; what not to do | `docs/LESSONS.md` |
| the research host and the sandbox | `docs/agent/TARGET_ENVIRONMENT.md` |
| the notes since the last consolidation and of the ten builds before it; every build's, in its own archive | `docs/build_notes/`; `GSD<N>.zip` |
| the published papers the project builds on, by arXiv id and version | `docs/RESEARCH_METHOD.md`, "The papers read" |
| the operator's first models and the Relational Reality line, kept byte for byte | `docs/origins/README.md` |
| the film of a run, and what the old renderer did | `docs/roadmap/pictures/the_film_of_a_run.md` |
