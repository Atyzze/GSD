# The measurement register

Written by `tools/measurement_register.py page --write` from `graph_scale_dynamics/resources/register/measurement_register.json` (gsd-measurement-register-4, since 1050); the file is the register, this page shows it. What the register is and how an entry is added: `docs/roadmap/measurements/measurement_register.md`.

**Read on one graph**: an entry's reader of one graph alone: the function called as reader(N, edges[, seed, name]) on a final graph from the graph archive (`tools/graph_archive.py read`), and the keys of its answer that are the entry's; none where the entry reads the run, the law or many runs, not an end state.

## Metrics (24)

An exact value computed from a graph, a run's record or a set of seeds; its definition is the whole story.

| Name | Definition | Reference | Values it owns | Vote | Directed graphs | Read on one graph | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| nodes and edges | N and the number of edges E of the chain's final state, and the most edges it held on its way | `graph_scale_dynamics/measurements/structure_census.py::census`, `graph_scale_dynamics/domain/names.py::DIGEST` | `edges`, `final_edges`, `peak_edges` | none | carries over unchanged | `structure_census.py::census`: `n`, `edges` | built |
| mean degree | 2E / N of the final state, its standard error over seeds, and its largest on the way | `graph_scale_dynamics/measurements/analysis.py::health_metrics` | `mean_degree`, `mean_degree_se`, `final_mean_degree`, `peak_mean_degree` | none | needs a directed version |  | built |
| components, largest component | the connected pieces and the share of the graph the largest holds | `graph_scale_dynamics/measurements/structure_census.py::components`, `graph_scale_dynamics/measurements/structure_census.py::largest_component` | `connected_fraction`, `connected_fraction_se`, `giant_fraction` | none | needs a directed version | `structure_census.py::census`: `components.count`, `largest_component.size`, `largest_component.edges` | built |
| the piece the score reads | the largest component holds at least 4,096 nodes and at least half the graph | `graph_scale_dynamics/observability/law_score.py::piece_holds`, `graph_scale_dynamics/observability/law_score.py::CONNECTED_AT_LEAST` |  | score | needs a directed version |  | built |
| degree histogram, assortativity | how many nodes have each degree; the correlation of degrees across edges | `graph_scale_dynamics/measurements/structure_census.py::_assortativity` | `max_degree` | none | needs a directed version | `structure_census.py::census`: `degree_histogram`, `assortativity` | built |
| degeneracy, k-core | the largest k with a non-empty k-core, each node's core number to 262,144 nodes, and the share of the largest piece in its 2-core | `graph_scale_dynamics/measurements/structure_census.py::_core_numbers`, `graph_scale_dynamics/measurements/estimators.py::graph_structure_metrics` | `two_core_fraction`, `two_core_fraction_se` | none | undirected only | `structure_census.py::census`: `k_core.degeneracy`, `k_core.profile` | built |
| cycle rank | edges minus nodes plus 1 on the largest component: its independent cycles | `graph_scale_dynamics/measurements/structure_census.py::cycle_rank` |  | none | needs a directed version | `structure_census.py::census`: `largest_component.cycle_rank` | built |
| triangles, squares, cliques | the triangle count; 4-cycles and the largest clique to 262,144 nodes; K4 and K5 counts | `graph_scale_dynamics/measurements/structure_census.py::triangles`, `graph_scale_dynamics/measurements/structure_census.py::k4`, `graph_scale_dynamics/measurements/structure_census.py::k5`, `graph_scale_dynamics/measurements/structure_census.py::largest_clique`, `graph_scale_dynamics/measurements/structure_census.py::_squares` |  | none | needs a directed version | `structure_census.py::census`: `cliques.triangles`, `squares`, `cliques.k4`, `cliques.k5`, `cliques.largest_clique` | built |
| clustering | the share of a node's pairs of neighbours that are neighbours, the mean over nodes | `graph_scale_dynamics/measurements/analysis.py::health_metrics` | `clustering`, `clustering_se` | none | needs a directed version |  | built |
| diameter | a lower and an upper bound from four eccentricity sweeps; flagged where it grows as log N | `graph_scale_dynamics/measurements/structure_census.py::diameter`, `graph_scale_dynamics/measurements/structure_census.py::_eccentricity_sweep`, `graph_scale_dynamics/measurements/structure_census.py::log_diameter_state` | `log_diameter_flags` | none | needs a directed version | `structure_census.py::census`: `largest_component.diameter` | built |
| spectral gap | 1 minus the second eigenvalue of the normalized adjacency on the 2-core, by Lanczos, to 65,536 nodes | `graph_scale_dynamics/measurements/structure_census.py::_spectral_gap`, `graph_scale_dynamics/measurements/structure_census.py::CENSUS_CONTRACT` |  | none | undirected only | `structure_census.py::census`: `largest_component.spectral_gap.value` | built |
| half-volume radius | the median over three sources of the distance within which half the component lies; a start's reach | `graph_scale_dynamics/measurements/structure_census.py::_half_volume_radius` | `half_volume_radius`, `half_volume_radius_se`, `reach` | none | needs a directed version | `structure_census.py::census`: `largest_component.spectral_gap.half_volume_radius` | built |
| edge curvature | per edge, the exact combinatorial Ollivier-Ricci form from its triangles, squares and pentagons and its end degrees; summarized as mean, median, quartiles and signed shares | `graph_scale_dynamics/measurements/curvature_probe.py::read`, `graph_scale_dynamics/engine/engine.py::scaled_curvature` |  | none | undirected only | `curvature_probe.py::read`: `mean`, `median`, `positive_share`, `negative_share` | built |
| energy | the law's energy of a configuration | `graph_scale_dynamics/engine/engine.py::configuration_energy` |  | none | needs a directed version |  | built |
| the run's digest | how the run ended, its moves and accepted moves, its work in the engine's unit and the six counts that unit weighs, and whether it ended at the degree cap | `graph_scale_dynamics/domain/names.py::DIGEST`, `graph_scale_dynamics/operations/dex.py::RUN_AGAIN` | `termination`, `moves`, `accepted_moves`, `work_units`, `work_parts`, `changes`, `entries`, `evaluations`, `lists`, `tests`, `ended_at_cap` | none | carries over unchanged |  | built |
| the final graph's name | the sha256 of a chain's final edge list, each edge written lower node first, sorted, as little-endian 64-bit pairs: the run's record carries it whole (chain-record-4), the graph archive files the graph under it, and the dex names an archived graph by its first 16 hex digits | `graph_scale_dynamics/artifact_store/chain_record.py::graph_digest`, `graph_scale_dynamics/artifact_store/graph_archive.py::sha_of`, `graph_scale_dynamics/operations/graph_keep.py::NAME_HEX` | `final_graph` | none | needs a directed version |  | built, 1051 |
| the run's cost | a seed's seconds in the engine, its wall and processor seconds, and the most memory the operating system saw it hold; since 1065 a chain's seconds in a study's tables are every chunk it ran, summed as the run sums them, where a chain that ended in an earlier chunk had read 0 s from its last one | `graph_scale_dynamics/operations/rows.py::runs` | `seconds`, `wall_seconds`, `user_cpu_seconds`, `seed_peak_memory_bytes` | none | carries over unchanged |  | built |
| moves by sign | every move counted by the sign of its energy change: down, flat or up | `graph_scale_dynamics/engine/engine.py::ACCOUNTING_SIGNS` |  | none | carries over unchanged |  | built |
| moved, still | the median over seeds of accepted moves per final edge; a lattice chain still when its mean degree stays within 5% of its lattice's and moved is at most 0.05 | `graph_scale_dynamics/observability/two_chains.py::accepted_moves_of`, `graph_scale_dynamics/observability/law_score.py::moved_of`, `graph_scale_dynamics/observability/law_score.py::still_at` |  | score | carries over unchanged |  | built |
| effective samples | a chain's independent samples over its late run, as the certificate counts them | `graph_scale_dynamics/scaleflow/equilibration.py::CERT_ESS_LOW` | `effective_samples`, `effective_samples_se` | bucket | carries over unchanged |  | built |
| seed spread | for a readout X read on k seeds of a law at size N: s, the standard deviation over the seeds (k - 1 in the denominator), and r = s / \|mean\|; a rung row carries each start's [s, r, k] (`spread`), the dex only the k that differ from the rung's seeds (`spread_seeds`, s being its se times the root of k); for a probe also s over the root mean square of the seeds' own errors; the check reads the slope of log s (log r for a count that grows with N) on log N over a law's last sizes, a slope at zero or above a red flag to research, not a verdict | `graph_scale_dynamics/observability/seed_spread.py::spread`, `graph_scale_dynamics/observability/seed_spread.py::of_summary`, `graph_scale_dynamics/observability/seed_spread.py::trend`, `graph_scale_dynamics/observability/seed_spread.py::in_errors` | `spread`, `spread_seeds` | none | carries over unchanged |  | built, 1052 |
| the course of a run | the cheap metrics of the twin starts' graphs (empty and given) read at each chunk's end, the run's length having doubled or more: edges, the largest degree, components, the largest component's share and cycle rank, the assortativity, and to 16,384 nodes the diameter's bounds; past 65,536 nodes the edges alone. Carried in the run's compact evidence, in the bundle's chain rows from 4,096 nodes, and since 1063 in the dex's chain rows; a resumed run keeps the points it had read | `graph_scale_dynamics/observability/course.py::at_the_chunk`, `graph_scale_dynamics/observability/course.py::metrics_of`, `graph_scale_dynamics/observability/course.py::of_chain` | `course` | none | needs a directed version | `course.py::metrics_of`: `edges`, `max_degree`, `components`, `giant`, `cycle_rank`, `assortativity` | built, 1053 |
| the last doubling of a run | for each cell, a law at a size from one start over three seeds or more, each certified and off the cap, whose course ends on an exact doubling at the chain's end: frozen where not one edge changed in any seed over the last doubling, the same way where every seed's mean degree moved up or every seed's down, past its seeds where the mean move is more than twice the standard error of the seeds' mean degree at the end; and each probe read at both ends of the doubling from 1,024 nodes. Read from a bundle or a dex; the dex's write counts it by size | `graph_scale_dynamics/observability/doubling.py::reading`, `graph_scale_dynamics/observability/doubling.py::of_dex`, `tools/doubling_reading.py::main` | `doubling` | none | needs a directed version |  | built, 1063 |
| when the starts came to rest | for each seed of a law at a size: the sweeps from which each start stayed at rest to its run's end (none where it never did), every check with the share of its whole descent the start that fell most was still falling, and how the seed ended; and the widest energy gap a node between the start from empty and any other, the seeds' median at 37 points evenly spaced on log(1 + sweeps). What the law page draws of a run, kept on every reading so a dex read in draws it too | `graph_scale_dynamics/observability/rung_run.py::of_seed`, `graph_scale_dynamics/observability/rung_run.py::gap_of`, `graph_scale_dynamics/observability/rung_run.py::of_rows` | `over_run` | none | carries over unchanged |  | built, 1095 |

## Probes (7)

An estimator whose reading means something only once checked against graphs whose answer is known.

| Name | Definition | Reference | Values it owns | Vote | Directed graphs | Read on one graph | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ball growth | how the mean ball around a source grows with radius: a power law, exponential, undecided or uneven; decides whether any probe reads, and flags a small world | `graph_scale_dynamics/measurements/estimators.py::growth_of_the_balls` | `exponential_growth_flags`, `small_world_fraction`, `small_world_fraction_top` | bucket | needs a directed version | `one_shot.py::chain_probes`: `small_world`, `log_diameter_flag` | built |
| d_V | volume dimension: the slope of log mean ball size on log(r + 1/2) over the upper half of its window | `graph_scale_dynamics/measurements/estimators.py::fit_dh` | `d_V`, `d_V_se`, `d_V_valid_fraction`, `d_V_n`, `d_v`, `d_v_se` | score | needs a directed version | `one_shot.py::chain_probes`: `d_V` | built |
| d_s | spectral dimension: twice the slope of the random walk's return probability on log time, over the latest third of its usable times | `graph_scale_dynamics/measurements/estimators.py::fit_ds` | `d_s`, `d_s_se`, `d_s_valid_fraction`, `d_s_n` | score | undirected only | `one_shot.py::chain_probes`: `d_s` | built |
| d_B | box dimension: the slope of log box count on log box width, three greedy covers a radius | `graph_scale_dynamics/measurements/box_covering.py::box_covering_dimension` | `d_B`, `d_B_se`, `d_B_valid_fraction`, `d_B_n`, `d_b`, `d_b_se` | score | needs a directed version | `one_shot.py::chain_probes`: `d_B` | built |
| d_w | walk dimension: the walker's mean squared distance on time on log scales, 16 walks from 48 sources | `graph_scale_dynamics/measurements/walk_dimension.py::walk_dimension` | `d_w`, `d_w_se`, `d_w_valid_fraction`, `d_w_n` | score | undirected only | `one_shot.py::chain_probes`: `d_w` | built |
| the four probes along the run | the four probes read at the checks before the last, while their cost stays within a quarter of the run's work, with the stretches where they agree | `graph_scale_dynamics/observability/along.py::along_of`, `graph_scale_dynamics/observability/along.py::agree` | `along`, `multiplier`, `sweeps` | none | undirected only |  | built, 995 |
| q_alpha, q_decay | a continuous-time quantum walk on the largest component from four starts: the exponent of its mean squared distance and of its return probability | `graph_scale_dynamics/probes/quantum_walk.py::GROUP`, `graph_scale_dynamics/probes/quantum_walk.py::CHANNELS` |  | none | undirected only | `quantum_walk.py::measure`: `channels.q_alpha`, `channels.q_decay` | built |

## Experiments (9)

A measurement that runs the law again under conditions it sets, read with metrics and probes.

| Name | Definition | Reference | Values it owns | Vote | Directed graphs | Read on one graph | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| neighbour rings | the law's neighbours, every coupling moved at once on rings from 1e-9 to 0.4, each run to 16,384; whether each keeps the law's kind | `graph_scale_dynamics/research/perturb.py::variants`, `graph_scale_dynamics/operations/focus.py::neighbours` |  | decision | carries over unchanged |  | built |
| seeds read alone | the law on twice the design's seeds to 16,384, each seed read on its own | `graph_scale_dynamics/operations/focus.py::campaign_specs` |  | decision | carries over unchanged |  | built |
| damaged tori | the lattice law P1 given a square torus with 1 edge in 256, 64, 16 or 4 moved; the edges that differ, energy, squares, degree-4 nodes, probes | `graph_scale_dynamics/research/damaged_torus.py::run_one`, `graph_scale_dynamics/research/damaged_torus.py::judged` |  | none | undirected only |  | built, 924 |
| mender screen | each keeper given its lattices whole and damaged; one of seven words | `graph_scale_dynamics/research/mender_screen.py::run_pair`, `graph_scale_dynamics/research/mender_screen.py::judged` |  | none | undirected only |  | built, 926 |
| healing screen | every zone's central law at all six lattices, whole and damaged 1 in 256 and 1 in 16, at 4,096, 250 sweeps, three seeds | `graph_scale_dynamics/research/healing_screen.py::run_law`, `graph_scale_dynamics/research/healing_screen.py::judged` |  | none | undirected only |  | built, 940 |
| healing, longer and larger | the pairs that cleared, at larger sizes and to ten times the sweeps | `graph_scale_dynamics/research/healing_longer.py::judged` |  | none | undirected only |  | built, 941 |
| healing of the law's own space | a law's own end state and a damaged copy of it (scattered: 1 in 256 or 1 in 16 of its edges rewired; local: the edges inside a ball holding 1 in 256 or 1 in 16 of the nodes taken out) each run on by the law on the same seed's streams, 250 sweeps and on to 2,500; ten readouts (the probes and the half-volume radius at the long arm's end, from 1057) against the undamaged run in units of the two runs' pooled seed spread, the largest over the readouts read; the operator's five words (restores, eases, frozen, spreads, collapses) per law, start, size and damage, and by which length it restored. Recorded, no vote | `graph_scale_dynamics/research/own_space_healing.py::run_start`, `graph_scale_dynamics/research/own_space_healing.py::word_of`, `graph_scale_dynamics/research/own_space_healing.py::damaged`, `graph_scale_dynamics/research/own_space_healing.py::price`, `graph_scale_dynamics/research/own_space_screen.py::run`, `graph_scale_dynamics/research/own_space_screen.py::shares` |  | none | needs a directed version |  | built, 1054 |
| healing of the law's own space, ten times longer | the healing of the law's own space run on from 2,500 sweeps to 25,000 on the same seed's streams, the probes read at 2,500 and at 25,000, at 1,024 and 4,096 on three seeds of each central law: whether a start that eases at 2,500 restores given ten times longer, so that a share restoring that falls with N is told apart as slower or as stopped; the operator's five words per law, start, size, damage and length. Recorded, no vote | `graph_scale_dynamics/research/own_space_healing.py::run_start`, `graph_scale_dynamics/research/own_space_healing.py::continued`, `graph_scale_dynamics/research/own_space_screen.py::of_longer_envelope`, `graph_scale_dynamics/research/own_space_screen.py::longer_summary_of` |  | none | needs a directed version |  | built, 1085 |
| replay with dense recording | a finished chain replayed to the bit, every metric read often and the probes on a schedule chosen knowing where the run ends |  |  | none | carries over unchanged |  | proposed |

## What every class's central law must hold

What every class's central law must hold (1058, the operator, 2026-12-11 17:49): an entry with a requirement is read on each class's central law at the sizes it names, on as many seeds, at its version, from the law's own certified end state; a reading held at another version is outdated and read again, one not held is missing (graph_scale_dynamics/observability/central_held.py); `reads` runs it on a law's archived runs, `said` sums a size's records up for the dex.

| Name | Sizes | Seeds | Version | From |
| --- | --- | --- | --- | --- |
| healing of the law's own space | 1,024, 4,096, 16,384 | 6 | `gsd-own-space-healing-1+own_space_healing_criterion_3` | every start whose end state the law made (an accepted move) and certified, its final graph from the graph archive, or its run again to the bit where the archive does not hold it |
| healing of the law's own space, ten times longer | 1,024, 4,096 | 3 | `gsd-own-space-healing-1+own_space_healing_criterion_3+25000` | every start whose end state the law made (an accepted move) and certified, its final graph from the graph archive, or its run again to the bit where the archive does not hold it |

## How each entry stands to a dex's records

How an entry stands to a dex's records (1070, the operator, 2026-12-12 10:24: "Give every register entry that applies to dex records a version and a requirement"): `of every reading`, read in every run of a law and counted inside the Dex page's re-run and classify; `of central laws`, an experiment asked of each class's central law, a step of its own after push (heal the first), its requirement under `of_central_laws`; `not of a dex record`, with why. An entry of a dex record names the version of the code that reads it, and the work it asks for is keyed by its name and version, so two requirements on one seed never share a job; its seeds are three from 1071 ("No reading on fewer than three seeds").

| Name | Scope | Version | Seeds | Why not |
| --- | --- | --- | --- | --- |
| nodes and edges | of every reading | `analysis-5.3.0` | 3 |  |
| mean degree | of every reading | `analysis-5.3.0` | 3 |  |
| components, largest component | of every reading | `analysis-5.3.0` | 3 |  |
| the piece the score reads | of every reading | `gsd-law-score-9` | 3 |  |
| degree histogram, assortativity | of every reading | `analysis-5.3.0` | 3 |  |
| degeneracy, k-core | of every reading | `analysis-5.3.0` | 3 |  |
| cycle rank | not of a dex record |  |  | read on a graph alone, by the graph archive's reader; no dex record carries it |
| triangles, squares, cliques | not of a dex record |  |  | read on a graph alone, by the graph archive's reader; no dex record carries it |
| clustering | of every reading | `analysis-5.3.0` | 3 |  |
| diameter | of every reading | `analysis-5.3.0` | 3 |  |
| spectral gap | not of a dex record |  |  | read on a graph alone, by the graph archive's reader; no dex record carries it |
| half-volume radius | of every reading | `analysis-5.3.0` | 3 |  |
| edge curvature | not of a dex record |  |  | a probe of its own runs, outside the dex |
| energy | not of a dex record |  |  | the engine's own sum, carried in a run's record, not in the dex |
| the run's digest | of every reading | `engine-3.3.0` | 3 |  |
| the final graph's name | of every reading | `chain-record-4` | 3 |  |
| the run's cost | of every reading | `chain-record-4` | 3 |  |
| moves by sign | not of a dex record |  |  | the engine's accounting, carried in a run's record, not in the dex |
| moved, still | of every reading | `two-chains-1` | 3 |  |
| effective samples | of every reading | `gsd-certified-3` | 3 |  |
| seed spread | of every reading | `gsd-seed-spread-1` | 3 |  |
| ball growth | of every reading | `analysis-5.3.0` | 3 |  |
| d_V | of every reading | `analysis-5.3.0` | 3 |  |
| d_s | of every reading | `analysis-5.3.0` | 3 |  |
| d_B | of every reading | `gsd-box-covering-2` | 3 |  |
| d_w | of every reading | `analysis-5.3.0` | 3 |  |
| the four probes along the run | of every reading | `gsd-along-1` | 3 |  |
| the course of a run | of every reading | `gsd-course-1` | 3 |  |
| the last doubling of a run | of every reading | `gsd-doubling-1` | 3 |  |
| when the starts came to rest | of every reading | `rung-run-1` | 3 |  |
| q_alpha, q_decay | not of a dex record |  |  | a probe of its own runs, outside the dex |
| neighbour rings | not of a dex record |  |  | a decision's experiment: the laws it adds are run as laws |
| seeds read alone | not of a dex record |  |  | a decision's experiment: its seeds are runs as any other |
| damaged tori | not of a dex record |  |  | an experiment on known graphs, outside the dex |
| mender screen | not of a dex record |  |  | an experiment of its own laws, outside the dex |
| healing screen | not of a dex record |  |  | an experiment of its own laws, outside the dex |
| healing, longer and larger | not of a dex record |  |  | an experiment of its own laws, outside the dex |
| healing of the law's own space | of central laws | `gsd-own-space-healing-1+own_space_healing_criterion_3` | 6 |  |
| healing of the law's own space, ten times longer | of central laws | `gsd-own-space-healing-1+own_space_healing_criterion_3+25000` | 3 |  |
| replay with dense recording | not of a dex record |  |  | proposed, not built |

The Dex page's steps, drawn from this file: import → re-run → classify → bounds → push → heal → heal longer.

## The rules that read the register

| Rule | Reads | Effect | Reference | Values it owns |
| --- | --- | --- | --- | --- |
| the rung's bucket | components, largest component, effective samples, ball growth, d_s, d_V, d_B, d_w | whether a size has a usable reading at all, each probe's refusal named | `graph_scale_dynamics/scaleflow/probes.py::bucket_for_rung`, `graph_scale_dynamics/scaleflow/equilibration.py::CERT_ESS_LOW` | `probe_refusals`, `refused_starts` |
| certified reading | the run's digest, effective samples | only certified seeds are read | `graph_scale_dynamics/scaleflow/certified.py::CONTRACT`, `graph_scale_dynamics/scaleflow/certified.py::refused_block` | `certified`, `certified_under`, `refused`, `refused_alone`, `seed_ended`, `held_back`, `held_by`, `evidence`, `ends` |
| the score, 0 to 100 | d_V, d_s, d_B, d_w, the piece the score reads, moved, still | ranks laws; a law that scores enters the dex | `graph_scale_dynamics/observability/law_score.py::piece_holds`, `graph_scale_dynamics/operations/dex.py::RUN_AGAIN` | `law_score` |
| the gates and the decision engine | the rung's bucket, the score, 0 to 100, ball growth | which size a law runs next, or why it stops; every gate lets a share through | `graph_scale_dynamics/decisions/gates.py::gate_of`, `graph_scale_dynamics/decisions/structure_gate.py::GATE_CONTRACT`, `graph_scale_dynamics/decisions/depth.py::bar` | `decision`, `action`, `rule`, `reason`, `at_n`, `next_n`, `priority`, `queue_order`, `facts_json`, `inputs_json`, `context_json`, `jobs_created`, `jobs_seen`, `rows_changed`, `released_hold`, `decision_id`, `engine`, `state`, `state_reason`, `outcome` |
| classes and behaviours | the rung's bucket, d_s, d_V, components, largest component, moved, still | each start's word per size; a class is a law's eight words that hold at two sizes | `graph_scale_dynamics/observability/conditions.py::ORDER`, `graph_scale_dynamics/research/compression.py::CONTRACT` | `class`, `words`, `outcomes`, `projection_916` |
| early gate replay | classes and behaviours | measured only; holds nothing | `graph_scale_dynamics/research/early_gate.py::replay` |  |

## The keys a record carries beside its readings

| Group | What | Names |
| --- | --- | --- |
| who and where | a law, its codes, its campaign, its folder, host, study and science | `law`, `candidate_id`, `candidate_number`, `campaign_id`, `code`, `graph`, `study`, `folder`, `host`, `hosts`, `science`, `analysis_version`, `engine_version`, `source`, `via`, `here`, `spec`, `entry`, `name`, `regime`, `dynamics`, `terms`, `init`, `number`, `row`, `key` |
| which run | the size, the start, the seed and the job or run of a reading | `n`, `start`, `starts`, `chain`, `chains`, `seed`, `seeds`, `seed_list`, `replicate`, `job_id`, `run`, `again`, `ran`, `audit`, `execution`, `record_points`, `sweeps_multiplier`, `stage`, `status`, `requested_by`, `error_class`, `draw_index`, `stream_index`, `stratum`, `top_n` |
| when | the times a record names, in UTC | `created_utc`, `started_utc`, `finished_utc`, `recorded_utc` |
| the dex's register | the dex's zones, their laws and readings, and what a table row holds | `zone`, `zones`, `zone_place`, `centre`, `central`, `box`, `region`, `held_to`, `mapped_in`, `status_words`, `found`, `reached`, `lucky`, `origin`, `place`, `law_order`, `verified`, `readings`, `rungs`, `sizes`, `deepest`, `laws`, `summary`, `per_start` |
