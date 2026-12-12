# The measurement register

Written by `tools/measurement_register.py page --write` from `graph_scale_dynamics/resources/register/measurement_register.json` (gsd-measurement-register-1, since 1050); the file is the register, this page shows it. What the register is and how an entry is added: `docs/roadmap/measurements/measurement_register.md`.

## Metrics (20)

An exact value computed from a graph, a run's record or a set of seeds; its definition is the whole story.

| Name | Definition | Reference | Values it owns | Vote | Directed graphs | Status |
| --- | --- | --- | --- | --- | --- | --- |
| nodes and edges | N and the number of edges E of the chain's final state, and the most edges it held on its way | `graph_scale_dynamics/measurements/structure_census.py::census`, `graph_scale_dynamics/domain/names.py::DIGEST` | `edges`, `final_edges`, `peak_edges` | none | carries over unchanged | built |
| mean degree | 2E / N of the final state, its standard error over seeds, and its largest on the way | `graph_scale_dynamics/measurements/analysis.py::health_metrics` | `mean_degree`, `mean_degree_se`, `final_mean_degree`, `peak_mean_degree` | none | needs a directed version | built |
| components, largest component | the connected pieces and the share of the graph the largest holds | `graph_scale_dynamics/measurements/structure_census.py::components`, `graph_scale_dynamics/measurements/structure_census.py::largest_component` | `connected_fraction`, `connected_fraction_se`, `giant_fraction` | none | needs a directed version | built |
| the piece the score reads | the largest component holds at least 4,096 nodes and at least half the graph | `graph_scale_dynamics/observability/law_score.py::piece_holds`, `graph_scale_dynamics/observability/law_score.py::CONNECTED_AT_LEAST` |  | score | needs a directed version | built |
| degree histogram, assortativity | how many nodes have each degree; the correlation of degrees across edges | `graph_scale_dynamics/measurements/structure_census.py::_assortativity` | `max_degree` | none | needs a directed version | built |
| degeneracy, k-core | the largest k with a non-empty k-core, each node's core number to 262,144 nodes, and the share of the largest piece in its 2-core | `graph_scale_dynamics/measurements/structure_census.py::_core_numbers`, `graph_scale_dynamics/measurements/estimators.py::graph_structure_metrics` | `two_core_fraction`, `two_core_fraction_se` | none | undirected only | built |
| cycle rank | edges minus nodes plus 1 on the largest component: its independent cycles | `graph_scale_dynamics/measurements/structure_census.py::cycle_rank` |  | none | needs a directed version | built |
| triangles, squares, cliques | the triangle count; 4-cycles and the largest clique to 262,144 nodes; K4 and K5 counts | `graph_scale_dynamics/measurements/structure_census.py::triangles`, `graph_scale_dynamics/measurements/structure_census.py::k4`, `graph_scale_dynamics/measurements/structure_census.py::k5`, `graph_scale_dynamics/measurements/structure_census.py::largest_clique`, `graph_scale_dynamics/measurements/structure_census.py::_squares` |  | none | needs a directed version | built |
| clustering | the share of a node's pairs of neighbours that are neighbours, the mean over nodes | `graph_scale_dynamics/measurements/analysis.py::health_metrics` | `clustering`, `clustering_se` | none | needs a directed version | built |
| diameter | a lower and an upper bound from four eccentricity sweeps; flagged where it grows as log N | `graph_scale_dynamics/measurements/structure_census.py::diameter`, `graph_scale_dynamics/measurements/structure_census.py::_eccentricity_sweep`, `graph_scale_dynamics/measurements/structure_census.py::log_diameter_state` | `log_diameter_flags` | none | needs a directed version | built |
| spectral gap | 1 minus the second eigenvalue of the normalized adjacency on the 2-core, by Lanczos, to 65,536 nodes | `graph_scale_dynamics/measurements/structure_census.py::_spectral_gap`, `graph_scale_dynamics/measurements/structure_census.py::CENSUS_CONTRACT` |  | none | undirected only | built |
| half-volume radius | the median over three sources of the distance within which half the component lies; a start's reach | `graph_scale_dynamics/measurements/structure_census.py::_half_volume_radius` | `half_volume_radius`, `half_volume_radius_se`, `reach` | none | needs a directed version | built |
| edge curvature | per edge, the exact combinatorial Ollivier-Ricci form from its triangles, squares and pentagons and its end degrees; summarized as mean, median, quartiles and signed shares | `graph_scale_dynamics/measurements/curvature_probe.py::read`, `graph_scale_dynamics/engine/engine.py::scaled_curvature` |  | none | undirected only | built |
| energy | the law's energy of a configuration | `graph_scale_dynamics/engine/engine.py::configuration_energy` |  | none | needs a directed version | built |
| the run's digest | how the run ended, its moves and accepted moves, its work in the engine's unit and the six counts that unit weighs, and whether it ended at the degree cap | `graph_scale_dynamics/domain/names.py::DIGEST`, `graph_scale_dynamics/operations/dex.py::RUN_AGAIN` | `termination`, `moves`, `accepted_moves`, `work_units`, `work_parts`, `changes`, `entries`, `evaluations`, `lists`, `tests`, `ended_at_cap` | none | carries over unchanged | built |
| the run's cost | a seed's seconds in the engine, its wall and processor seconds, and the most memory the operating system saw it hold | `graph_scale_dynamics/operations/rows.py::runs` | `seconds`, `wall_seconds`, `user_cpu_seconds`, `seed_peak_memory_bytes` | none | carries over unchanged | built |
| moves by sign | every move counted by the sign of its energy change: down, flat or up | `graph_scale_dynamics/engine/engine.py::ACCOUNTING_SIGNS` |  | none | carries over unchanged | built |
| moved, still | the median over seeds of accepted moves per final edge; a lattice chain still when its mean degree stays within 5% of its lattice's and moved is at most 0.05 | `graph_scale_dynamics/observability/two_chains.py::accepted_moves_of`, `graph_scale_dynamics/observability/law_score.py::moved_of`, `graph_scale_dynamics/observability/law_score.py::still_at` |  | score | carries over unchanged | built |
| effective samples | a chain's independent samples over its late run, as the certificate counts them | `graph_scale_dynamics/scaleflow/equilibration.py::CERT_ESS_LOW` | `effective_samples`, `effective_samples_se` | bucket | carries over unchanged | built |
| seed spread | for a readout read on k seeds at a size, its standard deviation across seeds and that over its mean; for a probe also in units of its own error |  |  | none | carries over unchanged | planned, 1053 |

## Probes (7)

An estimator whose reading means something only once checked against graphs whose answer is known.

| Name | Definition | Reference | Values it owns | Vote | Directed graphs | Status |
| --- | --- | --- | --- | --- | --- | --- |
| ball growth | how the mean ball around a source grows with radius: a power law, exponential, undecided or uneven; decides whether any probe reads, and flags a small world | `graph_scale_dynamics/measurements/estimators.py::growth_of_the_balls` | `exponential_growth_flags`, `small_world_fraction`, `small_world_fraction_top` | bucket | needs a directed version | built |
| d_V | volume dimension: the slope of log mean ball size on log(r + 1/2) over the upper half of its window | `graph_scale_dynamics/measurements/estimators.py::fit_dh` | `d_V`, `d_V_se`, `d_V_valid_fraction`, `d_V_n`, `d_v`, `d_v_se` | score | needs a directed version | built |
| d_s | spectral dimension: twice the slope of the random walk's return probability on log time, over the latest third of its usable times | `graph_scale_dynamics/measurements/estimators.py::fit_ds` | `d_s`, `d_s_se`, `d_s_valid_fraction`, `d_s_n` | score | undirected only | built |
| d_B | box dimension: the slope of log box count on log box width, three greedy covers a radius | `graph_scale_dynamics/measurements/box_covering.py::box_covering_dimension` | `d_B`, `d_B_se`, `d_B_valid_fraction`, `d_B_n`, `d_b`, `d_b_se` | score | needs a directed version | built |
| d_w | walk dimension: the walker's mean squared distance on time on log scales, 16 walks from 48 sources | `graph_scale_dynamics/measurements/walk_dimension.py::walk_dimension` | `d_w`, `d_w_se`, `d_w_valid_fraction`, `d_w_n` | score | undirected only | built |
| the four probes along the run | the four probes read at the checks before the last, while their cost stays within a quarter of the run's work, with the stretches where they agree | `graph_scale_dynamics/observability/along.py::along_of`, `graph_scale_dynamics/observability/along.py::agree` | `along`, `multiplier`, `sweeps` | none | undirected only | built, 995 |
| q_alpha, q_decay | a continuous-time quantum walk on the largest component from four starts: the exponent of its mean squared distance and of its return probability | `graph_scale_dynamics/probes/quantum_walk.py::GROUP`, `graph_scale_dynamics/probes/quantum_walk.py::CHANNELS` |  | none | undirected only | built |

## Experiments (8)

A measurement that runs the law again under conditions it sets, read with metrics and probes.

| Name | Definition | Reference | Values it owns | Vote | Directed graphs | Status |
| --- | --- | --- | --- | --- | --- | --- |
| neighbour rings | the law's neighbours, every coupling moved at once on rings from 1e-9 to 0.4, each run to 16,384; whether each keeps the law's kind | `graph_scale_dynamics/research/perturb.py::variants`, `graph_scale_dynamics/operations/focus.py::neighbours` |  | decision | carries over unchanged | built |
| seeds read alone | the law on twice the design's seeds to 16,384, each seed read on its own | `graph_scale_dynamics/operations/focus.py::campaign_specs` |  | decision | carries over unchanged | built |
| damaged tori | the lattice law P1 given a square torus with 1 edge in 256, 64, 16 or 4 moved; the edges that differ, energy, squares, degree-4 nodes, probes | `graph_scale_dynamics/research/damaged_torus.py::run_one`, `graph_scale_dynamics/research/damaged_torus.py::judged` |  | none | undirected only | built, 924 |
| mender screen | each keeper given its lattices whole and damaged; one of seven words | `graph_scale_dynamics/research/mender_screen.py::run_pair`, `graph_scale_dynamics/research/mender_screen.py::judged` |  | none | undirected only | built, 926 |
| healing screen | every zone's central law at all six lattices, whole and damaged 1 in 256 and 1 in 16, at 4,096, 250 sweeps, three seeds | `graph_scale_dynamics/research/healing_screen.py::run_law`, `graph_scale_dynamics/research/healing_screen.py::judged` |  | none | undirected only | built, 940 |
| healing, longer and larger | the pairs that cleared, at larger sizes and to ten times the sweeps | `graph_scale_dynamics/research/healing_longer.py::judged` |  | none | undirected only | built, 941 |
| healing of the law's own space | a start's certified end state damaged scattered or local and run on beside its undamaged twin on the same streams; restores, eases, frozen, spreads or collapses, each readout counted in seed spreads |  |  | none | needs a directed version | planned, 1054 |
| replay with dense recording | a finished chain replayed to the bit, every metric read often and the probes on a schedule chosen knowing where the run ends |  |  | none | carries over unchanged | proposed |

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
