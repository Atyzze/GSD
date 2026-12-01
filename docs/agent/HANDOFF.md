# Handoff: the state of GSD at build 917

What is true now, for a context that has just opened this archive. Each fact has one home; the last section says
where. **Think from the data, not from this page**: where the data and a document disagree, the data wins and the
document is fixed in the same build.

## In five minutes (written at 917 for a context that opens this archive cold)

**What is asked.** Whether simple local rules make a graph grow a dimension, keep one they are given, and whether that
can be told before a law runs (`docs/WHERE_WE_ARE.md`). Since 2026-11-26 the work is the zone map
(`docs/agent/ZONE_MAP.md`): the dex, the list of laws worth keeping, becomes a list of zones, each a region of law
space where every law does the same thing. Since 909 (the operator, 2026-11-28 19:48 to 20:07): zones first, scoring
and pushes to N=1,048,576 after; fast before accurate; no backward compatibility, each build free to start a new
study in a new folder.

**How a study goes now** (913 to 916). A dex put into a folder's `import/` is run again to N=4,096, best recorded score
first, and checked chain by chain. Every law gets the condition of each of its eight starts
(`observability/conditions.py`: what was done to it, what it reads against the untouched lattice, and one judged
word: full, empty, kept, a line, another, dark) and from them its class: what it keeps, changes or turns into a
line. A candidate zone is one class inside one term set (`operations/dex_groups.py`). **A class that keeps a
lattice is parked**: no zone, no search, no central law, no push. What is left is searched zone by zone
(`operations/zone_search.py`), since 914 with up to two more having their edges read aside: the lattice control P1 is read, classed a keeper and parked; then the zones the dex
recorded whose centre is not parked; then the zones in the order of their classes. A search switches each term off,
steps every coupling both ways and halves the gap, each point bought whole in its own campaign, each step judged by
all eight starts against the centre, each edge read again at 16,384 by the same judge. The fleet is in one of three
modes, never mixed (`operations/modes.py`); when no zone waits the focus rests and the blind draw runs. **Since 914**
the focus steps every five seconds while a zone is searched, a search buys at once all it can (its centre, its terms
off, on free workers its lines' first steps and their next points three verdicts on), steps aside once its edges'
runs at 16,384 are bought so the next zone begins, and its central law is pushed to 65,536 and no further by itself
(the plan's `search.confirm_to`; the law page prices and pushes any deeper size). The page says what the fleet waits
on (`state["waits"]`). **Since 915** every way of reading is a named part (`observability/schemes.py`: reader,
steadier, shaper, classer, judge, zoner, scorer, forecaster) and the plan's `search.scheme` names the set in force,
`915`: a step is other only where a start's word differs and a number both laws read is apart by more than its
margin, a law read again keeps its recorded class where its numbers allow, and a second score (what a law makes or
changes) stands beside the frozen one. A folder that names no scheme is read by 913's. **Since 916** the zoning
says how far it is and when it is done (`operations/zoning.py`: every law parked, mapped, alone, on paper, left or
not read); the paper's word for every lattice start is read with no run and kept beside the check's runs
(`operations/paper_shadow.py`), and what the smaller size foretold of an edge is written before its runs at 16,384
and compared after, both acting on nothing; an edge that moved with N is followed one step; a central law goes one
size past 65,536 only where 65,536 was not as told; a law pushed by hand goes first on the push list. And from
study 182's last bundle (916's notes): a class is only the words that hold at 4,096 and at 16,384, read there on
one seed (scheme 916, `dex_groups.second_size`); a search that waits on nothing queued or running says on what and
gives it up after two hours; a zone's laws carry its name (`S183-Z7-G0`); the push runs laws side by side;
`operations/scouts.py` lists a law that reads above a line from empty or random and takes blind laws deeper;
`operations/universality.py` groups the central laws by their exponents. Study 183 is designed on it.

**What runs.** **Study 183 on build 916**, on the operator's host since 2026-12-01 about 13:50 local, in a folder of its
own with study 182's dex read in. At 13:56 their Dex page read 53 of 289 laws checked, scheme 916, the first
classes named by what holds ("keeps bcc; the rest another dimension"), and they wrote "seems to be running exactly
as expected so far". Nothing of it has been read yet: no bundle has come. Study 182 (913, then 914) is stopped; its
last bundle and dex, of 12-01 10:15Z and 10:03Z, are read in 916's notes.

**The first thing to do** with a bundle of 183 (`docs/agent/NEXT_BUILD.md` has the rest):

    python3 tools/study_183_reading.py <bundle>      # its criterion, P1 to P8
    python3 tools/schemes_compared.py <bundle>       # every scheme on the same runs, no run

**What the session before learned from the data** (916's notes, study 182's bundle of 12-01 10:15Z, 913's reader; the
laws read at two sizes are zone centres and edge laws, the hard end). A start's word at 4N is its word at N for
77%, 76%, 83%, 84%, 90%, 92% and 98% of starts from 64 up to 262,144; a law's whole class at 4,096 is its class at
16,384 for 24% of 480 laws and 7 of 42 zone centres; "another" holds for 52%, "kept" for 99%; 12 of 42 centres
only keep at 16,384; 83 of 213 edges held (915's judge: 67 of 137). Late changes are real: a cubic lattice kept
only from 65,536 (S182-C5-G1), a random start at the degree cap up to 65,536 that thins to 1.9 at 262,144
(S182-C5-G64). It is not the degree alone: in 217 of 288 dex laws two lattices of one degree fare differently.
From empty or random only a line is ever made, but for six starts in five laws reading 1.5 to 1.7 at 16,384 and
rising (S182-C8-G385 and three of its steps, S182-C8-G709): the nearest thing to the project's question, and what
916's lucky hits exist to catch. **Not found**: why study 182's zone 48 never read its last edge (its runs and
readings were all there; the queue tables are not in a bundle); whether one seed at 16,384 classes a law as three
do; why three plots of the law page lack points (919). **Answered to the operator, so not asked again**: the
engine caps the mean degree only, a chain that reaches the cap is stopped and is no equilibrium (one has nodes of
degree about 1,100); search at 4,096 and confirm at 16,384, each size up costing five to six times more; a cut seed
ran out of work before it came to rest and its law goes on; the grammar has `cooling` for laws with a temperature
only; S182-C8-G319 from empty reads as a line of closed triangles (d 1.04, clustering 0.96, degree 4.3) whose reach
grows slower than a line's, a reading of numbers and not a picture; a universality class is named by (d_s, d_V,
d_w) with the Einstein check; the project is kin to causal dynamical triangulations and quantum graphity, and to
ER=EPR in spirit only.

**What to build** (`docs/agent/NEXT_BUILD.md`, each with its acceptance): 918 study 183 read and the dex made the
register; 919 a law page that says what it draws; 920 known answers from empty; 921 how far a push can go. Then
`docs/ROADMAP.md` to 930.

**What went wrong before you, so it is not repeated** (`docs/LESSONS.md`, "From the session of 913" and "From the
session of 908 to 912"): a rule's threshold cutting one cluster in two; a judge finer than the data holds; a scratch
count repeated before it was read again; a prediction no bundle could be read for.

**How the operator works** (`docs/agent/WORKING_WITH_THE_OPERATOR.md`): one plain sentence first; each build an
archive (`GSD<N>.tar.zst`) sent in the chat and a pull request against `main` (the operator, 2026-11-29 12:56: "push
them to github too when finished a build, so that I can merge it"; 908 to 912 were never pushed, so 913's pull
request, #50, carries them as its first commit, and 914's stands on 913's); a bundle of the running study comes back with their
words, and the data wins over any page.

**The builds, in one breath** (each one's notes in `docs/build_notes/`; the operator's words in `docs/HISTORY.md`).
871 to 885: law codes, the depth seeker, the engines, the dex (882), the zone unblocked. 886: the zone map. 887 to
891: a dex read in and checked, a zone searched by stepping and halving, zones one after another. 892 to 901: the
N-push, the fleet's three modes, a pushed seed's memory. 902: a consolidation. 903 to 907: laws read on paper, P1
first, likeness that knows its seeds' spread, zones as classes, study 179. 908 to 912: the Dex page, zones first, the
fingerprint a trend, the search buying its points whole, the dex studied, studies 180 and 181, a handover. 913: the
keepers parked, a step judged by every start, the frozen zone on paper, study 182. 914: zones side by side, a search
that buys at once, the central law to 65,536, the page's waits, the dex's changes, the law page's class and zone.
915: every way of reading a named part, a bundle replayed under any scheme, a judge with a margin, a second score.
916: a class the words that hold at two sizes, no wait without an end, pushes side by side, scouts, study 183.
917: the handover: the session of 913 to 916 in the pages, the next four builds with their acceptance.

## The loop in detail: the fleet, a zone's choice, a zone's judge

**The fleet now** (893, 894; the operator, 2026-11-27 10:35: "always doing 1 of the three, never combining any of
them though the N-push is the natural end-station of the zoned-searched"; since 903, on their word of 2026-11-28
09:43, "now that the push is back to 3 seeds each and capped at 1M, that just becomes regular explore/map work again
... no need to pause the entire fleet just because a depth worker started"): the fleet is always in one of three modes
(`operations/modes.py`, the flag `fleet_mode`), named on Home beside Now researching and on the Top page. **The
N-push** while the Top page's push list holds a law, and since 903 the zone search (or, with no zone at work, the
blind ladder) beside it on the workers and memory its seeds leave free, its seeds claimed first and their slot split
kept (896): the first law runs its whole ladder again from N=64 in a
campaign of its own (part P, `operations/push_ladder.py`), 3 seeds a rung as every law's ladder runs (900), all at
once while memory holds them, else in passes; when not one
seed of the next size fits the host's memory, or at N=1,048,576 unless the operator pushed the law past it (897; the
operator, 2026-11-27 15:47), the law leaves the list and the next is pushed. A seed is priced as the admission holds
it (897: what it asks to start, 1.5 times its peak once running, whole runs' peaks only) and the Top page says how
many run now and why. **The zone search**
while a zone has work: the dex read in checked law by law, then the zone chosen, its laws judged, each parameter
stepped and halved, the edges read again, its central law pushed to 65,536 (914; it joins the end of the list); the
slots the zone leaves free run its lines' next points ahead, three verdicts on (914), and a search whose edges are
bought steps aside for the next zone (914, `zone_search.step_aside`; a search aside is zone work). **The blind ladder** with its gates only when no zone has work. A run of
a mode not running stops within two seconds, its seed saved; a zone's run goes on when a law is pushed (903).

**The zone choice now** (903, 913). Every law is read on paper first (`research/degree_screen.py`): a family whose
degree terms force it (empty, pairs, rings, the cap) is written on paper and never run. P1, the lattice control,
comes before any law of the dex, in the focus's seeds campaign (`zone_choice.KNOWN_FIRST`). Since 913 the dex is
classed inside the check's own pass (`dex_groups.group`) before its first zone is chosen; parked laws are left out
(`dex_groups.parked`); the zones go in the order of their classes (`dex_groups.order_of`: what reads above a line
from empty or random, the changers from sound to breaking, the lines), then by the paper's rank and size; a
candidate zone is searched once (`dex_check.searched`); a zone a dex brings is searched again from its recorded
edges unless its centre is parked (`dex_check.imported_first`, 907); the ring method takes no law the dex's zones
hold (`focus._chosen`).

**The zone's judge now** (915: `schemes.judge_by_margin`, by the scheme the centre's reading names; `docs/ARCHITECTURE.md`,
"Schemes"). A start differs between two laws where its state differs and a number both read is apart by more than
three of the seeds' standard errors or its floor; on 181's bundle its edges hold at 16,384 on 11 of 12, 913's on 12
of 14, the curves' on 36 of 80, and of 182's first four edges it finds none. **913's judge** (a folder that names no
scheme; before it 904 to 910, the curves): a step is alike when every one of its eight starts
is in the centre's state (`conditions.alike`); the curves' verdict of 904 and 905
(`observability/likeness.py`: one form within the phenotype's bands or twice what the seeds tell apart, judged at
the largest size read) and 910's fingerprint are kept beside each step and judge only where no condition is read.
The centre is read where its steps are, in the search's own campaign E, and again at 16,384 where its edges are
(904, 910); a point is bought whole and read when its runs, probes and summaries have ended (`own_reading`). Zero
first (907): every term switched off is read before any line steps, and a term whose absence changes nothing is
never stepped. No line on beta, locality or the swap share (the plan's `search.kinetic_lines`; 905's checks at rest
are behind it). A centre its own reading classes a keeper ends `parked` before any step. A seed and its probes are
one unit of work (906); every page follows the fleet's event stream (894). How each part works:
`docs/ARCHITECTURE.md`, "The condition of every start, a law's class, and parking" and the two after it.

## Start here, in a fresh context

Every build from 762 on was made from the archive before it, and since 855 from `main` of `github.com/Atyzze/GSD`,
sometimes with the operator's words typed above it; a context that opens either is in the same place, and
`docs/agent/NEXT_BUILD.md` is the page to work from.

1. **Clone `main`** (`docs/agent/ENVIRONMENT.md`, section 10, "From the repository"), **or unpack the archive and make
   one commit of it as distributed** ("Baseline: Build <N> as distributed"; it carries no `.git` and no `var/`); bring
   the environment up by section 10 and run the full lane once on the untouched tree, detached (20 to 24 minutes on
   two cores): its count is the newest notes'.
2. **Read what the operator sent** first (`docs/OPERATIONS.md`, "Reading what the operator sends"); answer in one plain
   sentence first (`docs/agent/WORKING_WITH_THE_OPERATOR.md`). **A study's bundle is read by
   `docs/agent/NEXT_BUILD.md`, "Reading a study's bundle"**, every reader in order. Then make the next build.
3. **What is live is not touched without their word.** Ask them to apply a build to a running folder only if it fixes
   something the folder runs or shows, or they asked for what it changes. A study's criterion is never revised after
   its run started.

## What is live

* **Study 182** (913) runs on the operator's host since 2026-11-29 about 11:09 local; its bundle of 11:21Z is read
  in 914's notes (`tools/study_182_reading.py`, `tools/conditions_reading.py`). Its zones' central laws are pushed
  toward 1,048,576 one after another, as 913 does. **Study 181** (910): its bundle of 07:16Z is read in 913's notes;
  whether it still runs is the operator's to say. **Study 180** (909) is read in 911's notes; **179** in 910's. A
  folder's mode is the flag `fleet_mode`, its push list and the N-push's ladder the focus state's `pushed`,
  `depth_now` and `campaigns.P` (`docs/ARCHITECTURE.md`, "The fleet's three modes", "A law pushed to the N limit").
* **Studies 174 to 176** in folders of their own, stopped or the operator's; the baseline bundles are 174's of
  2026-11-24 14:22Z and 175's of 08:35Z. Every older folder (169 to 173, 156, 158) is the operator's to delete.
* **The worker count while a study runs** (846, System page, Workers): `compute_worker_target`, read by the
  supervisor every half second; a lower count stops the slots above it at once, each saving its seed and giving its
  rung back uncharged (`docs/ARCHITECTURE.md`, "What the fleet does").
* **Auto extend** (829, acting from 830, `operations/auto_extend.py`): the flag `auto_extend`, off in every folder
  until ticked on the Campaigns page; at the end of every controller pass (`controller.finish_pass`), when every
  budgeted campaign reads **done** (`study.budget_state`) or completed, each gets 50 more laws. A study's batches are
  continuous, never completed. `auto_extend_last` keeps the last one.
* **The dashboard's landscape** (829, `services/api/landscape_inputs.py`): due at 16 s, built only when the write
  counters of the tables it reads, or a score board, moved since the last build; the tables are held to what a build
  reads by `tests/integration/test_the_landscape_s_inputs_postgres.py`.
* **The budgets in work** (806): a seed's budget is its size's entry in the design's `ladder.budgets` (the shipped
  spec's `engine.policy.work_budgets`), in units of the engines' weighted count of work (`engine.policy.work_unit`,
  fitted once on 288 sandbox seeds, `graph_scale_dynamics/resources/readings/work_unit_fit.json`); a seed ends with
  reason `budget` when the next chunk would not fit or, since 840, inside a chunk that passes it, read on its last
  whole chunk, and `rung_terminal.work` says what it did, refused and where it was cut. A
  law whose first chunk at the next size would not fit is stopped `over_budget`. The fleet table shows each size's
  budget in work alone (839; `engine.policy.seconds_a_unit` is the sandbox's rate, no clock on a host); report 28's seed table carries each seed's
  `work_budget`, `work_units` and `budget_fraction`. A bundle carries every decision's inputs in
  `tables/decisions.ndjson.gz`, the group and the batches a law learned from among them (`learned`);
  `tools/replay_bundle.py <bundle>` replays each.
* **The finds** (795): every study bundle carries `finds.json` (each law scoring above zero with its spec, score, `d`,
  mean degree and which terms scale with N), the study's own data. A register across studies is made again after study
  A from the candidates chosen there.
* **The work** (794): both engines count each move's work and its parts in every chain's move accounting, equal on the
  parity suite, replayed from the seed; since 806 a seed's budget is counted in it.
* **The host**: their own `apply_build.py` applies a build to a folder; the MEM BW tile reads their collector
  (`/run/membw/latest.json`) and shows zeros after the host suspends until they restart it. Studies 156 and 158's
  folders are theirs to keep; no build goes onto either.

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
* **The decisions** (`decisions/engine.py`, rules revision 782): the base block (64 to 4,096, three seeds), then the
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
  never by a clock; a seed's chains share one budget (`scaleflow/one_shot.run_one_shot`).
* **The engines** (engine-3.3.0, the Rust crate 0.840.0; Python and Rust in parity through the engine contract,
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
* **The code carries no comment or docstring** (`tests/contract/test_the_code_carries_no_comments.py`), bar the engines'
  sources until their next change. The bundles are the operator's and never in the tree; what was read from a pilot's
  is in the notes of the build that read it (`docs/readings/README.md`). A file a historical passage names is as it was
  in the build that held it.

## What waits on the operator

* **The pull requests**: 902 to 916 merged (#44 to #53; #50 carried 908 to 912); 917's is the next, theirs to merge.
* **What 916 said it would make and did not** (its notes, "What it does not do"): the dex verified once only and
  the dex's new form (918), a missing point saying why (919), one campaign for the map (924).
* **Asked in the session and not yet built** (`docs/HISTORY.md`, the entries of 2026-11-30 and 2026-12-01): the
  planted control and a temperature profile (920); each start's degree, the start-degree plot, the "(d) - 1"
  line, a page that stays still (919); the push's reach, no swap, a refusal and an override (921); tabs (922).
* **The plan to 930 and its questions** (`docs/ROADMAP.md`, "Next, in order", item 2, and "Questions for the
  operator"): the 10 GB one reserve or two; a size between rungs kept out of the frozen score; straight on through
  921 after 917; the law page's tabs; whether a manual push stops the zone search too.
* **Study 182's next bundle**, on the morning of 2026-11-30, read by 915's tools; and which build the next study
  starts on (the last of 914 to 917 that passed).
* **913's questions** (`docs/ROADMAP.md`, "Questions for the operator", open from 913), as the plan of 2026-11-29
  answered them: the lines one zone a class (taken); a central law pushed to 65,536 (914); the score kept, a second
  beside it (915); the paper test in shadow (916). Open: an untouched start's runs; **a thinned tesseract kept or
  changed** (915 carries both readers, `quarter` in force; 182's next bundle reads that zone at 16,384:
  `tools/schemes_compared.py`). And 910's: where a zone's class is read.
* **909's questions** (`docs/ROADMAP.md`, "Questions for the operator", open from 909): whether the degree a start
  ends at joins the fingerprint; each probe's own peak memory (from 908).
* **G133 off the push list** (`docs/ROADMAP.md`, "Questions for the operator"): unpushed at 2026-11-27 22:32Z.
* **P1's edge in beta** (905's reading of 178's rows: beta up between 5% and 10%, reach's slope 0.954 to 1.097,
  every coupling alone alike to 10%): read again in 179's search of P1.
* **The push list's order** on the Top page: "first", "up", "past N=1,048,576", "stop pushing"; any law page's "push
  to the N limit".
* **897's two questions answered** (18:26, "agree with both recommendations"): made in 899.
* **Study 176's standing controls**: kept as a tick (recommended; `docs/ROADMAP.md`, "Questions for the operator").
* **Where the older data's archive goes public** (`docs/ROADMAP.md`, "Questions for the operator", from 902): a
  GitHub release now, recommended, and a Zenodo record with a DOI when the paper goes out; what goes in is theirs.
* **The sampler** (`docs/ROADMAP.md`, "Still open from before 886", item 1): whether a known law must grow its geometry from empty before more
  compute goes to blind laws from empty; parallel tempering is the cheapest remedy and changes the engine.
* **Home's refresh** (18:26 of 2026-11-26): since 894 the pages follow the fleet's events and read again when the work
  changes; a faster fixed refresh is not needed unless the operator still sees a page lag.
* **Folders**: every pilot folder once read is theirs to delete. A scratch holder parks its files and ends ten minutes
  after its folder's last process.

Builds go on without them while nothing waits on them.

## The system, in brief

* **A folder is a study**: its first start creates the study `--study` names (`operations/study_design.py`) and
  records it in `var/study.json`. A campaign's spec is frozen at creation; its share and budget can change.
* **One-shot jobs**: a simulation job runs a rung for one seed in one child, in chunks whose certificate decides
  whether to go on. A pause resumes byte for byte on either engine; Rust is the default.
* **Decisions** (`decisions/engine.py`): the base block, then the starts decide depth; every gate lets a share run one
  rung past it, and every decision replays from its inputs.
* **The readings**: report 28 scores every chain of every law from 1,024 and reads the starts against each other; the
  study bundle carries its pages and its gates' ledger.
* **The host**: one worker per physical core; memory admission keeps 10 GiB free; the RAM scratch is a tmpfs of half
  the RAM, moved to disk past 60%; nothing of a fleet outlives its folder.
* **Outside the fleet**: the replication harnesses (`tools/replication.py`) run a published model by its own rules;
  none of their readings is in the tree since 829.

## Where everything else lives

| what | its one home |
|---|---|
| the project on one page, in the operator's words | `docs/WHERE_WE_ARE.md` |
| where the project is heading: zones, their behaviour, how one is mapped | `docs/agent/ZONE_MAP.md` |
| the next build, how to make and release one | `docs/agent/NEXT_BUILD.md` |
| the paper, a working draft resting on the baseline, claiming nothing | `docs/paper/GSD_PAPER.md` |
| how the operator sends, decides and wants answers | `docs/agent/WORKING_WITH_THE_OPERATOR.md` |
| the cold start, and the sandbox's traps | `docs/agent/ENVIRONMENT.md`, section 10 |
| the questions for the operator, the planned builds, the constraints, the cadence | `docs/ROADMAP.md` |
| the operator's standing decisions, with their dates and words; the eras | `docs/HISTORY.md` |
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
