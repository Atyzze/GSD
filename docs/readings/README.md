# The readings in the tree

Every file in this folder, and what it is. The study bundles are the operator's and never in the tree; what was read
from them is, here, written by the tools named beside each file and committed as they wrote it; every criterion,
design and judged run is pinned by its hash in `tests/fixtures/committed_readings.json`
(`tests/unit/test_committed_readings_do_not_change.py`). Every criterion was committed before the run it judges.
`tests/unit/test_the_readings_are_indexed.py` fails when a file here is not named below (a name with `<utc>` in it
stands for every file of that pattern).

This folder keeps what people read, under 100 MB (the operator, 2026-11-03 14:23: "its our working/scratch pad folder
for on-going project-produced data"). Only what the instrument reads on known answers is here (the 2019 model's
readings left at 829, the operator, 2026-11-20 11:48: "we weren't using the budget yet, we also weren't using a modern
probes yet"; into `GSD_readings_archive_829.tar.zst`): no study's data before 169 (the operator, 2026-11-18 16:43: "ALL old data we want GONE"), and a pilot's reading
goes into the notes of the build that reads it. The finds register is made again after study A.

**The tree holds no list of laws** (the operator, 2026-12-23 12:25: "the project shouldnt contain laws, thats bias that doesnt belong in it, known laws are for in the dex ... the codebase itself should be as
data-agnostic as possible"). Twelve lists left that day: the laws of 194 and 195, the records of 185, 187 and 193, the holders of 175 and 176, and those the screens of 926 to 992 ran. They are in the
dexes and bundles they were taken from, and in git at c728379. `tests/contract/test_the_tree_holds_no_laws.py` names the few files with laws in them that wait for a place in the dex.

* **The inputs the code reads** (the criteria, the study design, the register of studies, the starts' references
  and known answers) are in `graph_scale_dynamics/resources/readings/`, found through
  `graph_scale_dynamics/resources/committed.py`; below each is written with that path. A path a spec recorded as
  `docs/readings/<name>` still finds it.

## The archives

The readings of the studies before 169, and the instrument's evidence read before the lock, left the tree between 714
and 829, each build sending what it took out as a readings archive beside the release (the 2019 model's in
`GSD_readings_archive_829.tar.zst`; the operator, 2026-11-16 10:37: "so that all data from older studies can be
completely discarded and taken out of our build archive"). A reading a historical passage names that is not here is
as it was in the build that held it. A tool no longer in `tools/` is in a tools archive sent beside its build.

## The register

* `graph_scale_dynamics/resources/readings/studies.json`: every study this tree can start (169 to 172), its
  question, design, size and the line its folder's notes begin with.
* `findings.json`: every finding the standing documents state (`docs/WHERE_WE_ARE.md`, `docs/RESEARCH_METHOD.md`),
  beside the files it rests on and the command that reads it again; since 784 the instrument's alone
  (`tests/unit/test_the_findings_manifest.py`).

## The instrument, on known answers

* The starts' known answers (602's eleven, written again for the eight starts at 819, `tools/starts_check.py`): its
  criterion, `graph_scale_dynamics/resources/readings/starts_known_answers_criterion.json`, committed before any case
  was read on seeds 0 to 2; the run against the calibration table's own references,
  `graph_scale_dynamics/resources/readings/starts_known_answers_judged.json` (8 of 11 cases pass; the three misses are
  the fcc start's fate at 1,024; it does not pass by its own rule).
* The structure rule's blind spot (read at 537, again on the final probes at 818, `tools/calibrate_structure.py
  --read-chained`): its criterion, `graph_scale_dynamics/resources/readings/chained_cubic_criterion.json`, committed
  before any graph was read; the reading, `graph_scale_dynamics/resources/readings/chained_cubic_judged.json`: random
  cubic graphs whose edges are chains of 100 to 1,000 and the families of known finite dimension, at 4,096 to 65,536
  nodes, through the rule and the three readings (the three readings refuse all 9 chained graphs; they accept 7 of 9
  families and do not read the two Sierpinski fractals at these sizes, so by its own rule it does not pass).
* The dimension test read again on the final probes (build 808, `tools/dimension_test.py --criterion`): its criterion,
  `graph_scale_dynamics/resources/readings/dimension_test_criterion_4.json`, committed 2026-11-19T17:53:00Z before any
  graph was read on analysis 5.3, 729's cases and frozen rule with held-out seeds 21 to 23; the training graphs as
  measured, `graph_scale_dynamics/resources/readings/dimension_test_4_training.json`, from which the dimension rule's
  calibration is read since 808; the held-out graphs, `graph_scale_dynamics/resources/readings/dimension_test_4_held_out.json`;
  and both judged, `graph_scale_dynamics/resources/readings/dimension_test_4_judged.json`, and as a page here,
  `dimension_test_4_judged.md` (every case on every seed).
* Every chain its own count (built at 780, read again on the certificate as 803 to 807 left it at 816,
  `tools/certificate_known_answers.py`): its criterion,
  `graph_scale_dynamics/resources/readings/certificate_known_answers_criterion_3.json`, 780's in today's names,
  committed before it was run; read and judged,
  `graph_scale_dynamics/resources/readings/certificate_known_answers_3_judged.json`, and as a page here,
  `certificate_known_answers_3_judged.md` (fit at 16 on 2 and 8 chains; not at 8; the count on the chain from empty
  alone certifies a rung with a starved chain 99.8% of the time).
* The curvature's known answers (built at 752, read again on the final code at 816,
  `tools/curvature_known_answers.py`): its criterion,
  `graph_scale_dynamics/resources/readings/curvature_known_answers_criterion_2.json`, 752's in today's names, committed
  before it was run; judged, `graph_scale_dynamics/resources/readings/curvature_known_answers_2_judged.json`, and as a
  page here, `curvature_known_answers_2_judged.md` (8 of 8 predictions right; not Ollivier's curvature where triangles
  share edges).

* The engines against exact Boltzmann measures (built at 753, read on the engines as 806 left them at 816,
  `tools/boltzmann_known_answers.py`): its criterion,
  `graph_scale_dynamics/resources/readings/boltzmann_known_answers_criterion_4.json`, committed before it was run;
  judged, `graph_scale_dynamics/resources/readings/boltzmann_known_answers_4_judged.json`, and as a page here,
  `boltzmann_known_answers_4_judged.md` (passes: 260 of 260 cells kept, 112 of 112 reached, the control at twice its
  energy refused in all four cells).
* Whether the moves and the budget reach a known graph from empty (the planted control, 923,
  `tools/planted_control.py`): its criterion, `graph_scale_dynamics/resources/readings/planted_control_criterion.json`,
  written before any of its seeds ran (its commit is a minute after the first runs began: 923's notes); the 53 runs
  as the tool wrote them, `graph_scale_dynamics/resources/readings/planted_control_1_runs.json`; judged,
  `graph_scale_dynamics/resources/readings/planted_control_1_judged.json`, and as a page here,
  `planted_control_1_judged.md` (neither the move set nor the probes fail: 53 of 53 targets recovered edge for edge
  in the moves counting gives, inside the survey's budget up to 1,024, where five runs of thirteen spent it all).
* What the lattice law does with a torus it is given damaged (924, `tools/damaged_torus.py`): its criterion,
  `graph_scale_dynamics/resources/readings/damaged_torus_criterion.json`, committed before any of its seeds ran; the 90
  runs as the tool wrote them, `graph_scale_dynamics/resources/readings/damaged_torus_1_runs.json`; judged,
  `graph_scale_dynamics/resources/readings/damaged_torus_1_judged.json`, and as a page here,
  `damaged_torus_1_judged.md` (it does not pass: seven of nine predictions hold, D1 and D8 fail on a torus caught a few
  edges from whole at beta 2; no damage from 1 in 256 up is mended by the law's own moves or by the local walk at
  any temperature, and the whole torus melts at beta 1).
* Whether the survey's moves can reach a geometry at all, reading C (945, `tools/reach_geometry.py`): its criterion,
  `graph_scale_dynamics/resources/readings/reach_geometry_criterion_1.json`, committed before any of its seeds ran;
  the 31 runs, `graph_scale_dynamics/resources/readings/reach_geometry_1_runs.json`; judged,
  `graph_scale_dynamics/resources/readings/reach_geometry_1_judged.json`, and as a page here,
  `reach_geometry_1_judged.md` (R3 fails, the rest hold: no arm brings P1's chain from empty to its lattice; a hundred
  times the sweeps reaches 0.78 of the torus's energy at 1,024 and 0.75 at 4,096, cooled to beta 8 0.83, 0.79 and
  0.73 at 16,384, and a cooling to beta 2 ends below the same sweeps at beta 2).
* What running a seed's chains as islands changes (948, its tool archived at 1131): on 60 of the 2,819 seeds of
  study 185 to 1,024 whose lattice chains were skipped when the chain from empty reached the cap, run again in the
  sandbox, `graph_scale_dynamics/resources/readings/islands_effect_1.json` (every seed tied is its record to the bit;
  as islands both twins are the same and all 360 skipped chains run).
* The class reader on dex 185 (949, `tools/class_reader.py`),
  `graph_scale_dynamics/resources/readings/class_reader_185.json`: 315 laws in 117 classes, 315 of 315 keeping their
  916 class and no class holding two; no law moved under 30 random orders; 0.39% of law pairs moved by noise.
* The class reader's anchors on the instrument's known graphs (949, `tools/class_anchors.py`): its criterion,
  `graph_scale_dynamics/resources/readings/class_anchors_criterion_1.json`, committed before any cell was read;
  judged, `graph_scale_dynamics/resources/readings/class_anchors_1_judged.json` (A1 fails on 14 of 720 lattice cells
  from 4,096, 12 of them D4's, each left unanchored and none at another dimension; A2 and A3 hold: no random graph,
  tree, fractal or hyperbolic graph anchors).
* What a class is, reading B (945, `tools/class_reading.py`): its criterion,
  `graph_scale_dynamics/resources/readings/class_reading_criterion_1.json`, committed after the sandbox preview it
  names; judged on study 185's bundle and dex 185, `graph_scale_dynamics/resources/readings/class_reading_1_judged.json`,
  and as a page here, `class_reading_1_judged.md` (B5 fails, the rest hold: the paper and the law's terms predict 79
  to 83% of each start's word, every start adds to the other seven, the outcomes are grouped anchored, and the class
  949 reads is the eight settled words, the outcomes moving eight times the law pairs under noise).
* Study 186, the overhaul's proof run (952): its design `graph_scale_dynamics/resources/readings/study_186_design.json` and its criteria, each committed
  before 186 starts and the later superseding the earlier: `graph_scale_dynamics/resources/readings/study_186_criterion.json`,
  `graph_scale_dynamics/resources/readings/study_186_criterion_2.json` and `graph_scale_dynamics/resources/readings/study_186_criterion_3.json`, the one `tools/study_compare.py` reads (every
  run both hold, floats to 12 digits). 935's design for 186 is `graph_scale_dynamics/resources/readings/study_187_design.json` with
  `graph_scale_dynamics/resources/readings/study_187_criterion.json`, renumbered at 952, superseded by `graph_scale_dynamics/resources/readings/study_187_criterion_2.json` (957, read against 186) and `graph_scale_dynamics/resources/readings/study_187_criterion_3.json` (968: the stabilization first, S1 to S3; P11 against the edges 186 found itself) and `graph_scale_dynamics/resources/readings/study_187_criterion_4.json` (969, committed before 187's second start: P10 worded for the campaigns a 187 has). The rehearsals (`tools/proof_rehearsal.py`): rehearsal 1 of 20
  laws of dex 185, `graph_scale_dynamics/resources/readings/proof_rehearsal_criterion_1.json` and `graph_scale_dynamics/resources/readings/proof_rehearsal_1_judged.json` (R1 fails on 5 of
  200 runs, R2 on 8 of 60 rungs within 1.8e-15), 944 reading the 13 alike in
  `graph_scale_dynamics/resources/readings/proof_rehearsal_1_control_944.json`, and its seeds run twice read again each against its own record in
  `graph_scale_dynamics/resources/readings/proof_rehearsal_1_again_judged.json` (201 of 209 runs); rehearsal 2 of the 10 laws whose runs 185 made itself,
  `graph_scale_dynamics/resources/readings/proof_rehearsal_criterion_2.json`, `graph_scale_dynamics/resources/readings/proof_rehearsal_2_judged.json` (R1 fails on its 6 seeds run twice) and
  `graph_scale_dynamics/resources/readings/proof_rehearsal_2_again_judged.json` (whole: 106 of 106 runs to the bit, 30 of 30 rungs).
* Study 186 judged whole (959, `tools/study_compare.py` and `tools/proof_rehearsal.py --longer`), on its last bundle
  and dex taken before either press, against 185's bundle and the dex 185 186 read in (the criterion's dex read too):
  `graph_scale_dynamics/resources/readings/study_186_judged.json` (P1 and P4 hold, P2, P3 and P5 fail, every start,
  law and zone apart named by the reading behind it, and the record's longer chains of the two laws 186 never ran
  them for run again; no build moved any).
* Study 185's record (945, `tools/study_record.py`), the reference 186 is read against: every law of dex 185 with its
  words at 4,096 and 16,384 and its scheme 916 class, and every zone,
  a list that left the tree.
* Whether the dex's parked keepers mend a lattice or only keep one that is whole (926, `tools/mender_screen.py`):
  the laws the dex of study 183 classes as keeping a lattice, each with the lattices it keeps,
  a list that left the tree, written from the operator's dex before the
  criterion; its criterion, `graph_scale_dynamics/resources/readings/mender_screen_criterion.json`, committed before
  any of its seeds ran; the 528 runs as the tool wrote them,
  `graph_scale_dynamics/resources/readings/mender_screen_1_runs.json`; judged,
  `graph_scale_dynamics/resources/readings/mender_screen_1_judged.json`, and as a page here,
  `mender_screen_1_judged.md` (passes: none of 175 pairs mends; 3 clear the edges put in, 11 ease, 84 spread and 77
  lose more than half of their lattice to a damage of 1 edge in 256).
* Which zone's central law heals a lattice, and how they rank (940, `tools/healing_screen.py`): every zone's central
  law of study 185's dex, a list that left the tree, written from the
  operator's dex before the criterion; its criterion,
  `graph_scale_dynamics/resources/readings/healing_screen_criterion.json`, committed before any of its seeds ran; the
  813 runs as the tool wrote them, `graph_scale_dynamics/resources/readings/healing_screen_1_runs.json`; judged,
  `graph_scale_dynamics/resources/readings/healing_screen_1_judged.json`, and as a page here,
  `healing_screen_1_judged.md` (does not pass: H3 and H6 fail. None of 45 laws mends any of the six lattices at 1 in
  256 or 1 in 16; 22 pairs clear, 7 of them ending nearer the lattice than the damage put them, and one law,
  S184-Z21-G0, clears both the square and the bcc lattice so; two laws keep all six lattices whole and heal none).
* The laws that clear a damage, run longer and larger (941, `tools/healing_longer.py`): the nine pairs of a law and a
  lattice that 940 and 926 found clearing a damage, a list that left the tree;
  its criterion, `graph_scale_dynamics/resources/readings/healing_longer_criterion.json`, committed before any of its
  seeds ran; the 90 runs, `graph_scale_dynamics/resources/readings/healing_longer_1_runs.json`; judged,
  `graph_scale_dynamics/resources/readings/healing_longer_1_judged.json`, and as a page here,
  `healing_longer_1_judged.md` (does not pass: K3, K4 and K6 fail, K1 is not read. None of the 56 cells read mends; of
  eight pairs that cleared a light damage at 250 sweeps, three still clear it at 2,500 and two in every arm,
  S184-Z21-G0 on bcc and S182-C5-G571 on square).
* Which lattices a law can tell from a random graph (built at 757, read again on the final code at 816,
  `tools/start_admission.py`): its criterion, `graph_scale_dynamics/resources/readings/start_admission_criterion_2.json`,
  757's in today's names, committed before it was run; judged,
  `graph_scale_dynamics/resources/readings/start_admission_2_judged.json`, and as a page here,
  `start_admission_2_judged.md` (six of eight lattices admitted, the honeycomb and the diamond lattice told by no term;
  one term list of eight not as expected, the triangular lattice's induced squares).
* What settles means for the score, and the 5th band (built at 783, judged again on the final probes at 817,
  `tools/score_known_answers.py`): its criterion,
  `graph_scale_dynamics/resources/readings/score_known_answers_criterion_3.json`, committed before any structure was
  read, the margins' rule since 783 with seventeen structures on seeds 51 to 53; the structures as read,
  `graph_scale_dynamics/resources/readings/score_known_answers_3_measured.json`; judged,
  `graph_scale_dynamics/resources/readings/score_known_answers_3_judged.json`, and as a page here,
  `score_known_answers_3_judged.md` (passes: K1 72 of 72, K2 15 of 15, K3 20 of 20, K4 16 of 16). The margins the score
  reads, `resources/calibration/score_margins.json`, are this rule's on the installed table. The score's lists are read
  from a pilot's own bundle (`tools/score_list.py`), not kept here.
* The score's rules of 846, in force since 848 (`observability/law_score.py`, `tools/score_known_answers.py`): counted seeds, a piece of
  half the graph, a step whose reach grows as the dimension read and, in criterion 5, whose next step does not break
  it. Criterion 4, `graph_scale_dynamics/resources/readings/score_known_answers_criterion_4.json`, committed before any
  crossover was built or read, on seeds 51 to 53: its rows `graph_scale_dynamics/resources/readings/score_known_answers_4_measured.json`, judged
  `graph_scale_dynamics/resources/readings/score_known_answers_4_judged.json`, and as a page here, `score_known_answers_4_judged.md` (misses S1 on strips that
  are lines, its prediction wrong, and S2 on a tree). Criterion 5, `graph_scale_dynamics/resources/readings/score_known_answers_criterion_5.json`, written fresh
  before any of its structures was read, on seeds 61 to 63: `graph_scale_dynamics/resources/readings/score_known_answers_5_measured.json`, judged
  `graph_scale_dynamics/resources/readings/score_known_answers_5_judged.json`, and as a page here, `score_known_answers_5_judged.md` (K1 to K4, S1 and S3
  hold; S2 misses on trees of long paths, which the score before it settled alike). Its reach rule is the `reach`
  block of `resources/calibration/score_margins.json`; the operator put it in force at 848.
* The calibration table measured on 801, judged against the criterion committed before its zip was seen (802,
  `graph_scale_dynamics/resources/readings/table_known_answers_criterion.json`, 2026-11-19 00:02Z): it passes, every
  held cell within its band and every family without a dimension refused from 4,096 nodes,
  `graph_scale_dynamics/resources/readings/table_known_answers_judged.json` (`tools/table_known_answers.py`) and as a
  page here, `table_known_answers_judged.md`. The table's holds are made from it, by its rule
  (`graph_scale_dynamics/resources/calibration/table_rule_2.json`).
* The certificate audited on known answers (992, `tools/certificate_audit.py`): its criterion,
  `graph_scale_dynamics/resources/readings/certificate_audit_criterion_1.json`, committed at 2026-12-07 00:05Z before
  any of its runs; 187's laws it drew, a list that left the tree; its runs,
  `graph_scale_dynamics/resources/readings/certificate_audit_1_runs.json`; judged as a page here,
  `certificate_audit_1_judged.md` (C10 too strict: a law with an exact answer certified in 8 runs of 54 with each
  chain's samples counted over the last chunk, 37 of 54 over the late run, the rule since 992; R5 not borne out).
  Judged again under 993's split from the chains' own spread: its runs,
  `graph_scale_dynamics/resources/readings/certificate_audit_2_runs.json`, and as a page here,
  `certificate_audit_2_judged.md` (47 of 54, none refused for structure; the drift widened by its own correlation time
  certified no more, and is not the rule).
* Study 188, blind from an empty register (996): its design,
  `graph_scale_dynamics/resources/readings/study_188_design.json` (187's on four new search seeds drawn at
  2026-12-07T05:02:34Z, no dex read in at its start), and its criterion,
  `graph_scale_dynamics/resources/readings/study_188_criterion.json`, committed at 05:05:45Z before any start of 188,
  the sandbox's included: P1 to P6 read by `tools/study_188_reading.py` against 187's census
  (`graph_scale_dynamics/resources/readings/study_187_certified_census.json`), run dry on 187's last bundle first.

## The code's other inputs

* The pilots' designs and criteria, each committed before its first start (813, 820, 827 revised on 828 before
  any start, and 835): `graph_scale_dynamics/resources/readings/study_169_design.json`, `graph_scale_dynamics/resources/readings/study_169_criterion.json`, `graph_scale_dynamics/resources/readings/study_170_design.json`,
  `graph_scale_dynamics/resources/readings/study_170_criterion.json`, `graph_scale_dynamics/resources/readings/study_171_design.json`, `graph_scale_dynamics/resources/readings/study_171_criterion.json`,
  `graph_scale_dynamics/resources/readings/study_172_design.json` and `graph_scale_dynamics/resources/readings/study_172_criterion.json`; and what the study's
  counters were read for on 170's bundle (831, `tools/counters_reading.py`), `graph_scale_dynamics/resources/readings/study_counters_criterion.json`.
* The certificate's and the probes' fixes before the lock, each judged against a criterion committed first: d_s's
  error the spread of its own probes (800), `graph_scale_dynamics/resources/readings/d_s_error_criterion.json` and `graph_scale_dynamics/resources/readings/d_s_error_judged.json`; the
  certificate's items (803), `graph_scale_dynamics/resources/readings/certificate_fixes_criterion.json` and `graph_scale_dynamics/resources/readings/certificate_fixes_judged.json`; a seed frozen
  two chunks running (804), `graph_scale_dynamics/resources/readings/frozen_early_end_criterion.json` and `graph_scale_dynamics/resources/readings/frozen_early_end_judged.json`; no early end by
  a chain's late descent (807), `graph_scale_dynamics/resources/readings/descent_early_end_criterion.json` and `graph_scale_dynamics/resources/readings/descent_early_end_judged.json`; a pass at
  the cap ends the run (807), `graph_scale_dynamics/resources/readings/cap_pass_criterion.json` and `graph_scale_dynamics/resources/readings/cap_pass_judged.json`.
* `graph_scale_dynamics/resources/readings/work_unit_fit.json`: the engines' work unit, fitted once on sandbox seeds (806, `tools/work_unit_fit.py`).
* The controls' criteria the fleet judges its control campaigns by:
  `graph_scale_dynamics/resources/readings/controls_criterion_2.json` (the standing controls),
  `graph_scale_dynamics/resources/readings/controls_criterion_3.json` (the growth controls),
  `graph_scale_dynamics/resources/readings/positive_control_criterion.json` (the positive control).
* `graph_scale_dynamics/resources/readings/predictor_l2_criterion.json`: the degree predictor's criterion.
* `graph_scale_dynamics/resources/readings/still_lattice_criterion_1.json` (850): whether a lattice chain called still at
  1,024 or 4,096 stays still and never hides a made law, committed before the bundle that judges it; the still lattice
  scores lowest in the score in force only if it passes (`tools/catalogue_reading.py`).
* `graph_scale_dynamics/resources/readings/still_lattice_judged_1.json` (854): that criterion judged on study 174's
  bundle of 2026-11-24 14:22Z: it passes (89 of 89 still chains at 1,024 and 39 of 39 at 4,096 still at every deeper
  size; no made or ring law called still early; 64 of 83 scoring laws still), with the frozen call's miss beside it.
  It put the still lattice at 1 in the score in force at 856 (gsd-law-score-9).
* `graph_scale_dynamics/resources/readings/small_world_criterion_1.json` (856): whether a law the catalogue calls a
  small world at one size is never made at a deeper one, and whether H31's region is one kind; its two numbers chosen
  on the baseline bundles and committed before the next bundle judges it (`tools/catalogue_reading.py`); the random
  reach it assumes is read by `tools/small_world_reach.py`.
* `graph_scale_dynamics/resources/readings/study_176_design.json` and `graph_scale_dynamics/resources/readings/study_176_criterion.json`
  (865, replacing 856's, which never ran): study 176, A's ten blind batches, the focus from its start and a seeded
  campaign filled from bundles, its criterion committed before its first start.
* `graph_scale_dynamics/resources/readings/study_174_run_on.json` (864): the 193 laws `starts_alike` holds at 16,384 in
  174's bundle of 2026-11-25 09:59Z, each classed by the best reading of its starts there, and the 40 that read
  something, all lines or rings, which the Map page's "run them on" names (`tools/held_by_a_gate.py`).

## Outside this folder

The papers used are cited by arXiv id and the version read in `docs/RESEARCH_METHOD.md`, "The papers read", and
not kept in the tree, which is public. `calibration/seed_table.json`, the calibration table a host starts from (its
`calibration/probe_calibration.json` is the one in force, host state); `docs/origins/`, the operator's first models.
* `docs/readings/race_1_judged.md` (1151): six ways of running `a283415b` and `ad81c988` at N=64 to their ends, the same 30
  seeds each, read by the rule committed before (`graph_scale_dynamics/resources/readings/race_1_criterion.json`; its rows
  and table lie beside it): copies at several temperatures 1.5 times sooner than the quiet engine for the first law, turned links
  with them 48 times for the second. `docs/readings/race_2_judged.md` (1151): eight ways beside the sheet engine, on the same seeds
  (`graph_scale_dynamics/resources/readings/race_2_criterion.json`): nothing sooner than it for the first law, turned and tempered 3.8 times for the second.
* `docs/readings/temperature_1_judged.md` (207): at which steady temperature `a283415b` comes soonest to its closed sheet and stays, at N=64, 128 and 256, and whether one that changes along the
  run is sooner; judged by `graph_scale_dynamics/resources/readings/temperature_1_criterion.json`, committed before its runs. Its figures: `temperature_1_map.png`, `temperature_1_profiles.png`. Its rows, what was run
  and the judgement lie beside the criterion.
