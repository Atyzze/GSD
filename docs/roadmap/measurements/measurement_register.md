# GSD measurement register: metrics, probes and experiments

Status: in part. Since 1070 (contract 4) every entry says how it stands to a dex's records, `of every reading`, `of central laws` or `not of a dex record` with why, and every entry of a record names its version and its requirement; the Dex page's steps after push are drawn from the entries of central laws. The register as one list is built at 1050 (`graph_scale_dynamics/resources/register/measurement_register.json`, its page `docs/MEASUREMENT_REGISTER.md`); the roadmap tree at 1050; the graph archive, the seed spread, the readings along a run and healing are planned at 1051 to 1056 (`docs/agent/past/PLAN_1049.md`). The operator's file of 2026-12-11, as written.

Dec 11, 2026 · @Someone

GSD gets every result it has from measurements, so everything it measures is listed in one place: what it is called, how it is defined, and which code is its reference implementation. Every entry belongs to one of three kinds. The kind says where its data comes from and what it needs before anyone may trust it.

This is the first file of the roadmap tree (below): settled in the session of 2026-12-11, not yet in the code. Beside the register it sets the readings along a run, the graph archive with a new check answered within an hour, support for directed graphs, and the roadmap tree itself.

## Why one register

Today the definitions are spread across the code, and only one part of them has a registry of its own: the probe groups of the calibration ledger (`calibration/probe_groups.py`). A new measurement has no obvious home, and someone adding one has to search the code to see what already exists. The register fixes both: one list to look in, and one set of rules for adding to it.

| Kind | What it is | Needs before it is trusted | Where its data comes from |
| --- | --- | --- | --- |
| 1. Metric | An exact value computed straight from a graph, a run's record or a set of seeds | Its definition, nothing more | The chain's final state and its record |
| 2. Probe | An estimator whose reading means something only once checked against graphs whose answer is known | Calibration on known answers | The chain's final state, and along the run |
| 3. Experiment | A measurement that runs the law again under conditions it sets: damaged, perturbed, longer, more seeds | A committed criterion, and the compute for extra runs | New runs of the engine, with kind 1 and 2 readings of their results |

The three kinds connect: an experiment's readout is made of metrics and probes, and a probe's calibration is a fixed set of known graphs. The kinds are kept apart so it is always clear what a number rests on.

The operator's word, 2026-12-11: the measurement code was frozen under the science fingerprint on purpose, so that any change to it is made with great care. Setting up one register for all measurements is the change that care was kept for.

## Kind 1: metrics

A metric is computed directly from a graph, a run's record or a set of seeds, and its definition is the whole story: no calibration, no extra run. Some are counted exactly; a few are sampled from a number of source nodes, and that sampling is part of the definition.

| Metric | Definition | Reference implementation |
| --- | --- | --- |
| Nodes, edges | N and the number of edges E of the chain's final state | `measurements/structure_census.py` (`n`, `edges`) |
| Mean degree | 2E / N | `measurements/analysis.py` (the run's final `mean_degree`) |
| Components, largest component | The connected pieces and the size of the largest | `measurements/structure_census.py` (`components`, `largest_component`) |
| The piece the score reads | The largest component holds at least 4,096 nodes and at least half the graph (`CONNECTED_AT_LEAST` = 0.5) | `observability/law_score.py` (`piece_holds`) |
| Degree histogram, assortativity | How many nodes have each degree; the correlation of degrees across edges | `measurements/structure_census.py` |
| Degeneracy, k-core | The largest k with a non-empty k-core, and each node's core number (up to 262,144 nodes) | `measurements/structure_census.py` |
| Cycle rank | Edges − nodes + 1 on the largest component: its number of independent cycles | `measurements/structure_census.py` (`cycle_rank`) |
| Triangles, squares, cliques | Triangle count; 4-cycles and the largest clique (up to 262,144 nodes); K4 and K5 counts | `measurements/structure_census.py` (`triangles`, `k4`, `k5`, `largest_clique`) |
| Diameter | Lower and upper bound from four eccentricity sweeps, at every N | `measurements/structure_census.py` (`diameter`) |
| Spectral gap | The normalized Laplacian's gap (1 minus the second eigenvalue of D^−1/2 A D^−1/2) by Lanczos, on the 2-core where it holds half the component, up to 65,536 nodes | `measurements/structure_census.py` (`structure-census-3`) |
| Half-volume radius | The median, over three source nodes, of the distance within which half the component lies | `measurements/structure_census.py` (`_half_volume_radius`) |
| Edge curvature | Per edge, the exact combinatorial Ollivier–Ricci form from its triangles, squares and pentagons and its two end degrees; summarized as mean, median, quartiles, positive, zero and negative shares, degree-weighted mean | `measurements/curvature_probe.py` (`gsd-curvature-probe-1`), formula `engine/engine.py` (`scaled_curvature`) |
| Energy | The law's energy of a configuration | `engine/engine.py` (`configuration_energy`) |
| The run's digest | Termination reason, final edges, peak edges, largest degree, moves, accepted moves, work units | `engine/engine.py`; names in `domain/names.py` (`DIGEST`) |
| Moves by sign | Every move counted by the sign of its energy change: down, flat or up | `engine/engine.py` (`ACCOUNTING_SIGNS`) |
| Moved, still | Median over seeds of accepted moves per final edge; a lattice chain is still when its mean degree stays within 5% of its lattice's, most seeds are below the cap, and moved is at most 0.05 | `observability/two_chains.py` (`accepted_moves_of`), `observability/law_score.py` (`moved_of`, `still_at`) |
| **Seed spread** (new) | Below | Not written yet |

The edge curvature is called a probe in its file name, but by this register it is a metric: it is an exact count and needs no calibration.

### Seed spread

For any readout X, kind 1 or kind 2, read on the k seeds of a law at size N, the seed spread is the standard deviation across seeds, and the relative spread divides it by the mean:

```latex
s_X(N) = \sqrt{\frac{1}{k-1}\sum_{i=1}^{k}\left(X_i - \bar{X}\right)^2}, \qquad r_X(N) = \frac{s_X(N)}{\lvert \bar{X} \rvert}
```

The check: across a law's last sizes, s falls as N grows. For a quantity that averages itself out, the usual rate is about N to the power −1/2, so the slope of log s against log N should be clearly negative. A spread that stays flat or grows is a red flag to research, not a verdict: something in the law, the instrument or the run is not what it seems. With three seeds a size the spread is itself noisy, so the check reads the trend over several sizes, or the focus campaign's doubled seeds where they exist. It is a check for validating a candidate; it has no vote in a gate or the score until a criterion says so.

## Kind 2: probes

A probe estimates a property such as a dimension from a scaling window, and its number means something only because the same code has read graphs whose answer is known. The four geometry probes are one group under one fingerprint (analysis-5.3.0, suite 3), calibrated on a table of 2,584 cells over 27 families of known graphs, measured on the operator's host on 2026-11-18 and 19. They are relied on from 4,096 nodes; below that a reading is kept but not relied on.

| Probe | Definition | Refuses when | Reference implementation |
| --- | --- | --- | --- |
| Ball growth (decides whether any probe reads) | How the mean ball around a source grows with radius: a power law in r + 1/2, exponential, undecided or uneven across sources; from 128 sources up to 4,096 nodes, halving as the graph doubles, never fewer than 24 | Exponential, undecided or uneven growth refuses every probe; so does a largest component under 16 nodes, or balls holding more than 0.55 of it within four steps | `measurements/estimators.py` (`growth_of_the_balls`); the small-world flag is set here |
| d\_V, volume dimension | Slope of log mean ball size on log(r + 1/2) over the upper half of its window; error by bootstrap over sources | Fewer than 4 usable radii (`NO_SCALING_WINDOW`) | `measurements/estimators.py` |
| d\_s, spectral dimension | Twice the slope of the random walk's return probability on log time, over the latest third of its usable times (3 steps to where it falls to 4/N, or the walk of 260 to 1,024 steps ends) | No diffusive window (`NO_DIFFUSIVE_WINDOW`), or the slope moves between the stretch's halves by more than a tenth and two errors (`NOT_SETTLED`) | `measurements/estimators.py` |
| d\_B, box dimension | Slope of log box count on log box width 2r + 1, three greedy covers per radius, from radius 3 (or where the ball exponent settles) to where the mean ball holds an eighth of the component | Under 4 radii (`WINDOW_TOO_SHORT`); exponential fits better (`NOT_POWER_LAW`) | `measurements/box_covering.py` |
| d\_w, walk dimension | From the walker's mean squared distance on time, read as a line on log scales from 8 steps (or the settled radius squared) to a quarter of a walker's saturated distance; 16 walks from each of 48 sources | Walk saturated (`WALK_SATURATED`) or window too short | `measurements/walk_dimension.py` |
| q\_alpha, q\_decay, the quantum walk (appended group, no vote) | A continuous-time quantum walk on the largest component from four starts: q\_alpha is the exponent of its mean squared distance (2 means a wave that travels), q\_decay the exponent of its return probability | The span to half the eccentricity is under four (`SATURATES_EARLY`) | `probes/quantum_walk.py` |

**Calibration.** The table (`calibration/probe_calibration.json`, seed `calibration/seed_table.json`) holds each probe's reading on every family at every size; the score's margins by probe and size come from it (`resources/calibration/score_margins.json`). A battery (`measurements/benchmarks.py`) re-reads four of its cells (the ring of 4,096 nodes, the square torus of side 64, the cubic lattice of side 20, the 4D torus of side 12) and checks that a random graph, a tree, an empty graph, a dense one and one in two pieces are flagged. The quantum walk is checked on the ring and square torus (it agrees with d\_s), and on the Sierpinski gasket and a random tree, where it does not spread. It has no vote until a criterion says what it must show.

**Where probes are read.** At a chain's final state, and since build 995 also along the run, at the checks before the last, while their cost stays within a quarter of the run's work. `observability/along.py` names the stretches where readings along a chain agree within two of their errors. Reading along the run is still kind 2: it measures the normal run at more points, and runs nothing extra.

## Kind 3: experiments

An experiment is a measurement that needs new runs of the engine: it sets up a condition (a damaged start, a nudged law, more seeds, a longer chain), runs the law, and reads the result with kind 1 and 2 measurements. Its definition therefore has three parts: the condition, the run, and the readout. Several already exist, but none is registered, and the healing ones run outside the fleet with nothing written to a study's folder.

| Experiment | Condition and run | Readout | Reference implementation | Status |
| --- | --- | --- | --- | --- |
| Neighbour rings (the focus's N campaign) | The law's neighbours: every parameter moved at once, rings from 1e-9 to 0.4 (outward to 0.8), each run to 16,384 | Whether each neighbour keeps the law's kind; confirmed when two thirds of the 0.1 ring do | `research/perturb.py` (`variants`), `operations/focus.py` | In the fleet |
| Seeds read alone (the focus's S campaign) | The law on twice the design's seeds to 16,384, each seed read on its own | Each seed's reading beside its own campaign's | `operations/focus.py` | In the fleet |
| Damaged tori (build 924) | The lattice law P1 given a square torus with a share of its edges (1 in 256, 64, 16 or 4) moved to random pairs | Edges that differ from the torus, energy, squares, degree-4 nodes, probes | `research/damaged_torus.py`, `tools/damaged_torus.py` | Research tool |
| Mender screen (926) | Each law a dex keeps as a keeper, given its lattices whole and damaged | One of seven words (below) | `research/mender_screen.py`, `tools/mender_screen.py` | Research tool |
| Healing screen (940) | Every zone's central law at all six lattices, whole and damaged 1 in 256 and 1 in 16, at 4,096 nodes, 250 sweeps, three seeds | The seven words plus `fills`; points 4 mends, 3 clears, 2 eases, 1 frozen | `research/healing_screen.py`, `tools/healing_screen.py` | Research tool |
| Healing, longer and larger (941) | The pairs that cleared, run again at larger sizes and up to ten times the sweeps | The same words, and how far each ends from the damage put in | `research/healing_longer.py`, `tools/healing_longer.py` | Research tool |
| **Healing of the law's own space** (new) | Specified below | Specified below | Not written yet | Proposed |

The words of the mender and healing screens, each judged on the medians over seeds:

| Word | Meaning |
| --- | --- |
| mends | The edges put in are gone, the edges taken out are back, and it made no others |
| clears | The edges put in are gone and it made no others; the edges taken out are not back |
| eases | It ends nearer the lattice than the damage put it, and not clear of it |
| frozen | Nothing moved: the whole lattice untouched, the damage as it was put |
| spreads | It ends farther from the lattice than the damage put it |
| collapses | The damage took more than half of the lattice with it |
| fills | The whole lattice is filled: it ends at the cap of mean degree (healing screen only) |
| loses | The whole lattice is not kept edge for edge at this length, damaged or not |

**What they found.** At 940, of 270 pairs of a central law and a lattice from study 185's dex, none mended: no removed edge came back except by chance. Twelve cleared the light damage and ten the heavy one, and only one law, S184-Z21-G0, cleared two lattices (square and bcc). At 941, given ten times the sweeps, most clearing turned out to be a passing state, and three laws cleared a heavy damage on the square lattice. So healing a given lattice is rare. Whether a law heals the space it grows itself has not been asked yet, and that is the new experiment.

## The healing experiment

The question: when part of the structure a law grew is destroyed, does the law restore it? A law that holds space but cannot heal it is suspect: it may hold only because it is stuck. A law that heals is the useful kind. The earlier screens gave laws a lattice to heal; this experiment damages the space the law grew itself.

**Condition and run**

1. Take a law's chain from empty, and its random start, at their certified final state at size N: 4,096 and 16,384 first.
2. Damage a copy in one of two ways. Scattered: a share of the edges (1 in 256, 1 in 16) taken out and as many put between random pairs, as the earlier screens did, so results compare. Local: the edges inside a ball of radius r around a random node taken out, a hole to close.
3. Run the same law on, at the same temperature and on the same random streams, from the damaged copy and from the undamaged state side by side: 250 sweeps, and a long arm of ten times that.

**Readout.** The law's own space has no reference edge list, so the damaged run is compared with the undamaged run by structure, not edge by edge. The readouts are kind 1 and kind 2 measurements: mean degree, the largest component, triangles and squares per node, the curvature distribution, the four probes, and the three quick readings the damaged tori used (a d\_s fit, the half-volume radius, the giant fraction); for a local damage, the same read on the ball around it as well. Each difference is counted in units of that readout's seed spread at that size, so "back" means back within the noise between seeds.

| Word | Meaning |
| --- | --- |
| restores | Every readout is back within two seed spreads of the undamaged run |
| eases | It ends nearer the undamaged run than the damage put it, not all the way back |
| frozen | Nothing moved: the damage stays as it was put |
| spreads | It ends farther from the undamaged run than the damage put it |
| collapses | The largest component loses more than half of its nodes |

Beside each word: the recovery time (sweeps until the readouts are back within their band) and how it grows with the size of the damage and with N. Recovery that depends on the damage but not on N is local healing, the strongest form.

**Recorded, not yet voting.** The result is kept per law, per start, per size and per damage, and in the dex per class as the share of its laws in each word: "7 of 9 restore", not one word for the class. It has no vote in the score, the gates or a decision until a criterion, committed before any reading, says what healing must show. The first prediction to commit: laws whose own space restores at 16,384 are more often the laws whose d\_s settles at 262,144 than laws that do not restore. If it holds, healing at 16,384 becomes a cheap early test for which laws to send deep.

**The gate it could become.** Once any class is seen to heal, laws in classes that do not heal can be held back by a gate. It follows the rule every gate follows: it lets 10% of the laws it would stop through, 1% once confirmed 100 times in a row, so its cost in missed finds is measured, never assumed.

**Cost.** Two continuations per damage, per start, per law. Priced first on dex 191's 290 classed laws before any wider run.

## What reads the register

The rules below are not measurements: they read measurements to decide, score or sort. Listing them against the register shows which entries carry a vote and which are recorded only.

| Rule | What it reads | Effect | Reference implementation |
| --- | --- | --- | --- |
| The rung's bucket | Largest component (below 0.5 of the graph refuses), the equilibration certificate, chain agreement, each probe's refusal | Whether a size has a usable reading at all | `scaleflow/probes.py`, `scaleflow/equilibration.py` |
| Certified reading | How each seed's run ended: `completed` or `frozen`, or frozen at its last two checks | Only certified seeds are read | `scaleflow/certified.py` |
| The score, 0 to 100 | The four probes per step from 4,096 (1 read at both sizes, 2 settled within the calibrated margin and the graph's reach growing as its dimension says, 3 settled again); the Einstein relation d\_s ≈ 2·d\_V/d\_w and ≈ 2·d\_B/d\_w; the piece, moved and still; which start and how deep | Ranks laws; a law with a score above zero enters the dex | `observability/law_score.py`, `operations/dex.py` |
| `nothing_read` gate | Any probe reading on any chain | From 4,096, holds back a law that read nothing | `decisions/gates.py` |
| Structure gate | A finite dimension on both twin starts, from the census | Buys 65,536 | `decisions/structure_gate.py` |
| Depth bar | Starts shaped at both top sizes, d\_s settled, d\_V read by most seeds, not a small world | Buys 262,144 and up | `decisions/depth.py` |
| Classes and behaviours | Each start's word per size, from kind 1 and 2 readings; behaviours merge classes whose words agree | Sorts the dex | `observability/conditions.py`, `research/compression.py` |
| Early gate replay | The class words at 1,024 | Measured only; holds nothing | `research/early_gate.py` |
| Seed spread, healing | The new entries | Recorded only, until a committed criterion gives them a vote | Not written yet |

Every gate lets a share of the laws it would stop carry on (10%, then 1% once confirmed), so the cost of each rule in missed finds is measured. A new entry gains a vote the same way every existing one did: a criterion committed before its readings are seen.

## Writing and adding an entry

Every entry carries the same fields, whatever its kind, so the register reads as one list.

| Field | What it holds |
| --- | --- |
| Name | One name per value; no two entries own the same name (already enforced between probe groups) |
| Kind | Metric, probe or experiment |
| Definition | A formula for a metric; for a probe, what it fits and over which window; for an experiment, its condition, run and readout |
| Reference implementation | The file and function that compute it |
| Version and fingerprint | The contract name, and for a probe its group's fingerprint |
| Calibration | For a probe: the known answers it was checked on, and its margins |
| Criterion | The committed file that gives it a vote, or none |
| Vote | None, the bucket, the score, a gate or a decision |
| Where its values land | The bundle table and column, and the dex table and column |
| Cost | For an experiment: the extra runs it needs |
| Since | The build that added it |
| Of the central laws | Whether every class's central law must hold it (1058): its sizes, its seeds, its version, where it reads from, the function that runs it (`reads`) and the one that sums a size up for the dex (`said`); none where the runs already read it |

**Adding one.** A metric needs its definition written before its code, and a test that runs it on a graph whose value is known by hand. A probe keeps today's contract for an appended group: a module in `graph_scale_dynamics/probes/` declaring `GROUP`, `VERSION`, `CHANNELS` and `measure(n, edges, seed)`, with its own random stream and fingerprint, read on the calibration families before any study reads it. An experiment runs the engine the way a worker does (`engine_registry.resolve_engine`, under the survey's job limits), and has its own contract and criterion. All three start with no vote.

**Asked of every central law** (the operator, 2026-12-11 17:49: a measurement "should become part of the general set of measurements that are asked/required/stored of every single central law of every class", missing or outdated ones found and read again). An entry whose `of_central_laws` is set is read on each class's central law at the sizes it names; the dex says for each central law whether it is held, partial, outdated or missing (`tools/central_laws.py`, 1058), and the folder reads what is owed, smallest size first (1059). Raising the version reads it again everywhere: an entry's version is the code's own constant (healing: `own_space_healing.VERSION`, its contract and the criterion in force), and a test holds the two equal.

**A test keeps it honest.** Every value a bundle or dex carries is named in the register; every entry points at code that exists; no name belongs to two entries.

**What is frozen.** `measurements/`, with `scaleflow/`, `engine/`, `decisions/`, `dsl/`, the shipped configs and calibration and `engine_rs/src`, is part of the science fingerprint (`domain/science_identity.py`). Any change to those files gives a new fingerprint, and by the append-only rule new readings are filed under it beside the old ones. So:

1. The register itself points at the code where it lives now, so listing everything moves no frozen file.
2. Moving frozen measurement code into the register's shape is allowed by the operator's word of 2026-12-11. It is its own build, proven to change no value: every calibration cell, the engines' conformance vectors and a dex's readings re-measured to the same bytes.
3. Nothing that changes the fingerprint goes into study 192's running folder before its numbers are locked.

## Readings along the run

A chain's path holds what its final state cannot: how long the law takes to settle, whether structure builds from small scales outward, and which readout settles first. A run from empty is in effect healing from total damage, so its settling curve is directly comparable with the healing experiment's recovery curve.

What is recorded today: the certificate tracks energy per node, mean degree, connected fraction and components per node over each chain, to judge drift; since build 995 the four probes are read at the checks before the last, within a quarter of the run's work, and `observability/along.py` names where they agree. None of it is in the register as a curve to study.

**Sampling without knowing the end.** Readings are taken each time the run's length has doubled. That gives the same number of points per factor of time, whether the run ends after a thousand sweeps or a million, at a bounded cost. Metrics are read so on every run; probes stay within their budget.

**Replay with dense recording**, a kind 3 experiment. The engines are deterministic: a seed and its streams give the same chain to the bit, in Python and in Rust. Once a run has ended and its law is worth it, the chain is replayed exactly, recording every metric often and the probes on a schedule chosen knowing where the run ends.

**Early abort: measured before it is built.** Some failures show early and never reverse (mean degree running to the cap, dust, exponential balls); early signs of success do not hold, which is why the certificate exists. So an abort rule may act only on early failure. Before writing one, two questions are answered from data already in a bundle and a dex:

1. What share of core-hours went to seeds that ended refused, uncertified or at the cap?
2. For those, at what fraction of their work was the failure already visible in the readings along the run?

If failed runs are costly and fail visibly early, an abort rule is worth building. If not, the path is still recorded for the science.

## The graph archive, and a new check within an hour

The target: when a scientist suggests a check, it is added to the register and its reading on GSD's results is shown within an hour, or, for a check that needs new runs, its cost and the day it reports. The register is half of that; the other half is keeping the graphs. Today no final graph is kept as a lasting record: a run's states sit in the folder's scratch (RAM, lost on a reboot) while it may resume, and the dex keeps the laws and their readings. A new metric can then be answered only by running the chains again.

**What is kept.** The laws that pass the whole selection are kept in full: for each class's central law (the one pushed to the largest N), the certified final graph of each start and seed at every size it reached. A rough estimate, not a measurement: a million-node graph at mean degree 6 has about 3 million edges, 10 to 25 MB compressed; the whole set is a few gigabytes at most, far less since most classes stop below a million nodes. Smaller sizes add little (a 16,384-node graph is a few hundred kilobytes).

**How it is kept**

- **Beside the dex, not in it.** The dex stays small and names each graph by its hash.
- **Each graph with its origin:** the law's fingerprint, the start, the seed, the size, the engine, the sweeps, and the science fingerprint it was made under.
- **A replay is its check.** The engines are deterministic, so anyone can run one entry again and get the same bytes; the archive is trusted because it can be reproduced, not on faith.
- **Append-only,** as the calibration ledger: nothing in it is rewritten.
- **Direction recorded:** every graph says whether it is directed (below).

**One command for a new entry.** A new metric runs over the archive, the same day. A new probe runs over the archive and the 27 calibration families, which are rebuilt from their builders. A new experiment is priced and scheduled. The register then holds the entry, and its readings are filed under its own version.

**What else it opens.** Questions across every known law at once become queries over stored graphs, and the healing experiment can start from an archived graph instead of growing the law's space again.

## Directed graphs: supported, not committed to

The instrument's core values are that it generalizes, extends and verifies. Supporting directed graphs is part of that: an operator who wants to test a directed law should be able to, without GSD itself committing to direction. Nothing is built for it yet; what is fixed now is that no new piece rules it out.

- **Every stored graph and every register entry says whether it applies to directed graphs.** The archive records each graph's direction from its first entry; each register entry carries one more field: carries over unchanged, needs a directed version, or undirected only.
- **Where direction reaches**, when it is built: the rule language's terms and both engines; the probes, since most assume a walk can retrace its steps and spectral dimension has no standard definition on a directed graph; and the calibration, which needs known-answer families with direction.
- **Before it is designed:** a reading of the published work on directed and causal graph models (causal sets are directed by construction), so the design starts from what is known.

## The roadmap as a tree of files

The roadmap stops being one file and becomes a tree: `docs/roadmap/`, with a subfolder per area and one file per idea or feature not yet in the code. There is no new format: a roadmap file is an ordinary page like the rest of `docs/`. This document is its first file.

A first shape, splitting today's `docs/ROADMAP.md` by area:

```text
docs/roadmap/
  measurements/   this document: the register, seed spread, healing, readings along a run, the graph archive
  instrument/     directed graphs, the C and assembly engines (docs/agent/APPEND_ONLY_PLAN.md)
  dashboard/
  fleet/
  cleaning/       the cleaning road, once 192's numbers are locked
  science/        open questions about the results
```

**What the tree gives**

- **Ideas are not lost.** A session that settles something ends by adding a file to the tree or updating one.
- **Adjacency.** When a build takes one item, the files beside it in the same folder are the first place to look for what is aligned enough to take along. The tree's shape answers "what else belongs with this?".
- **No collisions.** `docs/ROADMAP.md` is a shared page owned by the build being released; a file in the tree can be added by any session without touching it.

**At every build plan and handover**, the agent reads the tree, takes the items that are ready together with their aligned neighbours, and the operator chooses. The plan names the files it takes. A file says at its top whether it is built and by which build, and stays in the tree as the record of why the code is the way it is.

## Where it stands, and what the next agent does

At build 1048, only kind 2 has a registry: the ledger's probe groups, `geometry` and the appended `quantum_walk`. The metrics live in the census, the analysis and the engine with no list; the experiments are campaigns of the focus and research tools; the seed spread and the healing of a law's own space are not written. The plan from 1049 (`docs/agent/past/PLAN_1048.md`) does not include this work yet: the operator hands it to the next build agent with this document, the first file of the roadmap tree.

The order for the next agent:

1. **The roadmap tree**: `docs/roadmap/`, today's roadmap page split into it by area, this document its first file.
2. **The register as one list**: one data file holding every entry of this document with the fields above, the directed-graph field among them, and the page that shows it. It points at the code where it lives and moves no frozen file.
3. **Its test**: every value a bundle or dex carries is named, every entry points at code, and no name belongs to two entries.
4. **The graph archive** beside the dex, content-addressed and append-only, starting with each class's central law, and the one command that runs a new register entry over it.
5. **The seed spread**, kind 1: carried beside each readout in the bundle and the dex, recorded only.
6. **The two questions on readings along the run**, answered from 192's bundle and dex: where core-hours go on failed seeds, and how early their failure shows. An abort rule only if the answer warrants it.
7. **Healing of the law's own space**, kind 3: its criterion committed first, priced on dex 191's 290 classed laws, starting from archived graphs where they exist, recorded per law and per class in the dex, with no vote.
8. **Only then, as its own build, the move** of the frozen measurement code into the register's shape, proven to change no value, and kept out of study 192's folder until its numbers are locked.

Directed graphs need nothing built yet beyond the fields above; their design starts with the reading of published directed and causal graph models.
