# Handoff: the state of GSD at build 907, a handover

What is true now, for a context that has just opened this archive. Each fact has one home; the last section says
where. **Think from the data, not from this page**: where the data and a document disagree, the data wins and the
document is fixed in the same build.

**The heading** (the operator, 2026-11-26 19:06 to 19:59): the dex becomes a list of zones, each named by its central
law pushed to the largest N, every other law a distance from it; one zone at a time with every worker, the blind draw
only when no zone has work; a zone told by what its laws do (the curves of the four probes on every start over N),
not by its term set. **`docs/agent/ZONE_MAP.md`** holds it, with what the data and the code already say; it is read
before any build from 887.

**The heading now** (the operator, 2026-11-28 14:52 to 15:35; 907 is a handover, made in one long conversation from
902 to 907): the zone map made solid and automatic first. Study 179 starts it again from nothing on 907: four blind
batches, 178's newest dex read in and every law of it run again and checked, every zone it carries searched again
from nothing (its recorded edges read first), each central law pushed from 64 to 1,048,576 while the next zone is
searched. Then the zone gate for the blind draw (a draw inside a mapped zone seen before and not run, until 99% are),
a campaign per zone, every law tagged, the classes; then the zones and laws made visible (an atlas, the law page in
pages, a law to the clipboard as an image); last, the project's own map. The order and the operator's words:
`docs/ROADMAP.md`, "Next, in order", and `docs/HISTORY.md`. **How the operator works with builds**: each build a pull
request against `main` with its archive (`GSD<N>.tar.zst`) sent in the chat too (2026-11-28 15:05); builds stacked
on open pull requests are merged in order; no code is written to carry old state forward: a new paradigm is started
again from fresh (15:01).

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
stepped and halved, the edges read again, its central law pushed (it joins the end of the list); the slots the zone
leaves free run its lines' next points ahead. **The blind ladder** with its gates only when no zone has work. A run of
a mode not running stops within two seconds, its seed saved; a zone's run goes on when a law is pushed (903).

**The zone choice now** (903; the operator, 2026-11-28 09:43: "we dont need many close neighbours ... we just need 1
data point to probe around", and 09:56, "yes" to the lattice control's zone first and every law read on paper): every
law is read on paper first (`research/degree_screen.py`): the degree its degree terms give every node, by how much,
and how much its triangle and square terms weigh against that. A family whose degree terms force it (empty, pairs,
rings, the cap) is written on paper with its degree edges and never run; a family whose triangles and squares weigh
against its degree goes before one whose degree decides it, then by size as before; one law alone is a zone. Before
any law of the dex, P1, the lattice control, run in the focus's own seeds campaign (S) with its own terms and
budget (`zone_choice.KNOWN_FIRST`, `dex_check.known_first`, `zone_search.step_problem`).

**The zone's judge now** (904; the operator, 2026-11-28 12:08, on P1's edges, "Fix it in 904"): the centre is read
where its steps are, in E on their seeds and sizes, and again in N at 16,384 where its edges are; a curve of one form
is the same within the phenotype's bands or within twice what its seeds tell apart (`phenotype.json` `seeds_apart`,
each point's standard error from the spread between its seeds carried through the weighted fit), a power and a log
compared in the centre's form (`observability/likeness.py`, `gsd-likeness-2`). Since 905 (the operator, 2026-11-28 13:16 and
13:42, "yes to all"): at rest the search steps the couplings and beta and checks the move mix and locality once at
50% each way (a change: not at rest, no edge); a curve parts only where it still parts at the
largest size read (`gsd-likeness-3`, `gsd-zone-search-3`). Since 907 a zone a dex brings is a question: it passes no
law over, and after P1 its centre is searched again with its recorded edges read first (`zone_search.imported`,
`dex_check.imported_first`); 904's and 905's re-judging of old searches and zones is removed; zero first (the
operator, 16:08): every term switched off is read before any line steps, and a term whose absence changes nothing is
never stepped (`zone_search.essential`). Since 906 (the operator, 2026-11-28
14:00) a seed and its probes are one unit of work: the executor that grew a seed probes it at once, the queue only for
what that leaves; the fleet ladder's stops are four kinds. Every page follows an event stream
fed by Postgres's notifications and reads again when the work changes; a pushed law keeps the code it was pushed with
on every page, and a law page draws each size from the campaign of the law with the most seeds there.

**The builds since the handover (886), 887 to 894** (each build's notes in `docs/build_notes/`; the operator's words
in `docs/HISTORY.md`):

* 887: study 178 designed (`study_178_design.json`): the blind draw as the base load; the first dex read in makes its
  own campaign (kind `seed`), every law run again and checked chain by chain against the dex
  (`operations/dex_check.py`: confirmed, denied or unmatched); then the first zone (`operations/zone_choice.py`: the
  most confirmed laws of one term set within 0.1 of one centre), its centre taken into focus.
* 888: the import folder ships in the tree, a dex in it read in at the study's start, read again to N=4,096 law by
  law; Working now one row per law; a new copy of the dex written when it learns something.
* 889: "push to the N limit" on every law page; the Top page.
* 890: the first zone searched by stepping and halving each parameter (`operations/zone_search.py`, part E), its laws
  judged at 4,096 by their locked-in curves (`observability/likeness.py`), the edges read again at 16,384, its central
  law pushed; benchmarked against the ring method (3.2 core-hours on the same zone in 176).
* 891: the zones one after another; a zone kept on its region and carried in the dex with its central law; the dex's
  lucky hits.
* 892: the push list holds the host, in the operator's order; a zone's central law joins its end.
* 893: the three modes; the N-push its own ladder from 64, its forecast and break-points plotted on the Top page; the
  law page reads every campaign of its law; Home's fleet ladder one box, live values for rungs under way; the zone
  search's look-ahead on free slots.
* 894: one code for a pushed law on every page; each size of a law page from the campaign with the most seeds; the
  pages told of every change of the work (`services/api/events.py`, our own stack: the operator, 13:00).
* 895: the handover. 896: in the N-push the slots split by the push's own runs and probes (893 had read the waiting
  zone's queue); the law page says which sizes are being read (a run done is not a reading until its probes end).
* 897: a start no longer cancels the N-push's probes as a crash's leftovers (896's start in 178 cancelled seeds 8 to
  15 of G73's 262,144: the push buys 16 seeds, its copied spec allows 8); the forecast and the push's plan price a
  seed as the admission holds it, and say for the rung under way how many run and how many more the headroom admits;
  the push stops at N=1,048,576 unless a law is pushed past it ("past" on the Top page); the bundle's `focus.json`
  carries the N-push (`push_now`).
* 898: the fleet ladder's graphs are those grown, "of" those bought (1,048,576 read 64, its 8 seeds bought, none
  finished); a seed's rough time on Now researching is its law's time at the size below over the seeds that ran there
  (it divided by 3 where the N-push ran 16: 34 h 44 min for about 6.5 h). Pages only: a restart of the dashboard.
* 899: a pushed seed is asked 1.1 times its law's own typical whole-run peak grown to its size (a resumed one its own
  peak) and held at 1.1 times its peak, every other law as before; a quiet bundle leaves the N-push running (the
  operator's answers of 18:26). A restart of the fleet.
* 900: the N-push runs 3 seeds a rung (the operator, 19:52), a rung holding more keeping its done and running seeds
  up to 3 and letting its other queued seeds go (G73's 1,048,576: 3 running kept, 5 queued let go); a rung done says
  how many ran at once, its passes, its time and when.
* 901: a resumed seed in a fresh seed's memory: its saved state read back as the engine keeps it (a pair a tuple,
  equal numbers one object) and let go once the run hands out its next (at 16,384: 181 MiB where it held 304, a fresh
  one 170, the chains the same). A restart of the fleet.
* 902: a consolidation: what 893 to 901 learned in `docs/LESSONS.md`, six questions closed as answered or overtaken,
  the archive's question put. No code.
* 903: the N-push shares the fleet (the zone search or the blind ladder beside it); the paper screen
  (`research/degree_screen.py`) on every law page and in the zone choice; zones ranked on paper, forced families
  written down with no run, one law enough for a zone; P1's zone first. Read from study 178's bundle of 2026-11-28
  08:20Z (notes). A restart of the fleet.
* 904: a gap the seeds cannot tell apart is no gap, the centre read as its steps are, P1's search judged again from
  its runs; the Map page names each run of the search by its part and walks through the search; the fleet ladder's
  older columns. Read from study 178's bundle of 2026-11-28 11:06Z (notes). A restart of the fleet.
* 905: zones found the way universality classes are: at rest how the chain moves checked once, not stepped, a
  curve's gap judged at the largest size read, the seeds' spread beside an edge, mapped zones' edges judged again. A
  restart of the fleet.
* 906: a seed probed by the worker that grew it, at once; the fleet ladder's probing running and queue gone, its
  stops as broke it, no dimension, known and out of reach. A restart of the fleet.
* 907: study 179 designed (four blind batches; a dex's zones searched again from nothing, recorded edges first);
  904's and 905's re-judging removed; the handover. Not for 178: 179 starts on it in a new folder.

**Before that, 871 to 885** (the handover of 886 read them):

* 871: seeded laws in the focus on their bundle's score; every law named by study, campaign and graph (`law_code`).
* 872: Home's "The study now" in core-hours and memory; "Which laws" leads; the fleet ladder in two tables.
* 873: the depth seeker to the memory limit (`depth_reach`, the decider's `memory_ceiling`).
* 874: pages and reports say what a build number stood for, in words.
* 875 to 877: a seed in half the memory with the same chains; the C engine and the assembly kernel, Rust the default.
* 878, 879: the lexicon (every law's distance to 24 known types) and the phenotype (each curve's fewest form).
* 880: the outliers' queue, taken once every scoring law is mapped.
* 881: the focus's step mended (19 hours failed on 176), one depth worker to half the memory, study 177 designed.
* 882: the dex (`operations/dex.py`): every scoring law, its codes, scores, chains, written hourly into `export/`,
  read in from `import/`; codes dashed (S178-C11-G4766).
* 883: the first zone unblocked (the depth list, seeds compared at one size, nothing judged before the law's kind);
  every law opens; the dex checks a run again like for like (8,000 of 177's chains against 176's: identical).
* 884: the zone live on the Map page (`operations/zone_live.py`): who runs, every law of the zone where it stands with
  a clock, the work left.
* 885: one order for runs and probes (`work_groups.ordered`: the zone of the law in focus, the depth worker, the Dex
  laws, the blind draw, earlier laws' leftovers); the slider gone; a zone standing at ring 0.01 when 0.1 fails, else a
  lucky hit; zones named Z1.

**Before that**: 855 `CLAUDE.md` and the calibration ledger (`docs/agent/APPEND_ONLY_PLAN.md`, paused); 856 to 859
study 176's first design, a science hash in every bundle, Home's filters, a handover; 860 Home says what is true; 861
and 862 the focus and the Map page; 864 to 869 no law done, study 176 seeded from bundles, the law page in words, the
`import/` folder; 870 a handover. The baseline the paper rests on (174's bundle of 2026-11-24 14:22Z, 175's of 08:35Z,
the calibration table) and what it shows: `docs/WHERE_WE_ARE.md` and `docs/paper/GSD_PAPER.md`.

**Open threads at 907**, each with its home:

* **Pull requests**: 864 to 901 (#11 to #43) merged by the operator; `main` holds 901. Open: 902's (#44), 903's
  (#45), 904's (#46), 905's (#47), 906's (#48) and 907's, each made on the one before: merged in that order.
* **Study 178 at its bundle of 2026-11-28 13:46Z** (build 904, applied about 12:45Z): six zones mapped, Z1 (G2302,
  08:19Z), Z2 (P1, 11:43Z, under 903's rule: its box is seed noise), Z3 (G2401), Z4 (G1225), Z5 (G2032), Z6 (G1168,
  13:43Z), each but Z1 and Z2 one law, frozen, at zero temperature, 20 to 40 minutes each; Z7 (G2125) begun at 13:43Z;
  two families failed as zones (G2320, kinds apart; G1, skipped). Its hourly dex carries them all: study 179 reads it
  in and searches each again.
* **Study 178 at its bundle of 2026-11-28 11:06Z** (build 903): P1's zone (S178-C12-G67) chosen at 09:57Z, its ten
  lines stepped by 10:45Z (44 laws in E), its edges at 1.25% to 11% all on reach's slope, P1 itself 0.954 in N and
  1.048 in S on a 5% band (904's notes); its edges being read again at 16,384 when 904 was made.
* **Study 178 at its bundle of 2026-11-28 08:20Z** (build 900): G73's push settled at 1,048,576 at 03:41Z; zone 1
  (S178-C15-G2302, frozen lattices) mapped at 08:19Z, 44 of 44 alike, 3 edges held at 16,384, 960 runs, 2.58
  core-hours over 25 hours, its last six laws' 15 minutes of runs queued 23.5 hours behind the push and the dex's
  65,536 (903's notes); its central law S178-C11-5e555264 on the N-push, to 262,144 (1,048,576 would ask 124 GB of a
  62.5 GB reach); zone 2 (S178-C15-G2320, set by degree on paper) begun at 08:19Z.
* **Study 178** (`/data/projects/GSD/178/main`, `study_178_design.json`, criterion `study_178_criterion.json`) runs
  on 893 since 2026-11-27 about 11:20Z. 177's dex of 19:33Z was read in at its start (C15) and checked: 192 laws
  confirmed, 1 unmatched, at 07:18Z; the first zone (S178-C15-G2302, 177's S176-C12-G100, G79's family) was chosen at
  once and searched from 07:19Z, its 28 laws within 0.1 alike to the centre. Under 892 G2302 was pushed to N=262,144
  (rule `memory_ceiling`). At 12:06Z the fleet was in the N-push on S178-C15-G73 (law 8addbb0c), its ladder again from
  64 in C17 on 16 seeds a rung, 262,144 under way on 16 workers; S178-C15-G133 next on the list. Its forecast then put
  1,048,576 on 6 workers at once from about 13:31Z and 4,194,304 on one worker, three seeds in three passes, from
  about 22:23Z, the push ending about 171 hours on (around 2026-12-04 15:20Z). **At the bundle of 14:28Z** (897's
  notes): 896 applied at 14:15Z; G73's 262,144 all 16 runs done and 8 read (the start cancelled the other 8 probes);
  1,048,576 bought with 8 seeds, 4 running at once at 9.0 to 9.4 GiB each, all resumed, the admission asking 10.1 GiB
  for a fifth with 6.3 GiB free; the forecast had promised 7 at once from the 6.8 GiB of a run cut short. **The push
  stops at 1,048,576 since 897** (15:47), so G73 ends there and G133 follows; the operator's check of 13:06 (a first
  worker on 4,194,304) is met only by a law pushed past it.
* **Study 177** (`/data/projects/GSD/177/main`) and its dex of 19:33Z (193 laws, 76 term sets, 26,366 chains) are the
  operator's; 178 read that dex in.
* **Studies 176 and 174** stopped or the operator's; their bundles were read at 881 and 865.
* **Open questions** (`docs/ROADMAP.md`, "Questions for the operator", and "Still open from 884 to 896"): the zone
  search's slots still idle while its members are read or its edges at 16,384; a size started before any run below it
  has finished; a topology probe; 176's standing controls.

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

* **Study 178** (887) runs on 904 at its bundle of 2026-11-28 13:46Z, mapping a zone each 20 to 40 minutes; 906
  applies to it with one restart of the fleet. **Study 179** (907) is designed and not started: it starts in a new
  folder with 178's newest dex in its `import/` (`docs/OPERATIONS.md`, "Starting study 179"), 178 stopped. Its mode is the flag `fleet_mode`, its push list and the N-push's
  ladder the focus state's `pushed`, `depth_now` and `campaigns.P` (`docs/ARCHITECTURE.md`, "The fleet's three
  modes", "A law pushed to the N limit").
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

* **902's to 907's pull requests** (#44 to #49): theirs to merge, in that order; 906 applied to study 178 with one
  restart of the fleet, or 178 stopped and study 179 started on 907 (`docs/OPERATIONS.md`, "Starting study 179").
* **Study 179's first bundles**, read by its criterion (`study_179_criterion.json`): `docs/ROADMAP.md`, "Next, in
  order", item 0.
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
