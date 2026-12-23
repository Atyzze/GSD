# Tools that left the tree

A tool goes here when nothing the gate, the operator's pages or another tool reads it and what it read is finished:
its section as `docs/TOOLS.md` held it, and the last build whose archive carries the file. To run one, take it from
that build's archive (`GSD<N>.tar.zst`, `tools/`). Chosen one by one (964's and 966's notes): most old tools carry
the instrument's known answers or a reader another reader builds on, and stay.

## Left at 966 (last in GSD965)

### tools/map_first_ten.py

Where a study's map starts (856): the laws of one or more bundles read together by `tools/catalogue_reading.py`
under the score in force, a law in two bundles keeping its higher score; the ten that score above 1 and whose law is
rebuilt exactly (from the bundle's ledger by its fingerprint, or from a study's design when given as `STUDY=path`),
by score, depth and id; and for each its partner, the nearest law of the same terms and dynamics, at least 0.001 away,
whose kind at 4,096 differs. It wrote `study_176_first_ten.json` from the two baseline bundles in two minutes.

    python3 tools/map_first_ten.py 174=<bundle> 175=<bundle> --write <file.json>


### tools/engine_diet.py

One seed of a law, each in a process of its own, on the installed Rust engine: its peak memory, its wall and processor
time, its moves a second and a digest of every chain (edges, energy, trajectory, the work counted), so two engines or
two builds are compared on the same seeds. `--engine` names the engine and its door: `rust` (in process, the
default), `rust:c_abi`, `c` (876), `asm` (877, for a law it covers). The laws are `anchor` (the sparse anchor law), `overlaps` (square and
triangle edge overlap) and `curvature` (Ollivier), grown from the eight starts of study 176's design. 875's notes hold
the rows it measured before and after the diet.

    python3 tools/engine_diet.py --law anchor --law overlaps --law curvature --n 65536 [--engine rust --engine c] [--seed 0] [--json <file>]

## Left at 1098 (last in GSD1097)

The readers of seven finished studies, each judged once on its own criterion. What they read is prior data since 989; their designs,
criteria and judged readings stay in `graph_scale_dynamics/resources/readings/`.

### tools/study_173_reading.py

Study 173's criterion read on a bundle (842, contract `gsd-study-173-reading-1`,
`resources/readings/study_173_criterion.json`): P1 to P12, each held, missed or not read, with what it read. P1 is
`tools/counters_reading.py`'s C1 and C2; P2 report 23's unresolved zero-temperature rungs; P3 the gates ledger's held
counts (only the six; a gate that only records holds nothing, and a law its budget stopped while it stood against the
law is named apart, 843), no fact gate before 1,024, and `cut`'s verdict on every decision that bought a larger size or a
longer chain for a law with a seed cut at that size; P4 the decisions at 1,024 and 4,096 replayed with the six gates
closed, the laws they would stop and how many of those went on, and the six's shares at the last decision; P5 and P6
the latest decisions' stops at 1,024 and 4,096; P7 the laws table's top sizes; P8 the over_budget stops; P9 the laws
with a seed cut at a size and decided a size up; P10 the scoring share of cut laws against the rest (the score's list
from report 28, the controls apart); P11 the scoring laws a judgment gate's tenth let on, each decision replayed with
the three closed; P12 the core-hours by size from the evidence. A study not done is read as a progress reading and
says so; a bundle of another study is a dry run (on 172's last bundle: 46 s, about 150 MB).

    python3 tools/study_173_reading.py <bundle or its folder> [--json <out>]

### tools/study_181_reading.py

Study 181's criterion read on a bundle (912, contract `gsd-study-181-reading-2` since 913 reads the two judges of a
910 bundle from each finished search's benchmark, where 912's said "0 of 0";
`graph_scale_dynamics/resources/readings/study_181_criterion.json`, P1 to P6), each prediction with whether it holds,
what was read and how: directly, by proxy, or not in a bundle. P1 the sync's minutes and the grouping after it
(`focus.json`, the check's laws and the grouping's time); P2 the candidate zones, the classes and the largest zone of
each of the three largest term sets; P3 a step's minutes from its purchase to its reading: directly where steps keep
`put_utc` and `read_utc` or a zone its `pace` (911), and on a bundle of 910, whose steps keep no time, by proxy, the
time from a search's start to its edges found over its longest line's steps; P4 the first search's steps and its
edges after them; P5 no decision in the search's campaign, no chain run twice there, no law either side of an edge in
the zone campaign (the decisions, chains and laws tables); P6 reported: where the fingerprint agrees with the curves,
the zones mapped, each search's candidate zone. It also says, for study 182's P1 and P2, at which places the laws of
the dex's top score were judged and which seeds the focus's seeds campaign ran. On study 180's bundle (909's loop) P1
and P2 hold and P3 to P5 fail, as they should: 40 minutes of steps, 313 decisions in the search's campaign, 8 of 8
edge laws in the zone campaign.

    python3 tools/study_181_reading.py <bundle or its .tar.zst> [--json <out>]

### tools/study_182_reading.py

Study 182's criterion read on a bundle (913, contract `gsd-study-182-reading-1`;
`graph_scale_dynamics/resources/readings/study_182_criterion.json`, P1 to P7), written and tested before the study
was designed, each prediction with whether it holds, fails or cannot be said yet. P1 the share of the dex's laws in
a class that keeps a lattice; P2 the zones offered to the search; P3 no zone stepped or mapped around a centre of a
parked class and no parked law on the push list (a centre read, classed and parked with no step is listed, not
failed); P4 the share of edges held at 16,384, judged from ten; P5 both judges' verdicts on the steps, and how often
the curves say alike where a start's condition differs; P6 the hours from the check's end to no zone left, and the
blind draw's graphs after (`focus.json`, `study.json`); P7, from report 28's values and the chains table through
`tools/conditions_reading.py`, any law that reads above a line from empty or random at 4,096 and still does at
16,384, each named. A bundle of a build before 913 carries no classes: P1 to P3 read "not yet".

### tools/study_183_reading.py

Study 183's criterion read on a bundle (916, contract `gsd-study-183-reading-1`;
`graph_scale_dynamics/resources/readings/study_183_criterion.json`, P1 to P8), each prediction with whether it
holds, fails or cannot be said yet, all from `focus.json` and, for the blind draw's graphs, `study.json`. P1 the
share of the laws not parked at 4,096 that are read at 16,384 before the first zone; P2 the zones offered once the
second size is read, against those the words of 4,096 alone gave; P3 the share of starts that change their word
between the two sizes; P4 the share of edges held at 16,384, judged from ten, and that every edge not held says
where it is or that its reading was given up; P5 the hours from the second size's start to the zoning saying it is
done, and the waits given up; P6 after the zones, the blind draw's graphs, the blind laws the scouts looked at and
the most laws pushed at once; P7 the universality classes against the central laws, and a class shared by two term
sets; P8 a lucky hit listed and pushed one size deeper. On a bundle of study 182 it reads P4 and P5 as failing, as
182 did.

    python3 tools/study_182_reading.py <bundle or its .tar.zst> [--json <out>]

### tools/study_184_reading.py

Study 184's criterion read on a bundle (927, contract `gsd-study-184-reading-1`;
`graph_scale_dynamics/resources/readings/study_184_criterion.json`, P1 to P9), written, tested and run on study
183's last bundle before the study was designed. From `focus.json`: P1 the dex's laws confirmed chain by chain
against the record, none denied, the laws the folder cannot run counted apart; P2 the laws read at 16,384; P3 the
zones offered; P4 the edges held at 16,384; P5 the hours to the zoning saying it is done, the waits given up and the
searches given up for failing; P6 whether the focus's step, or a part of it, ever failed, with the place (a bundle
written before 927 does not carry this and reads "not yet"); P9 what follows the zones. From `study.json` and each
campaign's `evidence/system.json`: P7 the share of the workers' time the fleet computed, P8 the share of its
core-hours in interrupted attempts. Beside them, not predicted: the central laws' classes, the lucky hits, the laws
it cannot run. On study 183's bundle of 2026-12-02T04:05Z it reads P5 and P8 as failing (the zoning not done after
14.3 hours; 33.3 of 200.1 core-hours interrupted) and P1 to P4 as holding.

    python3 tools/study_184_reading.py <bundle or its .tar.zst> [--json <out>]

### tools/study_185_reading.py

Study 185's criterion read on a bundle (931, contract `gsd-study-185-reading-1`;
`graph_scale_dynamics/resources/readings/study_185_criterion.json`, P1 to P9), 184's reader with its own P1 and P3.
P1 from `focus.json`: every zone of the dex the folder can run (`dex_groups.zones`) had one reading run here and
compared with the record (`register.verified`, or a law the check confirmed) before the first zone was chosen
(`dex_check.done_utc`), none read otherwise (each named with its zone and where), at least 95% to the bit; P3 the
zones offered, 18 to 30 (23 in study 184). P2 and P4 to P9 are 184's. Beside them, not predicted: what the
controller's other ticks failed, from the bundle's `ticks`.

    python3 tools/study_185_reading.py <bundle or its .tar.zst> [--json <out>]

### tools/study_187_reading.py

Study 187's criterion read on a bundle (contract `gsd-study-187-reading-2`;
`graph_scale_dynamics/resources/readings/study_187_criterion_4.json`, committed at 969: S1 to S3, then P1 to P11),
185's reader with the stabilization readings before it and three predictions of its own. Said first, from the dex
the folder writes (`--dex`) against the dex it read in (`--recorded`): **S1**, every chain run again under the same
execution the same to the bit (`study_compare.chains`); **S2**, each rung reading of chains the record also holds a
reading of the same to 12 digits as one the record holds (`rung_readings`: any reading of those very chains, since
a dex can list a reading of a campaign's longer runs under its shorter runs' chains); **S3**, every law read at 4,096
on the record's own numbers has the record's eight words, judged from ten laws, a law on other numbers counted as one
of the one reading's 19 (named in the criterion) or as another and not judged, a law held as recorded not read.
**P3**, the zones offered, 26 to 43 (33 in 186). **P10** from the bundle's `tables/chains.ndjson.gz`, `focus.json`
and `study.json`: every chain of a campaign of the study ran on a seed from 3, but in the two that verify the record
on its own seeds below 3 (`dex_check.campaign` and the verify campaign, `campaigns.V`); the standing controls'
campaign, known by its name, is said with its seeds and not judged. **P11** from `focus.json`'s zones against the zones of the study it is read against
(`--control`, 186's last bundle): of the edges 186 found itself at 4,096 and read again here, in the zones that read
the same class in both, at least 50% are the law's (`operations/seed_edges.py`), judged from twenty edges; a zone of
another class is said apart, and the edges the dex records are read beside, judging nothing (a dex keeps a zone's
first mapping). Without `--dex` and `--recorded` S1 to S3 are not judged; without `--control`, P11.

    python3 tools/study_187_reading.py <bundle or its .tar.zst> --recorded <186's dex> --dex <187's dex> \
        --control <186's last bundle> [--json <out>] [--judged <out>]

`--judged` (969) writes the judged reading (contract `gsd-study-187-judged-1`: the four files' names, the verdict,
every prediction as read) and refuses without all four files. The files, what is not a fault and what to do when a
prediction fails: `docs/agent/past/STUDY_187_READING.md`.

The dry run of 968, 186's last bundle read as if it were 187's (dex 185 its record, 185's bundle its control): S1
38,156 of 38,156 chains, S2 1,720 of 1,720 rung readings, S3 293 of 293 laws (22 on other numbers, not judged), P11
73 of 73 edges, beside it 39 of 71 of the dex's; P10 fails, as it must on seeds 0 to 2.

## Left at 1131 (last in GSD1130)

Readers of what is finished, chosen by 964's rule: nothing the gate, the operator's pages or another tool reads them. 172 is judged; the growth of a bundle and the lattices' cost
were questions of 838 and 842, asked of eight starts in one run; the shadow class reader's words were never taken up; and since 1123 a start is a run of its own, so there are no
islands to compare. The modules `research/class_shadow.py` and `research/islands_effect.py` and four test files left with them.

### tools/study_172_reading.py

Study 172's criterion read on a bundle in one command (836, contract `gsd-study-172-reading-1`, against
`graph_scale_dynamics/resources/readings/study_172_criterion.json`): R1 every decision replayed and the counters held
to what was recorded (`tools/counters_reading.py`), R2 report 23's ranked laws for an unresolved zero-temperature seed
after the ceiling, R3 the gates' ledger and how every law ended, R4 one die at 1,024 (each decision replayed with each
fact gate alone acting, so a law's gates are known; the share that went on, by one gate or two or more; and, on a
design with `one_die`, every law against its pick), R5 the share the three stopped at 1,024, R6 over_budget before
65,536, R7 the core-hours from each campaign's `evidence/system.json`. On another study's bundle it says so and reads
the same numbers as a dry run: on 171's progress bundle R4 and R7 fail, as separate dice and 1,000 unfinished laws
should. About 12 s there; exits 1 if an item fails. Since 842 it reads its decisions from a disk index
(`tools/decision_index.py`): 144 MB on 172's last bundle, where it held 1 GB.

    python3 tools/study_172_reading.py <bundle or its .tar.zst> [--json <out>]

### tools/bundle_growth.py

What grows with the study, measured on a bundle (838, contract `gsd-bundle-growth-1`; the roadmap's "What grows with
the study, measured on 172 before anything is built"): the bundle's bytes, each table's rows and bytes packed and
unpacked, each campaign part's bytes and report cycle, the controller's last pass (`evidence/system.json`), and each
reader's time and peak memory, each run as a child of its own (its `VmHWM`, read as it runs, so the figure is the reader's and not its parent's). Each quantity
is then carried to 10,000 and 100,000 laws: on a line through this bundle and an earlier one (`--against`, 171's
progress bundle by default, `tests/fixtures/bundle_growth_171.json`, measured at 838 on the sandbox: 1,005 laws,
the decisions table 134.8 MB unpacked, `counters_reading.py` 15 s and 470 MB at its peak), or, with no earlier one, in
proportion to the laws, an upper bound. A peak past the sandbox's 7 GB is marked. About a minute on 171's bundle.

    python3 tools/bundle_growth.py <bundle or its folder> [--against <earlier --json>] [--readers <name> ...|none] \
        [--json <out>] [--md <out>]

### tools/lattice_cost.py

What the six lattice starts cost above 4,096 (842, contract `gsd-lattice-cost-1`; the operator, 2026-11-21 19:52:
"that's the one I want to investigate more on for sure"), from the bundle's chains table, which carries each chain's
moves, accepted moves, work in the campaign's unit and seconds since 841. By size, the twins' work (the chains from
empty and from random) and the lattices', by start, and the lattice chains frozen there (no move accepted on any of the
law's seeds: no edge changed); from 4,096 on, the lattices' share of the work and of the engine's seconds; for each
scoring law, the share of its work above 4,096 its lattice chains took and whether a twin chain earned any of the
score's points. A bundle made before 841 has no chain's work, and the reader says so.

    python3 tools/lattice_cost.py <bundle or its folder> [--json <out>]

### tools/class_shadow.py

The class reader in shadow (1056, `graph_scale_dynamics/research/class_shadow.py`, `gsd-class-shadow-1`): a start the
class reader calls "another dimension" at 4,096 keeps the word only where its d_V moved by a quarter or less from 1,024
(every lattice of the calibration table does) and its reach grew as its d says (`law_score.scale_at`); otherwise it is
"unsettled" and the law's class key is read again. Says how many starts settle and why the rest do not, the laws that
change class key and the moves, the class keys and their behaviours under both readings. On the dex of
2026-12-11T14:56:19Z: 15 of 142 starts settle, 126 fail on d_V (which rises, median +0.51), 59 of 65 laws change key.

    python3 tools/class_shadow.py <dex> [--json <file>]    # 18 s

### tools/islands_effect.py

What running a seed's chains as islands changes (948, `research/islands_effect.py`, contract
`gsd-islands-effect-1`). From a study bundle it finds the seeds whose lattice chains were skipped because the chain
from empty reached the cap, picks some of each size, each of its own law, and runs each again in this tree twice,
tied and as islands, with the campaign's own policy from the study's design: whether tied it is the bundle's record
to the bit, whether as islands the recorded chains are the same, and which skipped chains now run, with what they
ended at. On 185's bundle, 60 seeds to 1,024 in nine minutes: `graph_scale_dynamics/resources/readings/islands_effect_1.json`.

    python3 tools/islands_effect.py <bundle> [--at-most 1024] [--per-size 4] [--engine rust] [--json <file>]

## Left on 2026-12-22 (last on `main` at aec0d38, build 1132)

The operator, 2026-12-22 21:51: what nothing uses "can all go". The tools of finished studies, each read once on a bundle whose
judged reading is committed; their sections and files are in git (`git show aec0d38:tools/<name>`,
`git show aec0d38:docs/TOOLS.md`) and in the archive of 1132. **Kept on purpose**, though finished or seldom run: the readers
`docs/agent/NEXT_BUILD.md` names for study 196's first bundle, the instrument's known answers, `outputs_of_a_law.py`, the paper's
readers, the engines' comparison (`zone_benchmark.py`), and what measures the ends of a class (`range_edges_reading.py`, `class_rules.py`).

| tool | what it read |
|---|---|
| `base_block_reading.py` | The laws whose chains read nothing on the base block |
| `calibrate_census_memory.py` | Each calibration family's census memory price |
| `class_compression.py` | A dex's zones named by their role and the lattices they keep |
| `cluster_reading.py` | Every law read at 1,024 on every chain it runs |
| `counters_reading.py` | The gates' counters read two ways on a study bundle |
| `coverage_reading.py` | How evenly a stratified blind study drew and ran its declared space, axis by axis within each stratum |
| `deep_reading.py` | The laws of a study that reached 65,536 nodes or more, and every start of those that hold, select or grow nothing |
| `d_s_error_check.py` | d_s's reported error judged against the spread of its readings over eight seeds |
| `dimension_reading.py` | A study's bundle read with the dimension test |
| `damaged_torus.py` | The lattice law from damaged tori |
| `mender_screen.py` | The parked keepers tested for mending |
| `healing_screen.py` | Every zone's central law ranked by what it heals |
| `healing_longer.py` | The laws that clear a damage, run longer and larger |
| `moves_of_the_starts.py` | Writes the list of every distinct move of the empty start and the six lattices, by size |
| `planted_control.py` | The planted control (923, contract gsd-planted-control-1; criterion graph_scale_dynamics/resources/readings/planted_control_criterion.json, C1 to C6, ... |
| `central_laws.py` | What every class's central law must hold |
| `seed_spread.py` | The seed spread read on a study's bundle |
| `own_space_healing.py` | The healing of a law's own space |
| `own_space_screen.py` | The healing of a law's own space read on a study's classes |
| `compression_prediction.py` | The behaviours' rules committed before study 192 is read |
| `early_gate.py` | The early gate replayed (1033, graph_scale_dynamics/research/early_gate.py, gsd-early-gate-1; the operator, 2026-12-09 20:03: "after enough hits, we ... |
| `class_reading.py` | Reading B of 945, what a class is |
| `class_anchors.py` | The class reader's anchors on the instrument's own known graphs |
| `class_audit.py` | The soundness of the classes on any dex |
| `data_audit.py` | The data of a study bundle and a dex as they stand |
| `reach_geometry.py` | Reading C of 945, can the moves reach a geometry |
| `richer_words.py` | What each start's word holds beside it, in shadow and deciding nothing |
| `shadow_classes.py` | Which classes would change if the words were read the shadow's way |
| `stopped_by_empty.py` | The laws of a bundle's study that stopped at a size their start from empty was not at rest at while another start was, each with the size and those ... |
| `certificate_audit.py` | The certificate audited on known answers |
| `study_188_reading.py` | Study 188 read against its criterion |
| `study_189_reading.py` | Study 189 read against its criterion |
| `study_190_reading.py` | Study 190 read against its criterion |
| `study_191_reading.py` | Study 191, the merge, read against its criterion |
| `study_192_reading.py` | Study 192, the default explore from empty, read against its criterion |
| `certified_census.py` | How much of a study the rule of 989 would have let through |
| `first_chunk_prices.py` | The ways to price a first chunk judged on what a study's laws cost |
| `held_lattice_exactness.py` | How near its exact lattice each lattice a study's laws held ends |
| `history_reading.py` | The laws whose starts end apart, by what keeps them apart, and every law whose lattice keeps its reach while changing up close |
| `holders_lowest_energy.py` | Where each law that holds a lattice |
| `holds_reading.py` | Which holds survive |
| `laws_of_a_bundle.py` | Every law of a study's bundle, whole |
| `perturb_reading.py` | Study 175's verdicts, read on its bundle |
| `small_world_reach.py` | The random reach the small-world rule assumes, read on known answers |
| `held_by_a_gate.py` | The laws a gate holds at one size, and which of them read something there |
| `top_laws_alike.py` | What the laws the score settles share, read on a study's bundle |
| `lexicon_reading.py` | Every law of a bundle against every known type |
| `phenotype_reading.py` | Every law's phenotype in a bundle |
| `dex_patterns.py` | What the laws of a dex are, read on a study bundle from the campaign that ran them again |
| `paper_keepers.py` | Which lattices a law keeps, read from its energy with no run |
| `pattern_scan.py` | What the readers do not look for |
| `probes_baseline.py` | Every probe's reading, to the last digit, on a wide set of small graphs, and what moved between two such files |
| `sample_reading.py` | What more laws buy |
| `seed_edges.py` | Each edge of a zone, found on one set of seeds, read against the same zone's edge found on another |
| `study_compare.py` | Study 186 read against study 185 |
| `proof_rehearsal.py` | 952's rehearsals of the proof run |
| `study_explorer.py` | A study bundle's front page, explorer, gate trees and advice, written for a bundle made without them |
| `trial_campaign_manager.py` | Whether the Campaigns page does what it says, against a real database |

Modules that left with them: `classes/known_answers.py`, `operations/paper_keepers.py`, `operations/seed_edges.py`, `research/certificate_audit.py`, `research/certificate_judged.py`, `research/certified_census.py`, `research/class_audit.py`, `research/data_audit.py`, `research/dimensional_cartography.py`, `research/flow_fitness.py`, `research/healing_longer.py`, `research/healing_screen.py`, `research/law_paths.py`, `research/probes_baseline.py`, `research/proof_rehearsal.py`, `research/reach_geometry.py`, `research/runaway_energy.py`, `research/small_world_reach.py`, `research/study_compare.py`. The proposer that steered its draws by what
earlier laws did (`services/proposer/main.py`, before the blind draw) left too: since 1125 every campaign declares a blind draw or a hand-fed list.

## Left with the numbered reports (2026-12-22 and 23, last on `main` at 3bf6206, build 1134)

The numbered reports (04, 05, 10, 14, 16, 22, 23, 25, 28), their pages in a bundle and the pause of the fleet that made
them left; the study is exported whole while the fleet runs on (`docs/ARCHITECTURE.md`, "The study bundle"). These tools
read a numbered report and left with them. A bundle that carries reports is read with the tree of its own build.

| tool | what it read |
|---|---|
| `starts_bundle.py` | Every law's starts, against what was decided for it |
| `score_list.py` | The score's list, every chain scored again from report 28 |
| `catalogue_reading.py` | Every law placed in the catalogue of behaviours |
| `pilot_reading.py` | A pilot's predictions K1 to K8 |
| `study_baseline.py` | A study law by law into one baseline |
| `budget_reading.py` | What the budgets in work did to a study |
| `cap_reading.py` | What a lower mean degree cap would cut |
| `disordered_reading.py` | Whether any chain reached a disordered geometry |
| `neutral_moves_check.py` | Whether a hold is the law's or the rounding's |
| `law_rows.py` | No command: every law as one row, for those readers |
| `report_audit.py` | What each report read, and what read it |
| `pilot_difference.py` | A study law by law against another on the same seeds; `two_runs.py` does it |

Modules that left with them: `operations/quiet_report.py`, `operations/report_cycle.py`, `operations/report_home.py`, `operations/report_session.py`, `reporting/chains_meeting_report.py`, `reporting/cycle_record.py`, `reporting/evidence.py`, `reporting/gate_trees_page.py`, `reporting/reset_rules_report.py`, `reporting/snapshot_transport.py`, `reporting/starts_decided.py`, `reporting/study_explorer.py`, `reporting/study_front.py`, `reporting/study_reading.py`, `research/advice.py`, `research/all_rung_lanes.py`, `research/analysis_queue_reading.py`, `research/census_cost_reading.py`, `research/classification_report.py`, `research/compute_by_regime.py`, `research/compute_efficiency.py`, `research/cost_model.py`, `research/curvature_reading.py`, `research/d_s_shape_reading.py`, `research/decision_engine_report.py`, `research/decision_explanation.py`, `research/degree_prediction_extended.py`, `research/density_coupling.py`, `research/every_law.py`, `research/family_classification.py`, `research/finds.py`, `research/graph_trickle.py`, `research/lane_reading.py`, `research/law_ledger.py`, `research/measured_anchors.py`, `research/outcome_ledger.py`, `research/phenotype_symbols.py`, `research/report_bundle.py`, `research/report_catalog.py`, `research/report_pipeline.py`, `research/snapshot_peers.py`, `research/snapshot_rows.py`, `research/stability_report_parts.py`, `research/survey_reports.py`, `services/api/reports_route.py`, `services/reporter/__init__.py`, `services/reporter/main.py`, `services/reporter/study_run.py`, `services/web/bundle_keeper.py`
