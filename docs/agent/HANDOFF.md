# Handoff: the state of GSD at build 1121

What is true now, for a context that opens this archive cold. Each fact has one home; the last section says where. **Think from the data, not from this
page**: where the two disagree the data wins, and the page is mended in the same build. How it came to this, build by build:
`docs/agent/past/HANDOFF_STORY.md` and each build's notes.

## Where things stand (2026-12-20, 22:00)

- **What is asked.** Whether simple local rules make a graph grow a dimension, keep one they are given, and whether that can be told before a law runs. A law
  is a few weighted terms of a graph's local structure under Metropolis moves, run from eight starts (empty, random, six lattices) at sizes 64 to 65,536 and
  read by four probes. The operator's own words for now (2026-12-16 10:36): "to optimally classify/index/identify all the observed behavior and to see if we can
  find anything reliable to help predict higher N behavior faster/earlier ... or instead simply arrive at a complete description/list of all observed behavior".
- **What ran: study 195**, on the host from 2026-12-19 at 19:32 their time to its last run's end on 2026-12-21 at 00:16Z, its folder on 1119 since 10:16Z
  and kept up for films and pressed seeds: the 754 members of dex 194 run again on their record's seeds, all eight starts, to 65,536; its 306 archived laws held at import; no blind draw, no gate, no skip rule. Its design,
  criterion and law list: `study_195_design.json`, `study_195_criterion.json`, `study_195_laws.json`; its reader `tools/study_195_reading.py`, bars T1 to T8
  said by their names (`docs/agent/NEXT_BUILD.md`, "Study 195").
- **Where 195 stood at its bundle of 2026-12-20 20:49** (a progress reading, on 1115, read at 1116): 346 of 754 members read at 65,536 (the bar is 619) and
  221 from all eight starts (bar 402), 99 ended below it, 309 going; 157 members finished since the bundle of 11:43. No member differs from its record (0 of
  445), no archived law runs, no seventh word; the floor holds (0 missed; 4 seeds ran before their floor was recorded); 93,179 chains with their counts, 12
  set apart as caught in flight (13244119d733 and 174b2e877ae1 at 65,536); 0 of 42,689 stored means differ from their seeds'; 634 members read again by a
  space probe (bar 616). The degree predictor holds on 63 of 63. Its dex (20:46) came with it; the dex of 11:40 had 797 of 1,060 laws with tags beside a
  class, 173 classes, and against dex 194 nothing moved beyond chance.
- **1116 mends the free slots** (their word of 21:45: "agree with all recommendations, start building please"): the bundle of 20:49 named the cause. In
  three stretches (431, 53 and 33 s) every waiting seed was at 65,536 and claimable by the claim's clauses, yet each idle slot found "no offer gave a seed":
  the dex's open size (`dex_verifying_to`, `operations/bottom_up.py`) barred every claim of its campaign above it, and one law back at 16,384 for late
  seeds held it there (law ea12fa5d4993: 13 seeds at 65,536 started 36 s after its second seed at 16,384 ended). 1.33 slot-hours in 5.3 hours; the other
  three stretches were the restarts for 1113 to 1115. From 1116 the open size leads and never bars: seeds at or below it first, then every other campaign,
  then the dex's smallest size above it; the stall record says the size open and counts the moments every claimable seed lay above it.
- **1117 makes the film queued work** (`operations/films.py`, `docs/ARCHITECTURE.md`, "Films as queued work"): asked for one law, size, start and seed
  of the folder's own runs, priced from that seed's own record and the layout's measured 89 bytes a pair of nodes, refused over the host's room
  with the largest N that fits, queued in `auxiliary_attempts` (no schema change), made by one simulation slot at a time on the fleet's engine,
  the film and its JSON in the blob store. A film runs no job and writes no chain or reading, so 195 reads as it did.
- **1118 puts the film on the law page**: a button (▸) beside each start's "+" asks for the film of that start and size on its longest seed,
  its mouse-over saying what it would make or why it cannot; every film of the law is listed under the size table, served from the blob
  store by `GET /api/focus/film` (played there to 1120; a download from 1121).
- **1119 puts the films on the home page**: "Now researching" shows each film being made as its own group, with a bar and its time left at
  its own pace, and the newest films. **The series of the film the operator asked for at 14:41 is made** (1115 to 1119).
- **1120 mends what did not start** (their word of 2026-12-21 11:30, with 195's bundle of 11:26 on 1119): two films and three seeds pressed for in
  campaign 5 waited with all 16 slots resting, the fleet's mode the blind ladder on campaign 1 alone (from 06:46:58Z, 195's dex having no work left)
  and the split of the slots counting the mode's campaigns only. The split now counts the pressed seeds beside the mode and the films
  (`repo.work_beside_the_mode`).
- **1121 sets the law page right** (their word of 2026-12-21 13:13, with the page on 1120): the empty start's column is back in the size table
  (unticking a start in the plots had hidden its column too); each start's cell counts its seeds in words, and the seeds column counts every
  seed kept at the size once, those of chosen starts with those of every start; a film is a download kept in the folder's `video/` as
  `<law id>_N<n>_<start>_seed<seed>.mp4`, and a made film's button is ⤓, which asks first whether to download it or make a new one of another
  seed. The films made on 1120 go into `video/` when 1121's slots start.
- **Study 195 has ended**: every one of its 754 members ended in campaign 4. Its reader still calls one law going (679b013f2996, parked at 64 for
  making no work, its decision a hold); counted as ended, every bar holds on the bundle of 2026-12-21 11:26 (T1 to T8; 654 read at 65,536, 404
  from all eight starts; 100 ended below it). The readers are held by the science freeze: the change waits for their word.
- **The builds of this session** (each in its notes): 1107 every chain counts its own start's edges; 1108 their first reader, in shadow; 1109 each seed's
  probe values and census on the dex's rows, the host's clock on every name, bars by name, the stall record, a Dex page that uploads nothing; 1110 what a
  bundle catches in flight set apart, the floor read as a run could ask it, the richer words in shadow; 1111 those words beside each class in the dex
  (`tags`, never in a key), a class found by a word, two statistics of the landscape mended. **1112**, the handover build on their word of 12:54, records
  why each waiting seed was not taken while slots stood free (the claim's own clauses in their order: `fleet_stalls`, `gsd-fleet-stalls-2`) and what each
  idle slot last tried (its heartbeat's `tried`), puts the roadmap in groups (`docs/ROADMAP.md`, "Planned builds, in order") and writes down three new
  ideas of theirs: the film of a run, the fewest edges a space needs, the first laws read again.
- **1115 makes the film a tool of the tree and is the handover** (their word of 16:40: "since the video we've approved was made here, lets
  make the build 1115 here still to reproduce/match that and also turn that into the handover"): `tools/film.py` films one chain of a law
  from a dex, its seed run again from its start as the fleet builds it, refused where its end is not its record's. **After 1119**: what
  comes next is the operator's to choose (`docs/agent/NEXT_BUILD.md`); each build delivered as its archive and a pull request (`main` stood
  at 1106: 1116's carries 1107 to 1116).
- **1114 makes the film's standard procedural** (their words of 15:47 and 15:49): the two scripts beside the film's file make the third cut
  from any law's spec, size, seed and start, at one pace throughout; documents only.
- **1113 hands over** (their word of 14:41: "a last final handover built that primes the next agent for the next series of builds already
  planned out"): it changes documents only. **The series was planned: 1115 to 1118, the film of a run** (`docs/agent/NEXT_BUILD.md`):
  the film made by a tool from a seed run again exactly as recorded, then as queued work, then a button beside each start's "+" on the law
  page, then the home page's "Now researching" showing the films being made. The first film (law C9 334e~03cad673~cdca from empty at
  1,024, made at 1112 outside the tree) matched its record's end and showed that a law of degrees alone rewires itself between stages
  (`docs/roadmap/pictures/the_film_of_a_run.md`).
- **What waits on the operator**: to put 1121 over 195's folder (stop it, unpack over it, start it again with the same command; no schema change):
  the films made so far land in `video/`; to merge the pull requests (#122 to #126 hold 1116 to 1120, 1121's follows); to say whether
  a law parked for making no work counts as ended in 195's reader, which reads 195 whole and commits it with the landscape against dex 194. Which group of the roadmap comes after
  195, whether directed graphs stay, and the parked ideas (`docs/ROADMAP.md`, "Questions for the operator").
- **Study 194** ended on 2026-12-18 at about 23:20Z and was read whole at 1099 (`graph_scale_dynamics/resources/readings/study_194_reading.json`).
- **What a chain records from 1107** (`observability/course.py`, `gsd-course-2`; 1107's notes): after each chunk and at the end, to N=65,536, every
  start's graph is read in the worker: how many of the start's own edges it still holds (`kept`), the nodes its lost and its new edges touch, the
  largest piece's leaves and largest degree, the moves accepted so far; at the end the largest piece's degrees and what the late window did to the start's
  edges. From 1109 the chain rows also carry the seed's own probe values (`probes`), its end graph's census (`census`) and the late window's totals, and a
  chain that reproduces a record's row to the bit gives that row what it lacks, with the run it came from (`filled_from`). No engine source, no score and
  no decision changed with any of it.

## What the data says

- **The dex holds.** 194 ran every one of dex 193's 710 laws again on its record's seeds and compared them chain by chain: 0 differ (S6). 620 are read at
  N=65,536 (S7, where 222 were); 72 were refused below it and 18 went over budget.
- **No law makes a space.** Of 10,000 blind laws of study 193, every one that grows anything from empty or random grows a line; most empty the graph, fill it to the
  cap or melt the lattices; a lattice start is sometimes kept.
- **A start ends in one of five ways**: it empties, keeps its lattice, makes a line, does something else, or fills. No sixth was seen (194's S3). The reader's words
  read a start that ended at the mean-degree cap as dark, or drop it: 257 starts in 88 laws at 65,536 (1102 keeps what they need).
- **The skip rule fails** (S1): wrong on 112 of 3,836 starts (2.92%), on 26 of 3,346 at zero temperature and 86 of 490 at a finite one, where the mean degree rises
  with N and the words flip as it climbs. Armed nowhere; the operator wants no wrong call (2026-12-19 00:57).
- **The degree predictor holds to 65,536** (`research/degree_prediction.py`, the Gibbs saddle point): a law of degrees alone at a finite temperature, read from
  empty, 152 of 152 readings of 40 laws from 1,024 to 65,536 within 0.05, the worst 0.040 off. It says what such a law's mean degree is without a run, and why it climbs.
- **The floor** (S5): 306 of 17,825 sizes ran a chain shorter than a smaller size of it, 17 "missed". None was a miss of the floor, which holds a seed's
  longest chain: read as it holds (`tools/floor_audit.py`, 1100), 0 of 8,322 seeds from 1,024 missed it.
- **The dex** (dex 194 of 23:20:51Z on the 18th): 1,060 laws, 350 of them 194's sample laws; a space probe reads 672 at N=4,096 or above from some start, 306 were read
  there and not by one, and 82 were not read at 4,096 on three seeds. From 1104 the 754 are the dex; the 306 go to its archive. From 1106 every member runs, the two every start of which ended empty at 4,096 that a
  probe read above it among them, which 1104 had held.
- **The trap from empty** stays open: no run from empty reaches the square lattice though it is the lowest energy of law P1 (854, 923 to 945), so "nothing grows" is said of
  these laws *under these moves* (`docs/WHERE_WE_ARE.md`, "What they show").

## Settled: not asked again

The operator's answers that a new context is most likely to ask about again, as 1097 did. With their words: `docs/HISTORY.md`, "The operator's standing decisions".

| what | settled |
|---|---|
| A blind law that shows nothing | stopped by the gates `empty`, `disconnected`, `too_dense`, from 170 and 171 on; in 193 they ended 6,114 of 10,000 laws by N=4,096 |
| How much a gate lets through | a tenth; a hundredth once enough laws have confirmed the gate (2026-11-22 15:55; 2026-12-13 11:08) |
| How many wrong calls a gate may make | none: a gate of the blind draw is added only where a test committed first finds no wrong call (2026-12-19 00:57: "no we want 0%") |
| Gates and skip rules on the dex | none: the dex is run whole to verify its numbers; saving compute is the blind draw's (2026-12-19 00:57) |
| Who is in the dex | a law a space probe reads at N=4,096 or above from some start; the rest to the archive, never run (2026-12-19 00:57, 01:10) |
| Comparing two dexes | a page, every row listed, from 1101 (2026-12-18 10:04; 2026-12-19 01:10) |
| When a gate is added | only where it saves about a quarter of the compute; no guessed bar, a count of exceptions (2026-12-13 10:47, 11:08, 13:44) |
| Blind draw or dex | the dex first (2026-12-12 22:09; 2026-12-17 19:10: "are we working on the blind draw or on the dex here??"); 195 draws nothing blind |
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
| The Dex page | ten boxes or fewer, new things in folds; the Explorer stays (2026-12-12 22:09) |
| Words | classes, not zones (2026-12-13 14:31); a chain by its start's name; "they" for the operator |
| Data from before study 169 | out of the tree (2026-11-18 16:43); a finished study's reader leaves once judged |
| Directed graphs, a complex number on every edge | after 195, "thats for later" (2026-12-17 13:10); of two minds since 2026-12-20 12:54, proposed parked at 1112 (open: `docs/ROADMAP.md`) |
| What 1112 is | the handover build: the stall record's reasons and the roadmap in groups (2026-12-20 12:54) |
| What comes next | made: 1116 the dex's open size leads, never bars; 1117 to 1119 the film as queued work, a button beside each start's "+", the films on the home page (2026-12-20 14:41, 21:45); after them, their word |
| The dex's open size | leads every claim of the dex and never leaves a worker idle: seeds at or below it first, then every other campaign, then the smallest size above it, from 1116 (2026-12-20 21:45) |
| How many films at once | one, beside the study's own work (2026-12-20 21:45) |
| How a build is delivered | its archive and a pull request against `main`, from 1116 (2026-12-20 21:45; `CLAUDE.md`) |
| A film's name and header | the law page's: `law_code.name` ("C9 334e~03cad673~cdca") and its Hamiltonian composition (2026-12-20 13:55, 14:41) |
| A film of a run | made by running the seed again, never from a stored graph (the decision of 2026-11-11 stands); a tool at 1115, queued work at 1117 (`docs/roadmap/pictures/the_film_of_a_run.md`) |

**Before asking anything**: look here, in `docs/HISTORY.md`, and in the design of the last study that met it. Ask only where the answer changes what is built.

## The session of 1099 to 1106, what it cost

- **A rule tested on the dex became the study's aim.** 194 was built to audit the dex and finish its list; its criterion also judged a skip rule, and the reading
  led with it. The operator (2026-12-18 10:04): "why are we creating skip rules when we're just trying to audit the existing set of candidates". A study of the dex
  reads the dex first.
- **A share set for one thing was read as a bar for another.** The 1% of 2026-12-13 11:08 is what a confirmed gate lets through; 194's S1 used it as the wrong calls
  a rule may make. A bar is quoted with what it was set for.
- **A dex took in every law its folder ran**, 194's 350 sample laws with it, 104 of them graphs that empty. 1104 gives the dex one rule for who is in it.
- **What the tree already has is looked for first.** The degree formula found again in the review of 1098 is `research/degree_prediction.py`, in the tree since
  before 886.

## The session of 1107 to 1112, what it taught

- **A bundle is made while seeds run.** Its tables are read one after another while the fleet goes on, so a seed can end between the chains and
  the readings: 35 readings of two laws looked unlinked and one summary covered 1 of 3 seeds in the bundle of 2026-12-20 00:12. A progress reading
  sets such cells apart by name (1110); only the final reading judges every cell.
- **A floor is read as the run could ask it.** Four seeds looked as if they had missed the floor; it was recorded 21 to 25 s after they ended. The
  audit holds a seed to the floor known when it ended (1110).
- **Say a number only once it is measured, and take it back at once.** Twice this session a number was said and then measured otherwise (a time read
  as 00:52 that was 20:52:23; 35 readings of one law that were of two); each was taken back in the next message.
- **A picture's continuity is measured, not seen.** The first film of a dex law looked like one line unwinding; from one stage to the next it
  kept 0% to 1% of its edges, every swap being free for a law of degrees alone (`docs/roadmap/pictures/the_film_of_a_run.md`).
- **A count named "claimable" held seeds the claim cannot take.** The compute report's check counted as claimable every queued seed whose law
  waited on a smaller size; from 1112 it follows the claim's own clauses in their order, so "claimable while the fleet stands idle" means what it says.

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
- **Pause and resume a campaign** (Campaigns page); **more laws** for a batch that is done: a larger number in its box; **auto extend**, off until ticked.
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

The 2019 model (`tools/replication.py`): its readings and criteria left at 829 (the operator, 11:48); it is run
again after the paper's three studies, on the final probes, with a criterion written fresh.

## The tree

* **The score** (783, `observability/law_score.py`, gsd-law-score-9 since 856: a lattice chain still at a size, its
  own degree within 5% and at most 0.05 accepted moves an edge, scores 1 as a frozen one does; `docs/ARCHITECTURE.md`): a probe that settles
  between two sizes from 4,096 is a point, all four agreeing by the Einstein relation a fifth (the landscape's 5th band,
  `landscape_worker.BAND_EINSTEIN`), times who (the twins 1, a changed lattice start 0.6, a kept one 0.3) and depth; its
  margins are `resources/calibration/score_margins.json`.
* **The decisions** (`decisions/engine.py`, rules revision 998): the base block (64 to 4,096, three seeds), then the
  starts decide depth; every gate lets a share run one size past it, learned from the study's own decisions at fixed
  points in the laws' own order (`decisions/let_through.py`, `repeats_a_known_result`), its ledger in the bundle
  (`gates_ledger.json`). The first gate on the base block (`decisions/nothing_read.py`, on unless a design turns it off
  by `engine.nothing_read_gate`) parks at 4,096 a law none of whose chains read any probe. A later seed is priced from
  its law's own peak at that size (`memory.own_earlier_seed_bytes`). No seed is lost (786): a fleet's stop gives its
  workers longer than they give their simulations, a start queues again every seed the last fleet held, a seed whose
  worker vanished runs again and is never charged to its law (`docs/OPERATIONS.md`).
* **The operator's one rule** (781): every graph must stop changing, every chain that ran deciding the chunk loop by its
  own certificate (its count, drift and structural trend, its rest at zero temperature; its late overlap read from the
  edges it changed since 85% of its moves, no copy), only **the twin starts**, the chain from empty and the random
  start's, meeting at a finite temperature, a rung frozen only when every chain is, every chain at the cap ending alone
  and the rung refused when both twins have crossed it (`docs/ARCHITECTURE.md`, "The certificate"). A seed ends
  certified, frozen two chunks running (804), at a pass at the cap (807), at the degree cap or at its budget in work,
  never by a clock; a seed's budget is shared among its chains, each start its own room in it (1017,
  `scaleflow/one_shot.rooms_of_the_chunk`), a chain that spends it ending alone.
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
| what any build was, one line each, from 823 | `docs/agent/past/BUILDS.md`; its notes in `docs/build_notes/` |
| every finished plan (985 to 1091), study reading, handover and older roadmap, as made | `docs/agent/past/`, its `README.md` first |
| how study 194 was designed | `docs/agent/STUDY_194_DESIGN.md` |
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
| the notes since the last consolidation and of the ten builds before it; every build's, in its own archive | `docs/build_notes/`; `GSD<N>.tar.zst` |
| the published papers the project builds on, by arXiv id and version | `docs/RESEARCH_METHOD.md`, "The papers read" |
| the operator's first models and the Relational Reality line, kept byte for byte | `docs/origins/README.md` |
| the film of a run, and what the old renderer did | `docs/roadmap/pictures/the_film_of_a_run.md` |
