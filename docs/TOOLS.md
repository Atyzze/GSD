# The tools

What `main.py` and each file in `tools/` is for, and its commands; a tool's `--help` lists its options. The recipes
that chain them are `docs/OPERATIONS.md`. Commands are written `python3 ...` (the sandbox, with the prefix file); on
the research host the same command is `uv run python ...`. A tool added or changed changes its section here in the
same build. The tools taken out of the release are in the archives sent beside their builds.

## main.py

The command line of the instrument; with no subcommand it is `run`.

    python3 main.py run [--study <id> | --spec <file>] [--workers <n>] [--no-browser] [--no-dashboard]
                                               # bring up PostgreSQL, the engine, the fleet and the dashboard
    python3 main.py serve [--port 8765]        # the dashboard and reports without the fleet
    python3 main.py pause | resume             # stop or let new simulation and analysis claims
    python3 main.py campaign list | start --spec <file> --reason "<why>" | use <id> | provenance <id>
    python3 main.py campaign pause <id> | resume <id> | close <id> | reopen <id> | delete <id>
    python3 main.py candidate show --id <id> | submit --campaign <id> --file <spec>
    python3 main.py status --campaign <id>     # a campaign's jobs by state
    python3 main.py report --campaign <id>     # every law's rungs and decisions, printed
    python3 main.py extend-only <id> --on | --off
    python3 main.py workload [--split A=1,B=1] [--system-cpus 0,1]
                                               # the work groups' shares and the CPUs the system keeps (856)
    python3 main.py focus --study <id> [--law <id prefix>] [--show]
                                               # the study's best laws one at a time beside its blind draw: their
                                               # neighbours, seeds and depth (groups N and D, 861); the Map page
                                               # starts, steers, stops and shows it (862)
    python3 main.py craft --from <law> --set TERM=WEIGHT [--set TERM:k=4=WEIGHT] [--drop TERM] [--temperature T | --beta B]
        [--swap S] [--locality L] [--sizes 64,256] [--starts empty,random] [--seeds 1] [--no-films] [--note "<why>"]
        [--cool-from BETA --cool-over SWEEPS]
                                               # a law written by hand from another (or --file <spec>): saved, run from its
                                               # starts and filmed to its end, as the Custom page does; --show prints it and
                                               # saves nothing, --cool-from and --cool-over begin its runs hotter and cool
                                               # them to the law's own beta (229), --set beta_scale=plus_log_N:0.593 (or power:0.14, log_N, one) lets its
                                               # beta follow N (220), --list every one made here with its runs and films, --stop <law>
    python3 main.py to-the-end [--share 0.25]  # the chains carried on until they have settled: how many run, wait and have settled;
                                               # --share sets the share of the workers they may take, 0 turns it off (1144)
    python3 main.py proposal status
    python3 main.py benchmark                  # the analyzer's battery, which `campaign start` needs: four cells
                                               # of the table read through the analyzer, held to the table's rule
    python3 main.py init                       # schema migrations and the blob store
    python3 main.py backup --output <dir> [--allow-live]
    python3 main.py restore <dir> [--force]
    python3 main.py reset [--yes]              # delete this folder's database, blobs and state
    python3 main.py audit                      # cross-check PostgreSQL against the blobs
    python3 main.py artifacts gc [--apply --confirm GC] | retention [--campaign <id>]
    python3 main.py rebuild-phenotypes --campaign <id> [--limit <n>] [--apply]
    python3 main.py calibration-rekey [--sample <n>] [--apply --justification "<why>"]
    python3 main.py selftest [--quick]         # the deploy sequence and every lane
    python3 main.py sweep [--dry-run]          # end this folder's orphaned children
    python3 main.py hardware                   # the CPU power and temperature sensors

## tools/adopt_calibration.py

Carry a calibration table across an edit: re-measure a sample, re-stamp only if nothing moved.

    python3 tools/adopt_calibration.py [--sample 2]            # dry run
    python3 tools/adopt_calibration.py --apply --why "<the edit>"

## tools/baseline.py

Whether the science still holds: the freeze, the calibration, the estimators.

    python3 tools/baseline.py                     # all three
    python3 tools/baseline.py --skip estimators   # the slow one

## tools/benchmark_campaign.py

Hand-fed law sets and their campaigns: engine parity and speed, the lattice benchmark, depth, the controls.

    python3 tools/benchmark_campaign.py lattice-laws --output var/specs/lattice_laws.json
    python3 tools/benchmark_campaign.py start var/specs/<laws>.json --kind engine|lattice|deep|control \
        --spec var/specs/<campaign>.json --reason "<why>"

## tools/boltzmann_known_answers.py

The engines' chains against exact Boltzmann measures (contract `gsd-boltzmann-known-answers-1`,
`research/boltzmann_known_answers.py`): on every graph of 4 and of 5 nodes the engine's own energy gives a law's exact
measure; each run of `run_simulation` starts one chain at a graph drawn from it and one at the empty graph, and
the graphs they end on are counted against it, for laws drawn as the criterion says, on both engines. Judged against
`graph_scale_dynamics/resources/readings/boltzmann_known_answers_criterion_4.json` unless `--criterion` names another,
read on the engines as 806 left them and run again at 840 on crate 0.840.0, the same in every cell. A control may run its chain at a beta of its own (the toggle control's law at
beta 2), and is judged against the law's measure at beta 1. About twenty-five minutes on two cores with `--workers
2`. It changes no engine; it is run again whenever one changes.

    python3 tools/boltzmann_known_answers.py run [--criterion <file>] [--workers 2] --json <out> --md <out>

## tools/build_engine.sh

Build the Rust engine (`gsd_engine_rs`) into the project's Python and print its fingerprint; `main.py run` calls it
when the crate version moved.

    ./tools/build_engine.sh

## tools/calibrate_margins.py

d_s's two AICc margin bands for each calibration family, rung by rung, from the seed table.

    python3 tools/calibrate_margins.py            # say whether the committed bands are the seed's
    python3 tools/calibrate_margins.py --write    # derive them from calibration/seed_table.json

## tools/calibrate_structure.py

The structure thresholds the gate reads.

    python3 tools/calibrate_structure.py                  # write the committed table
    python3 tools/calibrate_structure.py --check          # recompute and compare
    python3 tools/calibrate_structure.py --read           # families added since, against the rule
    python3 tools/calibrate_structure.py --read-chained   # the chained cubic family, three ways, at its criterion's sizes

## tools/certificate_known_answers.py

Every chain's own effective-sample count on series whose answer is known (contract `gsd-certificate-known-answers-2`,
`research/certificate_known_answers.py`): rungs of 2 and 8 chains, each its own stationary AR(1) series of 240 points
of known correlation time, read by the count every chain runs (`certificate.own_count`), the rung's the smallest, beside
the count on the chain from empty alone: every chain too few, every chain plenty, one chain too few (K1 to K3), judged
against `graph_scale_dynamics/resources/readings/certificate_known_answers_criterion_3.json` unless `--criterion`
names another. Thirty seconds. It changes no probe and reads no chain of a study.

    python3 tools/certificate_known_answers.py run --json <out> --md <out>

## tools/check_svg.py

Whether a standalone SVG draws the same outside a browser.

    python3 tools/check_svg.py docs/diagrams/rung_flow.svg
    python3 tools/check_svg.py docs/diagrams/rung_flow.svg --render rung_flow.png   # needs PySide6

## tools/collect_calibration.py

The folder's calibration table packed for the archive's seed, and installed as the seed.

    python3 tools/collect_calibration.py                        # on the research host: writes a zip
    python3 tools/collect_calibration.py --install-seed <zip, bundle or table>   # in the build sandbox

The zip holds the table and a manifest (contract `gsd-calibration-collection-1`): which cells of the table's own plan
are current in this tree, the cells past the ladders, how many cells of this tree's whole table (ten seeds on every
ladder) are current, and the gate's verdict in plain words (`in_plain_words`). Those words say whether the table is
whole and, where it is not, which cells are not measured and why (failed with its error, held back for memory, or
measured by other code); how many readings are held to a band and inside it, how many refusals the rule requires and
are held, and how many are shown and held to nothing (`rows_judged`); and each place the gate fails, by family, probe
and size, with what was read and what it is held to. The tool prints them, then one line on what to do, and the zip's
path last; `tools/probe_calibration.py --whole` ends on the same lines. `--install-seed` takes a whole table of this
suite and refuses the rest, each with its reason: another contract's, another suite's, one with cells that are not
current under this tree, one without its cells past the ladders, and a reduced one (fewer seeds or shorter ladders
than the whole table); `--partial` takes an incomplete one, deliberately.

## tools/curvature_known_answers.py

The curvature probe against Ollivier's curvature, edge by edge (contract `gsd-curvature-known-answers-1`,
`research/curvature_known_answers.py`): on ten graphs, `measurements/curvature_probe.curvature_per_edge` over the two
degrees beside Ollivier's curvature of the same edge, solved exactly as a transport, judged against
`graph_scale_dynamics/resources/readings/curvature_known_answers_criterion_2.json`. Four seconds. It changes no probe.

    python3 tools/curvature_known_answers.py run --json <out> --md <out>

## tools/decision_index.py

The decisions of a bundle on disk, for the readers that read every decision (842, contract `gsd-decision-index-1`):
`tables/decisions.ndjson.gz` copied once into a SQLite file in a scratch folder, each row's own line kept, and read
from there law by law (`by_law`), each law's latest decision at a size (`latest`), each law's last decision
(`last_of_each_law`), every row in decision order (`every`) or one row by its id (`row`). The readers hold one law's
decisions at a time, so their memory stays flat with the study's size: on 172's last bundle `tools/design_on_a_bundle.py`
went from 1,278 MB to 273, reading as before byte for byte. The disk is the decisions' own size (about 40 GB at 100,000 laws).
A library, not a command.

## tools/diagrams/export_mermaid.js, tools/diagrams/flatten_in_browser.js

A Mermaid chart exported as a flat standalone SVG through Playwright's Chromium (`docs/agent/ENVIRONMENT.md`, section
9); check it with `tools/check_svg.py`.

    node export_mermaid.js <chart.mmd> <out.svg> "<title>"

## tools/design_on_a_bundle.py

A study's design on another study's bundle (841, contract `gsd-design-on-a-bundle-1`): every decision of the bundle's
own campaigns (the controls apart unless `--every-campaign`), law by law in the order they were made, replayed from
its recorded inputs under the policy the design gives (`--design 173`, or a design file), the ledger's state as
recorded. A law is followed until the design stops it; where the design lets it on and the record has nothing later
(the record stopped it, bought another run, or the law was in flight) it counts as going on and is not followed.
By size: the laws followed, the ones a gate that acts under the design would hold back, the ones of those that go on,
the stops by rule, the verdicts of the gates that only record, the laws with a seed cut at its budget, and the seconds
a law takes in the engine, from the chains table. It carries each size's shares to the design's number of
laws (`--laws` for another), with the core-hours, and lists the bundle's scoring laws the design would stop below the
size they score at. A seed's ending is the record's: one the record cut on a budget the design doubles still counts
as cut. On 172's progress bundle it gives back 172's recorded stops under 172's design (about 750 core-hours against
880 committed), and study 173's predictions are taken from it under 173's (12 s, 9,000 decisions). Since 842 it
reads one law at a time from a disk index (`tools/decision_index.py`): 273 MB on 172's last bundle, 1.3 GB before.

    python3 tools/design_on_a_bundle.py <bundle or its folder> --design <study or file> [--laws <n>]
                                        [--every-campaign] [--json <out>]

## tools/dimension_test.py

The dimension test on its known answers (contract `gsd-dimension-test-1`, `research/dimension_test.py`): `measure`
builds and reads one part of a criterion (by default 808's, `graph_scale_dynamics/resources/readings/dimension_test_criterion_4.json`;
`--criterion` takes an absolute path), `judge` reads the measured parts with the frozen rule.

    python3 tools/dimension_test.py measure --part training|held_out --out <file> [--workers 2]
    python3 tools/dimension_test.py judge --measured <file> [<file>] [--json <out>] [--md <out>]

## tools/finite_size_tolerance.py

The settling rule's finite-size slack, fitted from the seed calibration table.

    python3 tools/finite_size_tolerance.py            # whether the committed fits are current
    python3 tools/finite_size_tolerance.py --write    # fit again from calibration/seed_table.json

## tools/knots_test.py

The test of `research/knots.py` on laws nobody had drawn: 320 laws from a search seed of its own, at zero temperature, whose energy a node is least at no link, sorted on paper by whether a small graph can stand alone, then run at N=1,024
and judged by `resources/readings/knots_criterion.json`. The verdict is `knots_judged.json`: two of three bars held. About two and a half hours of a core, and one start of a dense law alone took over twenty minutes.

    python3 tools/knots_test.py [--workers 2] [--json <file>]

## tools/load_dashboard.py

The dashboard under load (1036, `gsd-load-dashboard-1`; the operator, 2026-12-10, a room of a few dozen viewers). It
runs the dashboard's own web and API servers in one process over a timed stand-in database (an overview snapshot
1.2 s, a query 25 ms, a connection 5 ms, a landscape 20 s, a work event every 2 s, the study's scan 2 s; each a flag
or `TIMINGS`), and drives `--viewers` browsers of six connections each, `--tabs` tabs a browser sharing one event
stream, asking as the pages do while shown (the header when the stream says it was built anew and at least every four seconds, each answer sent as what changed; `gsd-load-dashboard-3`) (`--hidden` of them hidden), with the operator pressing make the study
bundle every `--press-every` seconds (0 for never). It says for each route how often it was asked and answered, its
median, 99th percentile and slowest time and its refusals, after the first quarter of the run; the stand-in's queries a
minute and the part of them made on a request's own thread (`in_requests_per_minute`, 0 when every viewer reads a
snapshot); and the API's `/api/capacity` at the end. The sandbox's numbers are the sandbox's: on the research host the
database is slower and the fleet beside it. Since 1039 (`gsd-load-dashboard-2`) every browser opens at once and the
first quarter is said apart (`opening`); `servers` is the servers' process's CPU in cores and its memory over the
counted part; the press's database work, on the operator's lane, is no viewer's; and `judge` (`--judge`, exit 1 with
each miss) holds a run to `TARGET`: the header, the reports' status and the landscape under 300 ms at p99, the opening's
pages under 2 s, no request lost or answered 5xx, the press within 2 s, at most one core, no viewer's request on the
database and, given a run at one viewer, the database work within 5% of it. The capacity lane is two of its runs.

    python3 tools/load_dashboard.py [--viewers 10] [--tabs 3] [--hidden 0] [--seconds 60] [--press-every 8] [--out <file>] [--judge]

## tools/dashboard_soak_reading.py

The dashboard's soak read from a study bundle (1039, contract `gsd-dashboard-soak-1`): the bundle's
`dashboard_record.jsonl`, the dashboard's own record (a row a minute for the API and the web,
`services/dashboard_record.py`), over its latest stretch without a restart, judged against the target of
`docs/agent/past/PLAN_DASHBOARD.md`: every minute at most one core for the two processes, every minute's header p99 under
300 ms as the web answered it, no server error, the press within 2 s, each process's memory within 5% from the first
minute to the last (judged only over four hours or more); with the door's refusals, the most event streams and the
fleet's runs finished and CPU-hours an hour beside it (`tables/runs.ndjson.gz`). It says "holds the target", "holds so
far" (shorter than four hours) or "misses the target" with each miss. A bundle made before 1039 has no record.

    python3 tools/dashboard_soak_reading.py <bundle or its folder> [--json <file>]

## tools/class_rules.py

How few rules tell a dex's classes (1032, `graph_scale_dynamics/research/compression.py`, `gsd-class-compression-1`;
the operator, 2026-12-09 20:08: "whats the smallest possible descriptor for all the observed behavior ... ideally, less
than the amount of terms at play"). It reads a dex's classed laws (each law's eight settled words, `dex.with_classes`)
and grows a tree over each law's own numbers (`class_prediction.law_numbers`: its dynamics, each term's presence, the
sign and size of its coupling, an anchor's degree), the leaf that gains most split first (Gini), a leaf of fewer than
two laws never made; each leaf is a rule. It says, for 1 to 48 rules, the share of the laws whose class the rules
tell, and the share told of laws held out (five folds, `class_prediction.folds_of`); the rules 90% and all the laws
need; the branches that tell the most laws a condition (the classes that compress best, to probe next); each class's
laws per rule; and the same for each start's word alone. `--one-a-zone` reads one law of each zone, its central law
where classed, so a searched zone's points, near copies of one law, count once. The folder's dex carries the reading
at every write (`dex_written`'s `compression`), drawn under the classes on the Dex page.

Since 1043 it also says the classes held out **by zone** (`compression.zone_folds`: five folds of whole zones, so a
searched zone's near copies are never both grown on and held out) and the **behaviours** (`compression.behaviours`:
classes that agree on every start both read, `unsettled` and `refused` agreeing with any word), with their own curve
held out both ways and each behaviour's classes and words (`--behaviours <n>` lists the largest). On dex
`dex_191_2026-12-10T22-17-49Z`: 290 classed laws in 57 classes, held out by zone (108 zones, the largest 53 laws) 43% at
best; 33 behaviours (11 of one, none read two ways), held out by zone 69% with 18 rules.

    python3 tools/class_rules.py <dex>... [--one-a-zone] [--no-starts] [--behaviours 12] [--most 48] [--json <file>]   # 13 s on dex 191

## tools/known_runs.py

Which laws one run stands for (`graph_scale_dynamics/research/run_range.py`, `gsd-run-range-1`; `docs/roadmap/science/known_before_it_runs.md`). A run takes or refuses each
move by the law's couplings times the counts the move changes, so the changes it met bound every law that would have run it, to the bit. `edges` says, for each coupling of a law,
between which values its run stays the same run. `measure` draws blind laws, tells each from the runs of the laws before it, runs every one all the same on the Rust engine and
compares, by a criterion committed first: calls wrong, repeats missed, whether the fleet's own rules end both on one graph, and how the share told grows. The watched runs are on the
Python engine, each checked against the Rust engine's. It keeps every start's rows as they are done, and a second call goes on from them. About two hours on two cores.

    python3 tools/known_runs.py edges <law.json> [--n 64] [--seed 21] [--start empty] [--sweeps 480]
    python3 tools/known_runs.py condense --laws <list.json> [--n 256]   # how many different laws a list holds on shared moves; 4 min on the dex
    python3 tools/known_runs.py measure --rows <file> --json <reading> [--criterion <file>] [--workers 2]

## tools/rule_check.py

Whether a rule turns away what it has no reason to (`gsd-rule-check-1`; `docs/roadmap/science/what_the_rules_turn_away.md`). It draws random laws among those one rule of the blind draw refuses and runs them all the
same; runs laws of degree terms beside the formula that tells their end (`research/degree_prediction.py`); and runs on what was called at rest, stopped at the cap or proved never to move. The parts and the bars are in
`rule_check_criterion.json`, committed before any of its laws was drawn. Every finished part stays in the folder of rows, and a second call goes on from it; `--done-only` judges what is there.

    python3 tools/rule_check.py --rows <folder> --json <reading> [--criterion <file>] [--workers 2] [--done-only]

## tools/measurement_register.py

The measurement register (1050; `graph_scale_dynamics/observability/measurement_register.py`, contract
`gsd-measurement-register-3` since 1058, which gave each entry `of_central_laws`, after 1051 gave it `on_a_graph`):
one data file, `graph_scale_dynamics/resources/register/measurement_register.json`, of
every metric, probe and experiment GSD reads, each with its definition, the code that computes it, the values it owns
in a bundle or a dex, its version, calibration, criterion, vote, cost, the build that added it and whether it carries
over to directed graphs; then the rules that read them and the keys a record carries. `check` says every reference
points at code that exists, no value is owned twice, and, given a dex or a bundle, every value it carries is named (on
the dex of 2026-12-11T09:20:37Z and the bundle of 09:22:44Z: 36 entries, 6 rules, 79 keys, every check holds). `page
--write` writes `docs/MEASUREMENT_REGISTER.md` from the file. How an entry is added:
`docs/roadmap/measurements/measurement_register.md`, "Writing and adding an entry".

    python3 tools/measurement_register.py check [--dex <dex>] [--bundle <bundle>]
    python3 tools/measurement_register.py page [--write]

## tools/doubling_reading.py

A run's last doubling read from its course (1061, `gsd-doubling-reading-1`; `docs/roadmap/measurements/rest_read_on_the_last_doubling.md`):
a chunk ends where the run's length has doubled, so a chain's last two course points are the run at half its moves and
at its end. For every cell (a law at a size from one start, three seeds or more, each certified and off the cap, the
course ending on an exact doubling at the chain's own end): no move (none accepted in any seed), a count unchanged (every seed
with as many edges as before) and, of those, the rearranged (their pieces, loops, degrees, width or edges left of the start did
change; `gsd-doubling-2`, 1124: to 1123 both were called frozen), every seed moved the same way, the mean degree moved past twice its seeds' error, and the doubling before where it is on record;
by size with the median moves a node; and for each probe read at both ends of the doubling from 1,024 nodes, the
cells that moved past their seeds and by more than 0.1. It names the cells that moved most by law. Recorded only, no
vote: a cell that moved is not shown not at rest, it is shown to have been moving until its end. On the bundle of
2026-12-11T23:40:06Z: 890 cells of 386 laws, 230 frozen, 472 the same way, 455 past their seeds. 25 s. Since 1063 the
rule lives in `graph_scale_dynamics/observability/doubling.py` and the tool reads a dex too, whose chain rows carry
their course from 1063 (a dex written before says it holds none).

    python3 tools/doubling_reading.py <unpacked bundle, or a dex from 1063> [--json <file>]

## tools/repeat_reading.py

Which repeat readings of a dex are repeats (1065, `gsd-repeat-reading-1`): a law at a size read more than once
(another campaign, another folder) repeats only where both readings read the same seeds whose chains ran the same
moves. For every such cell whose readings differ it says why: another number of seeds, other seeds or starts, the same
seeds run to another length, a reading with no chain in the dex, or the same moves read otherwise, which is what does
not reproduce. A chain is counted in every folder the dex saw it in (`again`). It also counts the chains that ran with
no time recorded, by campaign and size. On the dex of 2026-12-11T23:53:06Z: 2,205 cells read more than once, 1,007
read otherwise (250 laws): 896 another number of seeds, 85 other seeds or starts, 8 another run length, 18 with no
chain, none the same moves read otherwise; 4,456 of 95,670 chains that ran had no time. 40 s.

    python3 tools/repeat_reading.py <dex> [--json <file>]

## tools/graph_archive.py

The graph archive (1051; `graph_scale_dynamics/artifact_store/graph_archive.py`, `gsd-graph-archive-1`, and
`graph_scale_dynamics/operations/graph_keep.py`): the final graph of every start of each run of a pushed law and of
each class's central law, kept in the folder's `var/graphs` beside its blobs, content-addressed (a graph is filed at
`graphs/<N>/<ab>/<sha256>.gsdg` under the digest its run's record already carries) and append-only (nothing is written
twice). Each run's entry (`index/`) holds its origin: the law and its spec, the way it was run, N, seed, multiplier,
engine, science fingerprint, build, campaign, why it was kept, the seed's verdict and each start's own, and that the
graph is undirected.
`replay` runs an entry again on each engine named and compares every start's final graph byte for byte; `read` runs a
register entry's reader of one graph (the register's `on_a_graph`) over the graphs chosen; `fill` keeps the graphs of
runs the dex records, from a zone benchmark's spec, for each run that reproduces its record to the bit; `export`
writes the entries chosen whole, as a tar that unpacks to an archive. In the sandbox on the dex of 2026-12-11T09:20:37Z:
class Kf6250b's central laws at N=1,024 filled on rust, 69 of 71 runs to the bit (the other two ran a chunk further
than their record, not kept), 478 graphs in 1.6 MB; one replayed on python, rust and c, the same bytes on the eight
starts (276 s, 4.0 s, 3.8 s).

    python3 tools/graph_archive.py [--root var/graphs] held
    python3 tools/graph_archive.py list [--law <fp>] [--n 1024] [--start empty] [--why pushed] [--certified]
    python3 tools/graph_archive.py check
    python3 tools/graph_archive.py replay [--name <entry>] [--engine python --engine rust]
    python3 tools/graph_archive.py read "cycle rank" [--start empty] [--certified] [--out rows.ndjson]
    python3 tools/graph_archive.py fill <zone benchmark spec> [--engine rust] [--n 1024]
    python3 tools/graph_archive.py export --out graphs.zip [--law <fp>] [--n 4096]

## tools/density_reading.py

Study 192's density prediction (1049; criterion `graph_scale_dynamics/resources/readings/study_192_density_criterion.json`,
contract `gsd-density-criterion-1`). For each law of a blind campaign it reads its chain from empty's mean degree at each
size (`tables/rung_readings`), keeps a law whose mean degree lies between 0.05 and 31.5 at three sizes or more, and takes
its rise as the least-squares slope of mean degree on ln N over its mean; a law rises above 0.01. It counts the laws of
each regime (`tables/laws`) first run before and after the cut (`tables/runs`), and judges D1 (at least 90% of the
finite-temperature laws after the cut rise) and D2 (at most 20% of the zero-temperature ones) from 200 and 100 laws. On
the bundle of 2026-12-11T09:22:44Z, before the cut: 808 of 841 finite-temperature laws rise (96%), 56 of 571
zero-temperature (10%).

    python3 tools/density_reading.py <bundle> [--json <file>]

## tools/class_reader.py

949's acceptance of the class reader on a dex (`classes/checked.py`, contract `gsd-class-reader-checked-1`): each
law's 916 class against its class's projection, the classes that would hold two of 916's, the laws moved under
`--orders` random orders of the zones and laws, and the law pairs whose outcomes move under one standard error of
noise (`--draws` draws). `--write <name>` writes the reading into `graph_scale_dynamics/resources/readings/`; on dex
185 it is `class_reader_185.json`.

    python3 tools/class_reader.py <dex.json> [--table <table.json>] [--orders 30] [--draws 20] [--write <name>]

## tools/study_record.py

A study's record from its dex (`research/study_record.py`, contract `gsd-study-record-1`): the dex's sha256 and
science, every law's eight words at its size and at the size above as letters, its scheme 916 class and its zone,
and every zone's status, centre and edges. `--write` writes `study_<study>_record.json` into
`graph_scale_dynamics/resources/readings/` (185's, from dex 185, is the reference 186 is read against);
`--against` compares a dex with a committed record word by word and exits 1 on any difference. The dex is a
`dex.json`, a dex folder or its `.zip`, of any contract `operations/dex.py` reads (991: 187's record, from
dex 187, is the base a study started on 991 or later is read against).

    python3 tools/study_record.py <dex.json | dex folder | dex .zip> --study <id> [--write] [--against <record.json>]

## tools/blind_census.py

The blind draw of a study bundle counted (`research/blind_census.py`, contract `gsd-blind-census-1`): its blind laws
by regime, how far each was read (its largest size), how many score and in which band, the chain each scorer scores
best on and the dimension a twin reads where a twin scores. Read from the bundle's `tables/laws.ndjson.gz` and the
blind campaigns its `study.json` names; nothing is run again. 193's, from its bundle of 2026-12-15 09:26Z, is
committed as `study_193_blind_census.json`.

    python3 tools/blind_census.py <bundle folder | bundle .zip> [--json <file>]

## tools/low_n_reading.py

What a start's reading at N says of the same law and start at 4N (`research/low_n.py`, contract `gsd-low-n-1`): for N
of 1,024, 4,096 and 16,384, whether a start no probe reads stays so (twins and lattices apart), and whether each
probe read at both sizes reads within 0.1. `freeze` grows the rules on the readings a dex imported from other studies
and, with `--write`, writes `low_n_criterion_1.json` into the tree; `read` judges the frozen rules on the readings run
in the dex's own folder, each rule holding where it has no exception there, its exceptions counted and named, and the
hours its dark starts' chains took at 4N said. 193's reading is committed as `study_193_low_n_reading.json`.

    python3 tools/low_n_reading.py freeze <dex folder | dex .zip> [--write]
    python3 tools/low_n_reading.py read <dex folder | dex .zip> [--criterion <file>] [--json <file>]

## tools/healing_scaling.py

The healing in a dex's central section read as a finite-size reading (`research/healing_scaling.py`, contract
`gsd-healing-scaling-1`): each cell (a central law, a size, a start and a damage that took an edge out) by its word at
each length; the share of each word by size and length; cells matched across sizes; the restoring share by the word
the start holds in its law's class; and, once the healing ten times longer is read, each class said as slower,
stopped or open by the counts of its cells that ease at 2,500 sweeps and restore at 25,000. 193's, from its dex of
2026-12-15 09:20Z, is committed as `study_193_healing_scaling.json`.

    python3 tools/healing_scaling.py <dex folder | dex .zip> [--json <file>]

## tools/behaviour_reading.py

What every start of a study's laws becomes, size by size, and what its small sizes say of N=65,536
(`research/behaviours.py`, contract `gsd-behaviours-1`, the reading the Dex page shows of a study that lists its laws).
A start's word at a size is scheme 916's (empty, kept, a line, another, dark, full) on its certified seeds, the row with
the most seeds where several campaigns ran it. `read` prints the words counted by size, the share of starts whose word at
N is their word at 65,536, the plain and the sharp rule from each pair of sizes (256 and 1,024, 1,024 and 4,096, 4,096
and 16,384) with its wrong calls and the hours it would spare, and the classes of eight words at each size: how many,
how many seen once, the chance that the next law is new. `choose` draws the laws a next study lists, by hash, from a
bundle's blind draw, its classes and a dex's, leaving out every law either holds at 65,536; with `--write` it writes
`study_<study>_laws.json`. Since 1107 it refuses a bundle or a dex made on another calibration table (`table_refusal`): the
words lean on the table's references, so the bundle's own table (`calibration/probe_calibration.json` in it, the dex's
`calibration_table.json.gz`) is set against the table in force here by its cells' hash, and the refusal names both; with no
table in force here it refuses too, since without one the words are read on nominal dimensions (they differed on 73 kept
cells of dex 194 read so).

    python3 tools/behaviour_reading.py read <bundle folder | .zip> [--json <file>]
    python3 tools/behaviour_reading.py read <dex folder | .zip> --dex [--json <file>]
    python3 tools/behaviour_reading.py choose <bundle> <dex> --study <N> [--draw 200] [--each 3] [--write]

## tools/study_194_reading.py

Study 194's seven bars (`study_194_criterion.json`, committed a third time at 1093) on its bundle: how many of the listed
laws and of the dex's are read at 65,536, ended below it and why, or still going (a progress reading while any is); **S1** the skip rule
(`research/behaviours.py`, the sharp rule from 1,024 and 4,096: at most 1 in 100 of its calls wrong, at least a quarter
of the hours at 65,536 spared) on the listed laws and the dex's laws not read at 65,536 before, by part too, every wrong
call named; **S2** the same rule without its two
checks, scored; **S3** no word outside the six; **S4** the classes read again on new seeds, scored; **S5** the floor by its
order (`tools/study_193_reading.py`'s split); **S6** no law of the dex differing from its record on a chain of one seed and
one length, with the laws by the largest size that matched; **S7** at least 3 in 4 of the dex's laws read at 65,536 here. Beside S1, its
calls by temperature, zero and finite (1099); and, scored, the degree predictor (`research/degree_prediction.py`) on every law of degrees alone at a
finite temperature, read from empty from 1,024 (1099). Its reading of 194's last bundle is `study_194_reading.json`.

    python3 tools/study_194_reading.py <bundle folder | .zip> [--json <file>]

## tools/study_204_reading.py

Study 204's four bars (`study_204_criterion.json`, committed at 1152 before any start) on its log: **H1** no run is recorded before its end; **H2** at its own temperature (beta 4) a283415b does not come to the sheet at N=1,024 from nothing or from random, but for one seed in eight at the most; **H3** at one of the five colder temperatures half the seeds or more do; **H4** a sheet put there stays. The two seeds the build's trial had run (`seen_before`) count in no bar.
Then, for every temperature, size and start, how many seeds ended as closed sheets, how far above the sheet's energy they stand and from which sweep, and the seconds and changes a run took by engine and build.

    python3 tools/study_204_reading.py <log's folder | .zip> [--json <file>]

## tools/study_203_reading.py

Study 203's four bars (`study_203_criterion.json`, committed at 1150 before any start) on its log: **E1** no run is recorded before its end; **E2** law a283415b as drawn ends as a flat closed sheet in nine seeds of ten at N=64; **E3** no weight holds the sheet beyond where paper says another graph has less energy; **E4** a law between the edges gets there three times
sooner. Then, for every law that was mapped, both edges of each parameter with what its seeds do beyond, the five fastest laws, and the fastest at N=256.

    python3 tools/study_203_reading.py <log's folder | .zip> [--json <file>]

## tools/study_202_reading.py

Study 202's five bars (`study_202_criterion.json`, committed at 1148 before any start) on its log: **B1** no run is recorded before it has settled or hit the degree cap; **B2** law a283415b alone ran, and each run says what it ended as; **B3** at N=64 at least 95 in 100 seeds end as one closed sheet of squares; **B4** at N=64 half of them stand
on it by sweep 5 million and 95 in 100 by 100 million; **B5** at N=256 half by 10 billion and 90 in 100 by 100 billion. A bar holds or fails only where its share's 95% interval and the runs still under way leave no doubt. Then which sheets, from which start, by which sweep, and the seconds and changes a run took by engine and build. The
square start is a sheet already and is counted apart.

    python3 tools/study_202_reading.py <log's folder | .zip> [--json <file>]

## tools/study_201_reading.py

Study 201's four bars (`study_201_criterion.json`, committed at 1146 before any start) on its log: **Q1** no run is recorded before it has settled or hit the degree cap; **Q2** law a283415b settles only as the closed square lattice, from all eight starts at N=64; **Q3** a run of the dex at its record's own length that
never went quiet is its record to the bit; **Q4** 197's V1, V3, V4 and V5. Then what 200's reader tells, and at which sweep the runs of each size went quiet.

    python3 tools/study_201_reading.py <log's folder | .zip> [--json <file>]

## tools/study_200_reading.py

Study 200's four bars (`study_200_criterion.json`, committed at 1145 before any start) on its log: **Y1** no run is recorded before it has settled or hit the degree cap; **Y2** law a283415b settles only as the closed square lattice, from all eight starts at N=64;
**Y3** a run of the dex at its record's own length is its record to the bit; **Y4** 197's V1, V3, V4 and V5. Then the core hours, in how many turns the runs were made, which engine made them, where their random numbers came from, and the longest.

    python3 tools/study_200_reading.py <log's folder | .zip> [--json <file>]

## tools/study_199_reading.py

Study 199's four bars (`study_199_criterion.json`, committed at 1144 before any start) on its log: **X1** no chain is given up: each settles or hits the degree cap, and while some go on the bar stays open and says how many; **X2** law
a283415b settles only as the closed square lattice, from all eight starts at N=64; **X3** a chain of the dex at its record's own length is its record to the bit; **X4** 197's V1, V3, V4 and V5. Then how many runs the chains took, the core
hours of each round, and the chains that ran longest.

    python3 tools/study_199_reading.py <log's folder | .zip> [--json <file>]

## tools/study_198_reading.py

Study 198's seven bars (`study_198_criterion.json`, committed at 1139 before any start) on its bundle: **W1** every law with a class that is not archived has its limits and no sweep failed; **W2** a locked start run once
beside the edge that would end its lock does not move; **W3** nor does any lattice the 13 laws put in by hand were made to lock; **W4** where a locked start is the first to change, nine edges in ten lie where they were
worked out; **W5** seven in ten are the same on a second seed; **W6** two laws in five at zero temperature have a limit in the locality or the share of swaps; **W7** 197's V1 to V5. W1 to W3 have no exception; W4 to W6 are
judged once 100 laws have been swept in the folder. Beside them every edge in a weight by where it falls, with what chance gives, and how many laws have a limit in every parameter.

    python3 tools/study_198_reading.py <bundle folder | .zip> [--json <file>]

## tools/study_197_reading.py

Study 197's eight bars (`study_197_criterion.json`, committed at 1135 before any start) on its bundle: **V1** every start of an ended law ran every size the law ran to N=4,096, but one that hit the degree
cap; **V2** a run ends at rest, at the cap or at its budget, none at a length; **V3** no start the paper says can move is called at rest unmoved under 4,096 times its first length; **V4** none proved unable to
move moved; **V5** every chain's counts add up; **V6** the draw takes only what nothing else waits for; **V7** at least 85 of the first 10,000 laws score; **V8** none scores from the empty or the random start
at a dimension of 1.5 or more. Beside them how many laws have all eight starts to 4,096, and the words every start ended with. `--before` takes a bundle of 196 and compares the laws both hold.
V7 and V8 are judged once the first 10,000 laws have ended.

    python3 tools/study_197_reading.py <bundle folder | .zip> [--before <a bundle of 196>] [--json <file>]

## tools/study_196_reading.py

Study 196's eight bars (`study_196_criterion.json`, committed at 1125) on its bundle: how many laws campaign 0 drew and how many of the first ended, in the
order drawn; **Q1** no run's record holds more than one start; **Q2** the floor by start from 256 (`scheduling/run_length_floor.audit`), none missed;
**Q3** 195's T7 over every chain; **Q4** 195's T8; **Q5** 193's R6 over the bundle's runs; **Q6** no law the gates that hold (`empty`, `disconnected`,
`too_dense`, `nothing_read`) stopped or let through scores; **Q7** at least 85 of the first 10,000 laws score (193's count); **Q8** none of them scores on
the empty or the random start at a dimension of 1.5 or more. Beside them the draw's census (`research/blind_census.py`) and the degree predictor.
Q7 and Q8 are judged once the first 10,000 laws have ended, the rest at any bundle.

    python3 tools/study_196_reading.py <bundle folder | .zip> [--json <file>]

## tools/study_195_reading.py

Study 195's eight bars (`study_195_criterion.json`, committed at 1106 and again at 1107 with T7 and T8) on its bundle, over the 754 members of dex 194 its law list names.
From 1109 each line names its bar beside the letter (`NAMES`: T1 no member differs from its record, T2 no archived law runs, T3 the run-length
floor holds, T4 no seventh word, T5 as many members read at 65,536 as in 194, T6 as many read again by a space probe as in 194, T7 every chain
carries its counts and they add up, T8 every stored mean is its seeds' mean), and the JSON gives each bar its `name`
(a list kept until 1138): how many are read at 65,536, ended below it and why, or still going (a progress reading while any is); **T1** no member
differing from its record on a chain of one seed and one length (as 194's S6); **T2** no chain of any of the 306 archived laws; **T3** the floor
audited seed by seed from 256 (`tools/floor_audit.py`), none missed; **T4** no word outside the six; **T5** at least 619 members read at 65,536
from some start and 402 from all eight, as many as 194 read, every member not read there named with how it ended; **T6** at least 616 members read
again by a space probe at 4,096 or above, every other one named; **T7** (1107) every member chain that ran, at any size to N=65,536, carries its start counts
and its accepted moves by kind, none breaks one of six identities between them (`IDENTITIES`: the accepted moves are its adds, deletes and double
swaps; the end's edges are the start's plus the adds less the deletes; no more of the start's edges lost than the deletes and twice the swaps;
no more new edges than the adds and twice the swaps; nothing lost or new where no move was accepted; no more lost than the moves and the net
change allow), no chain is of a law outside the list, and every reading names one run (`input_artifact`, the `artifact` of one job's chains);
**T8** (1107) every start's stored mean and error of each probe is what its seeds' readings give, to its stored digits, a seed read at two lengths
taken on its longer run, a start whose runs cannot be told apart counted and not judged. T1, T2, T7 and T8 fail at their first exception, T1 on
the check's running comparisons too (a member that differs at N=256 fails it before its law ends); T5 and T6 are counted and judged once every
member is read or ended. On a bundle of before 1107, T7 fails as it must (no chain there carries a count and no reading names its run) and T8
judges what it can: on 194's last bundle 41,776 stored means and errors, 0 differ, 3,150 not judged. **In a progress reading (1110)** what was
still being read when the bundle was made is set apart and named, and fails nothing: for T7 a reading whose run's chain rows the bundle had not
yet taken (its `input_artifact` on no chain row; a reading of two runs stays a failure); for T8 every start of a law and size whose stored
summary covers fewer seeds than ran (`seeds` of the rung row against the seeds with a chain row) or one of whose readings came after the chains
were taken. A bundle's tables are read one after another while the fleet runs (the rungs first, the chains, then the readings), so a seed that
ends meanwhile is in one and not the other: on `study_195_2026-12-20T00-12-11+0100`, 35 readings of 929786bdd909 and 934e7e6a81ab at N=16,384,
whose seeds ran again during the bundle, and the 16 starts of 8e9f520af5e5 and 923f22dec412 at N=16,384 whose summaries then covered 1 and 2 of their 3 seeds. Once every member
is read or ended, nothing is set apart. Scored beside them: the shadow's classes (`research/behaviours.py`, 1105) and the degree predictor. Who leaves the dex and what
moved is `tools/landscape.py` on dex 194 and the dex 195's folder writes.

    python3 tools/study_195_reading.py <bundle folder | .zip> [--json <file>]

## tools/start_brackets.py

What a law's moves did to each lattice it was given, read from the counts a chain keeps since 1107 (1108, `gsd-start-brackets-1`; the build map of
2026-12-19, decisions 3 and 4): in shadow, judging nothing and changing no word or class. For every lattice start of every law, whatever its word, over
its seeds at a size (a seed run at two lengths read on its longer run): **frozen**, no accepted move on any seed; **flickering**, moves accepted and on
every seed under 2% of the start's edges lost and under 2% of the end graph's edges new; **rebuilt**, 2% or more on any seed, said with its kind,
thinned (only the start's edges lost), thickened (only new ones) or rewired (both). The shares are exact fractions of the counts, and a share at 2% is
over. **The barrier is tested before it is used**: at a size where a kept lattice start has its larger share between 1% and 4% on a seed, no bracket
is said, the start is named, and what would have been said is counted beside as read and not said; a start of another word in that band is named and
closes nothing. No bracket is said for a start with a seed that lacks its counts or breaks an identity of T7
(`tools/study_195_reading.identities_broken`). Beside the bracket, deciding nothing: an exact return (moves accepted, the end graph the start graph),
mixed movement (some seeds frozen, others not), still changing (a start edge lost in the late window); the brackets by word and by temperature; the
random start's lost share by size, with no word; from the course (4,096 nodes and above) every crossing of the barrier along a run, by law, size, seed
and sweeps; and for a start that reads a line or dark, seed by seed, whether its largest piece is under half the graph (on pieces, the rule's own
bound) or not (on a giant), a line's largest piece on a giant read as a path, a ring, a branched tree or neither from its leaves, largest degree and
cycle rank. A bundle of before 1107 is refused (exit 2): no bracket is guessed from moves or degrees.

    python3 tools/start_brackets.py <bundle folder | .zip> [--json <file>]

## tools/floor_audit.py

Did every seed of a start run as long as the floor asks (1100; from 1123 a floor is a start's own, and a bundle made by an earlier build is
read by the rule its runs were under: a seed's longest chain, whichever start, against its whole law's)? The floor (`scheduling/run_length_floor.py`) holds a seed's longest chain to the most any
seed of its law ran at a smaller size, from the size the design names (`limits.run_length_floor_from`); the audit reads a bundle's chains table the same
way and splits every seed short of it four ways: ended as the floor allows (its budget, frozen, at the cap), never certified, ran before its floor was
recorded, and missed, each miss named. Exit 3 where one is missed. From 1110 a seed is read on its longest run (its moves, its certificate, its
end and its record time all of that row) against the floor its run could ask when it ended: the most a smaller size of its law ran in rows
recorded before it (a row of the same second was not there to ask). Up to 1109 the floor's time was that of the first row met for the seed that
held it, so 4 seeds of 1152aac1244c and bebb8a381419 at N=4,096 read as missed on `study_195_2026-12-20T00-12-11+0100` though their floor of
7,680 moves a node came from runs at 1,024 recorded 21 to 25 s after they ended; they ran before their floor was recorded.

    python3 tools/floor_audit.py <bundle folder | .zip> [--from N] [--json <file>]

## tools/landscape.py

Did anything change in the landscape between two dexes, one from before and one from after a change of the rules (1096)? The first
line is the answer; then whether the new code still gives the old runs, how many laws moved at each size beside how many new seeds
alone move, and each law that moved, from what to what. Exit 3 where the old runs do not come out the same. The Dex page shows the
same under "two dexes compared". Then (1101) every difference, law by law, none cut: laws in one dex and not the other and why, read deeper,
another class, a start ending otherwise, a probe value moved; `--json` keeps every row. `docs/ARCHITECTURE.md` says how it is judged.
From 1111 a combination no law showed before is weighed against the chance pairs by the same exact count as the words, and laws that
moved where chance was measured on too few laws read "too early to say", never "nothing beyond chance" (the outside review of 2026-12-18).

    python3 tools/landscape.py <dex before> <dex after> [--json <file>]

## tools/range_edges_reading.py

Where a study's engine hours go and what the edge search of the classes' ranges buys (1078,
`research/range_edges.py`, `gsd-range-edges-reading-1`): the chains table's seconds by the part of the focus each
campaign serves (`range_edges.part_of`: the blind draw, the dex read again, the edges, the dex's ranges read again,
the push, neighbours and seeds) and by size; the edge search's laws stepped to N=4,096 and read again at N=16,384, the
edges held and moved there; three choices priced against all the hours (no edge map, the edges not read again at
16,384, every step read there too), a quarter marked; and along each line of steps judged alike, whether a start's
probe moved past three combined errors from the centre's. On 193's first bundle: 40.4% edges, no edge map saving
40.4%, 27 of 38 lines moving before the word. 3 s.

    python3 tools/range_edges_reading.py <bundle> [--json <file>]

## tools/study_193_reading.py

No command: the two checks of study 193 that later readers borrow. `r1`: no size of a law and start from 1,024 ran a
chain fewer moves a node than a smaller size of it did, with why each chain that did was under its floor (`split`: it
never passed its certificate and ended at its ceiling; it passed before the longer run of the smaller size was
recorded, in another campaign or in its own; or it passed after, the floor's own miss), read by study 194's S5. `r6`:
the share of core-hours given up and the runs that waited while a later tier began, read by study 196's Q5. The other
bars of 193 are judged and their readers left the tree (`docs/agent/TOOLS_ARCHIVED.md`).

## tools/start_table.py

A bundle's classes take the numbers of the folder's class register it carries since 1013 (`dex.py classes`;
`tables/class_register.json`). Each start of a bundle's blind draw, size by size, as Home drew it from 1006 to 1007 (`observability/start_table.py`,
`gsd-start-table-1`): from `tables/chains.ndjson.gz`, the chains of the campaigns `study.json` names blind, the number
that ran, the share that ended with no edge, a chain's seconds at the median, at the 90th percentile and in all, the
median moves, the median chain's mean degree at its end (twice its edges over N), and each size's median seed memory
(the last whole attempt's peak). Home no longer draws it (1008); a test reads a folder's chain rows through the same
`cells_of` a bundle's take. Read on 189's last bundle at 1006 (1 s, the blind batches 1 to 4; the focus's campaign 5 is
not the blind draw's) and on 190's of 08:04:07Z at 1008.

    python3 tools/start_table.py <bundle | bundle folder | bundle .zip> [--measure <a measure or all>] [--json <table.json>]

## tools/dex_history.py

A dex's tree of times (`operations/dex_history.py`, contract `gsd-dex-history-1`), read from its own chain runs and
laws: for each law, size and start, the first and last time a run of it was recorded, its runs, seeds, certified and
refused seeds; for each law how many times it was verified, first and last, by which builds and rules; the classes in
the order they became known. A run from before 994 carries no time of its own and is dated by the bundle or dex it came
in (`dated_by_source`).

    python3 tools/dex_history.py <dex.json | dex folder | dex .zip> [--json <tree.json>] [--classes 20]

## tools/starts_check.py

The starts' reading checked on graphs whose answer is known, against the references the calibration table's cells
give (`docs/ARCHITECTURE.md`, "Calibration"): this folder's table, or another's with `--table`. The references are
measured by the fleet with its table, at its first start; no command writes them. Its chains are the starts a law
runs (`measurements/starts.run()`), and its criterion by default
`graph_scale_dynamics/resources/readings/starts_known_answers_criterion.json`. About eight minutes on two cores.

    python3 tools/starts_check.py check --judge <criterion> [--out <file>] [--table <a calibration table>]
        [--first-seed 10 --sizes 1024,4096,16384]   # held out: reported, not judged

## tools/film.py

A film of one chain of a law, from a dex (1115, on `research/film.py`, contract `gsd-film-6`; the operator's films of 2026-12-20). It
runs the chain's seed again by the engine from its start (empty, the random start as `given`, or a lattice start by its name), building
the start as the fleet builds it from the family the record names, to the moves the record ran; reads the graph at stages spaced evenly
in the logarithm of the sweeps (220 asked, fewer where they round to the same sweep) and drops each once drawn; refuses (exit 2,
nothing written) where the last stage is not the record's end (edges, largest degree, pieces by size), where the record's moves are not
whole sweeps, or where it ended at the mean-degree cap. Each stage is laid out until it settles; the dots move only between stages that
keep at least half their edges, else the film cuts with a fade of three frames and says so on the frame. The head is the law page's:
the name (`law_code.name`), the composition (`law_label`), the rows of temperature, locality (also where it is 0) and global moves, and the dimension and mean degree of the graph it starts from; under it
the sweep, mean degree, H per node (the chain's own energy over N, with its lowest where the law has a floor), junctions, the share
of moves accepted, the largest piece and the pieces; above the bottom plot, how many nodes have each degree, in its colour (1126). It runs no sweep past the record's end (1145); the JSON beside it says whether the run had settled there. It runs on the fleet's engine (1126; the Python engine before). Written as H.264 (matplotlib draws, imageio-ffmpeg encodes) with a JSON beside it of what each stage
read (`course`). The law C9 334e~03cad673~cdca from empty at N=256 on seed 15: 150 stages, 1,282 frames, its end its record's,
in 86 s here.

    python3 tools/film.py <dex folder or .zip> --law "<name as the law page writes it, or its id>" --n <N> [--start empty]
        [--seed <seed>] [--stages 220] [--out <file.mp4>]   # default: films/C<class>_<short id>_N<N>_<start>_seed<seed>.mp4

## tools/film_covers.py

Gives films already made their last frame as their picture in a file manager, in place of a frame from early in the film (1126, 1132; the operator, 2026-12-22 00:44 and 08:37). It takes folders
or films by name. **The cover**: `film.cover` reads the last frame and writes it beside the film's own pictures as an attached picture (`covr` in the MP4) without encoding a frame again, and
refuses where the pictures' SHA-256 is not the same as before; a film with a cover is left (`--again` makes it anew). **The thumbnail**: `film_thumbnails.keep` writes the same frame into the
desktop's store (`docs/ARCHITECTURE.md`, "Films as queued work"), for a film whose thumbnail there is not of its last frame, or not of the file as it stands (renamed, changed). Either moves the
file's time by one second, so an open window reads it again and the files keep their order; a second run changes nothing. The last line says how many it wrote and what the store held before. A
file it cannot read is named and left as it was (exit 1). The fleet does both for the films it makes (`films.kept_in`, `films.keep_every_film`).

    python3 tools/film_covers.py <folder of films, or films> [--again]

## tools/fleet_reading.py

How a study's fleet spent its simulations, from a study bundle's table of runs, and between two bundles: each size's
attempts and wall hours, the two halves, the runs begun by hour, the seeds queued, when the fleet stood (the supervisor's
log) and how the folder ran (`evidence/operations.json`). From 1109 it also lists the
stretches of 5 s or more in which 4 or more of the slots stood free while seeds were queued, from the telemetry's
occupancy (runs and analyses together) and the runs' own times, with the fewest in flight and the lowest CPU of each;
and, for a folder of 1109 or later, what held the claims then (`observability/fleet_stalls.py`, below in
`docs/ARCHITECTURE.md`). On 195's first bundle of the host: 14 such stretches, 388 s in 1.08 hours, 7.6% of the slot
time free; the longest, 81 s from 20:43:09, is the bundle's own report draining the fleet. Log lines on either clock
are read (`stamped_lines`). For a folder of 1112 or later it also says why the waiting seeds were not taken, by the first
clause of the claim each failed, in how many moments and at most how many seeds, what the idle slots last tried, and the
fleet's mode; moments recorded before 1112 are counted apart. From 1116 it also counts the moments in which every
claimable seed lay above the size the dex was open to, by that size; moments of before 1116 say it was not recorded. On
195's bundle of 2026-12-20 20:49 (on 1115) it read 6 stretches, 668 s in 5.3 hours: three were the restarts for 1113,
1114 and 1115, and three (431, 53 and 33 s) seeds at 65,536 waiting on the dex's open size.

    python3 tools/fleet_reading.py <bundle> [--against <an earlier bundle or its reading>] [--json <out>] [--md <out>]

## tools/gate.py

The gate's two lanes, one command each (`docs/OPERATIONS.md`, "The gate's two lanes, on any host").

    python3 tools/gate.py fast [--allow-skips] [--since <rev>]   # what changed since the build, and the release's checks
    python3 tools/gate.py full [--allow-skips]                   # every test, PostgreSQL's lane beside the rest

## tools/gate_variants.py

The gates under other settings, on a study bundle (838, contract `gsd-gate-variants-1`; the roadmap's reading of 172:
"the fact gates on three sizes in a row against one and four", "one die against 171's separate dice"): every decision
of the study's own campaigns (the controls apart unless `--every-campaign`) replayed from its recorded inputs
(`decisions/replay.replay`) with one policy setting changed (`--variant key=value`, or `key=flip` for a switch;
`fact_sizes_in_a_row=1`, `fact_sizes_in_a_row=4` and `one_die=flip` by default), the counters as they were. It counts
the decisions that move, by size and from what to what, and each law whose fate changes (stops where it went on, or
goes on where it stopped) at the first size it would, by id. It is first order: a law the setting would stop earlier
has no later decision to read, and one it lets on has none past where it stopped. It streams the decisions table, so
its memory stays flat (39 MB and 11 s on 171's progress bundle, which it reads as 835 did: with one die, at 1,024, 45
laws stopped would have gone on and 28 that went on would have stopped).

    python3 tools/gate_variants.py <bundle or its folder> [--variant <key=value> ...] [--every-campaign] [--json <out>]

## tools/gates_map.py

The map of gates and streams, drawn from the code.

    python3 tools/gates_map.py            # write docs/diagrams/gates_and_streams.json and .svg
    python3 tools/gates_map.py --check    # exit 1 when the committed map is not what the code says

## tools/gsd_pgdata_cow.py

Copy-on-write placement of PGDATA, and moving it to a nodatacow directory.

    python3 tools/gsd_pgdata_cow.py inspect
    python3 tools/gsd_pgdata_cow.py migrate [--yes]

## tools/import_anchors.py

Import anchors from another GSD folder, read without changing it.

    python3 tools/import_anchors.py <the other folder> [--picks <file>]

## tools/lattice_starts_known_answers.py

The six lattice starts of study A, each built at the ladder's sizes from 1,024 to 65,536 nodes and read by every probe
as the fleet reads the graph of a chain from a given start (contract `gsd-lattice-starts-known-answers-1`,
`research/lattice_starts_known_answers.py`), on three seeds, judged against a criterion
(`--criterion`, none in the tree): which probes read and which refuse, and whether each cell's median lies in the band of the start's dimension. About five minutes on two cores. It
exits 1 when the reading does not pass. It changes no start a campaign runs.

    python3 tools/lattice_starts_known_answers.py run --criterion <criterion> --workers 2 --json <out> --md <out>

## tools/ledger.py

The calibration ledger (`docs/ARCHITECTURE.md`, "The calibration ledger"): the append-only record of every probe
group's readings on the known families, one file a group and fingerprint under `calibration/ledger/`. Nothing in it is
rewritten; a probe that changes files its readings under its new fingerprint beside the old.

    python3 tools/ledger.py from-table [--table calibration/seed_table.json]   # file the table's cells, measuring nothing
    python3 tools/ledger.py status [--max-nodes 65536]                          # cells held and missing, by group
    python3 tools/ledger.py measure --group quantum_walk [--max-nodes 65536] [--workers 16] [--limit 100]
    python3 tools/ledger.py attest --group quantum_walk [--sample 8]            # re-measure, file the agreement
    python3 tools/ledger.py verify                                              # every file's hashes and chain
    python3 tools/ledger.py snapshot                                            # the roots of the current view

`from-table` files each cell under the fingerprint that measured it (the table's analysis and estimator), once: run
again, it writes nothing and names any cell held with other values. `measure` takes only the cells the group's current
fingerprint does not hold, so an interrupted run resumes where it stopped. `attest` exits 1 when a re-measured cell
disagrees beyond the tolerance. `snapshot` prints `root` (the records: who measured what, when) and `content_root`
(the values alone: two hosts that measured the same cells under the same fingerprints to the same bytes print the same
`content_root`).

## tools/leftovers.py

What fleets have left running on this host, by folder, and ending them.

    python3 tools/leftovers.py                   # every fleet process of yours, by folder: live or gone
    python3 tools/leftovers.py --end-gone        # end those whose folder is gone (what every start does)
    python3 tools/leftovers.py --end <folder>    # end every process of a folder that will not start again

## tools/operator_units.py

Each operator's own unit: its typical energy change a move on a reference sparse graph.

    python3 tools/operator_units.py            # print the table
    python3 tools/operator_units.py --write    # write graph_scale_dynamics/resources/calibration/operator_units.json

## tools/score_known_answers.py

What "settles" means for the score (`observability/law_score.py`), judged on known answers committed first
(`graph_scale_dynamics/resources/readings/score_known_answers_criterion_3.json`; its reading,
`docs/readings/score_known_answers_3_judged.md`, names the table it trained on). It sets each probe's relative margin at
each ladder size, and the Einstein relation's tolerance, from the calibration seed's exact lattices and fractals by the
criterion's rule, writes them to `graph_scale_dynamics/resources/calibration/score_margins.json`, and judges them on
the criterion's seventeen structures on seeds 51 to 53. Since 846 it also trains the score's reach rule (q, twice
the widest excess of the table's lattices, the margins' `reach` block since 848) and judges the score's rules of 846 on
criteria 4 and 5 (`score_known_answers_criterion_4.json` and `_5.json`, their pages in `docs/readings/`): the
seventeen structures again, with their reach, and strips, tubes, trees of long paths and soups of cycles built to fool
a probe. `measure` builds and reads criterion 5's structures and crossovers (`research/probes_known_answers.measure`,
219 reads, 31 minutes on two workers in the sandbox) and writes their rows; the reading itself takes a second. It
exits 0 when criterion 3 passes; criteria 4 and 5, kept as they were judged, are printed beside it.

    python3 tools/score_known_answers.py                     # the reading, printed; writes nothing
    python3 tools/score_known_answers.py --write             # the margins and their reach rule, three judged files and pages
    python3 tools/score_known_answers.py measure --workers 2 # build and read criterion 5's structures

## tools/conditions_reading.py

No command: what `tools/schemes_compared.py` reads of a bundle (913): its focus (`focus_of`), a campaign's laws with
their chains rebuilt from the rungs and the chains tables (`campaign_laws`), and every step of every search
(`searches_of`).

## tools/dex_changes.py

What changed between two dexes (914, contract `gsd-dex-changes-reading-1`, on `operations/dex_changes.py`,
`gsd-dex-changes-1`; asked on study 182's page, whose dex went from 2.8 to 3.8 MB with the same laws). Each dex, an
archive or its folder, is viewed law by law (its code, the largest size a chain of it ran, how often it was verified
chain by chain with nothing differing, its class from the conditions it carries, whether it holds a fingerprint)
with its zones and the bytes of each part written compactly; the two views are compared: laws new and gone, laws
read to a larger size, laws verified once more, laws classed for the first time or moved to another class (listed,
was and now), zones new, and which parts grew. The same comparison is carried in every dex a folder writes, against
the dexes and bundles it read in (`changes`, shown on the Dex page). Between 181's dex of 07:14Z and 182's of
11:09Z: the same 249 laws, 248 verified once more and classed for the first time, conditions 0.26 MB and
fingerprints 0.14 MB of the growth. A few seconds.

    python3 tools/dex_changes.py <dex before> <dex after> [--json <out>]

## tools/dex.py

The dex outside a folder (882, `operations/dex.py`). `make` reads any number of dexes and study bundles, old or new,
and merges them into one new dex: every law that scores in any of them by its spec, every code and every reading of
its score with the source and science that read it, its chains (what a run again must reproduce) and rungs, the
regions; its score stands only where a part of the dex's science read it (this tree's science unless `--science-of`
names a part). `show` prints a dex's or a bundle's laws best first, with their checks.

    python3 tools/dex.py make <dex or bundle>... --out <folder> [--label 174_176]   # writes dex_<label>_<utc>.zip
    python3 tools/dex.py make <dex 189> --heal <dex 187> <the dex of 191's folder> --out <folder> --label 189_191
    python3 tools/dex.py classes <dex or bundle> [--top 25] [--json <file>]
    python3 tools/dex.py heal <record dex> <the dex of the folder that read it again> [--workers 16] [--json <file>]
    python3 tools/dex.py show <dex or bundle> [--top 25] [--json <file>]
    python3 tools/dex.py zones <dex or bundle> [--radius 0.1] [--as-verified] [--top 10] [--json <file>]
    python3 tools/dex.py register <dex> [--top 25] [--json <file>]

`classes` (1002) reads a dex's laws by class: each law's eight settled words, read from its own readings at 4,096 and
16,384 where the dex does not hold the folder's class reading of it (`dex.with_classes`), the classes largest first
with their words and the regions their laws' zones mapped, and how many laws are not classed; `--json` writes the
class table. `make` writes the table and each law's trail into the dex it makes. On the dexes the operator sent on
2026-12-07: 189's 141 laws in 7 classes, 188's 56 in 2, 187's 376 in 142 (one not classed).

Since 1029 `make` is `operations/dex_press.press`, the press the Dex page's merge button runs (this folder's newest
dex and the dexes ticked in the import folder, written into the export folder as `dex_<studies>_merged_<utc>`); with
parts after the first it prints how many of each part's classes matched a class of the parts before it by their words.

`make --heal <record> <dex>` (1024, `heal.applied`, `gsd-heal-applied-1`) merges the record healed by the dex of
the folder that read it again after the parts named: each row with its seed's verdict, the readings made there taken
for a law every seed of which is verified or healed, none for a law with a seed that differs, the record's rows kept
beside as unverified prior, and the log in the dex's `heals`; the parts named keep their class numbers and the
healed record's classes are matched to them by their words. It prints the verdicts, the law verdicts and how many
classes matched; every class in the table it writes holds its centre and bounds (`dex.class_groups`).

`heal` (1003, `operations/heal.py`, `gsd-heal-reading-1`) reads a record against the dex of a folder that read it
again (a study with the record in its import folder, as study 191's folder holds dex 187 since 1026): each seed of the record,
by size, is **verified** (certified here, every chain the record holds of it run here at the record's own length with
the record's counters), **healed** (certified here at another length: the reading here replaces the record's),
**differs** (certified here at the record's own length with a counter apart: neither taken until read again),
**refused** (not certified here, nor its longer chain) or **unread** (not run here yet); the zero-temperature seeds
healed longer here; the laws whose class the reading here changes; and what reading the rest would cost, each size's
unread seeds at the record's own seconds (the host's) scaled by the work the seeds read here took against the
record's work of them, over `--workers` workers. Only what the healed folder ran is read as run here: its own
study's chains and readings, never the record's rows its dex carries; a seed continued past its first length is
judged by its last run and compared at the record's length wherever a run here has it.

`make --verify-to N` (888) writes the size a study reading the dex in runs its laws again to; without it a study reads
them to the ladder's base, N=4,096, and a level below the base is the base. `show` says the level a dex carries.

`zones` (887) reads the first zone's rule (`operations/zone_choice.py`) on a dex: its laws grouped by term set, each
group's centre and how many laws lie within the radius of it, and the zone a study reading the dex in first would
choose with its line. A law counts as confirmed where its checks in the dex agree and none differs; `--as-verified`
takes every law as confirmed, as a fresh study will find them if no chain differs. On 177's dex of 2026-11-26
19:33Z it reads, with every law confirmed, 29 laws within 0.1 of S176-C12-G100 (45 of its term set) ahead of 28 within
0.1 of S177-C12-G1015 (34) and 25 of S176-C11-G4 (31), three standing controls left out.

`register` names each law the dex holds back with where it came from and why (1042, `held_back.held`, each with its
spec). `register` (918) reads a dex as the register of zones (`operations/register.py`): how many zones of each status
hold how many laws, the readings by size with how many the folder that wrote it ran and how many it imported, how
the dex it read in was taken, then the zones by their deepest reading (status, laws, readings, whether verified
there and how, its central law or first code, its class and the class found for it) and the outcomes and classes
found. A dex of `gsd-dex-1` holds no zones: its laws are put into zones by its mapped regions and the rest each
alone, and the first line says so. `--json` writes the register's document.

A folder writes its own dex into `export/` when it changes (a zone mapped, a push ended, a class added, a law or
a zone verified), at most every ten minutes, else once a day, and on the Map page's "write the dex now"; it keeps
the newest of each of the last 24 hours and 7 days and of the month before. This tool is for bundles that sit on a
disk with no folder running. `make` writes the dex of contract 3 (946) and reads every contract.

`convert` (946) writes a dex in contract 3, 4 or 2 (4: contract 3 with one root over the whole manifest, which a folder before 972 does not read) from a dex of any contract, under its own name in another folder,
nothing in it changed: contract 3 is the same register as rows (`operations/dex3.py`): `manifest.json` with each
table's rows, columns and sha256 and one root hash; the zones and their laws; one row a distinct reading beside where
each was made; the chain runs by column; the calibration table byte for byte, the dex's own, else `--table`, else
this folder's when its cells are the ones the dex's science names. Dex 185 is 5.2 MB as written and 4.0 MB in
contract 3 with its 7 MB table inside; to contract 3 and back it reads the same in every field.

    python3 tools/dex.py convert <dex> --out <folder> [--to 3 | 3r | 4 | 2] [--table <probe_calibration.json>]   # 3r: the rooted 3 (1020); 4: the dex of each start (1021)

## tools/outputs_of_a_law.py

What this tree puts out for one law: the sparse anchor law grown from five of the eight starts on both engines (64
nodes on the Python engine, 64 to 1,024 on the Rust one, two seeds), each start a run of its own as the fleet runs it
(1123): each run's envelope, metrics, curves and chain record, each seed's joined metrics, and the law's readings and
decision made from them. Its design is
`tests/fixtures/a_design_of_four_starts.json` (empty, random, square, cubic, 4D; since 823, when it replaced the
starts of build 755 and the record was written again on the untouched tree with the new design first). Clock readings are left out and long arrays folded to a
digest, so two runs on one tree write the same bytes. It is how a change that should move no output, or only named ones,
is held: each build is held to the record the build before it wrote (`--write` on the untouched tree first, then
`--against` it after each step; 797 against 796's).

    python3 tools/outputs_of_a_law.py --write <file.json or file.json.gz>
    python3 tools/outputs_of_a_law.py --against <file an earlier tree wrote>   # names every output that changed; exit 1 if any

`--against` compares the two files key by key, every name as written: a renamed key is a change (822).

## tools/package_release.py

Validate the tree and write the numbered source archive, `GSD<N>.zip`.

    python3 tools/package_release.py --output <dir>          # the full lane, then the archive
    python3 tools/package_release.py --fast --output <dir>   # the fast lane (never two releases in a row)

Refused in a folder where a fleet or a dashboard is live (`tools/gate.py`'s refusal), and while a switch that makes a
test write its own fixture is set (`GSD_WRITE_REPORT_SNAPSHOT_FIXTURE`). Since 742 it also refuses: a tree that moved
while its lane ran (every shipped file but those the release writes, hashed before the lane and checked after); a
moved `tests/fixtures/committed_readings.json` its notes do not name, against the last build's record of its
files; and `--skip-tests`, `--skip-compile` or `--skip-wheel` without `--no-bump`, which then
writes `GSD<N>_unverified.zip` and spends no number.

Since 748 one tree packs to the same bytes: members in path order, mode 644 or 755, and one time for the whole build
(2026-01-01 00:00 UTC plus the build number in seconds, a zip's own clock counting in twos). Since 1136 the archive is a
.zip and holds plain files only: a link, or a file reached through one, is refused. The archive is checked
against the hashes taken before the lane (`tested_tree`), and only the files the release writes itself against the
tree as it is, so a file that moved after the lane cannot ship. Since 837, in a git checkout it ships only the files
git tracks, and names every file it left out (`left out, not tracked by git: ...`), so a host's or a tool's leftovers
in the tree never reach an archive; an unpacked archive with no git ships what it holds.

## tools/apply_build.py

Puts a build into a folder (1136): the script the operator keeps on their host beside the archives. It takes a `GSD<N>.zip`, and an older
`GSD<N>.tar.zst` where the host has `zstd`; it needs nothing of the tree and no package, so it can be copied anywhere.

    python3 apply_build.py GSD<N>.zip [<folder>] [--yes] [--older]

With no folder named it is the one it is started in where that holds a build, else a new `graph_scale_dynamics_build_<N>` beside the archive.
It refuses an archive of any other shape, a folder that holds files and no build, and a build older than the folder's (`--older` allows it).
It says how many files are new, changed and gone, names the ones changed in the folder since its last build, and asks before it writes. It
writes only the build's files, `BUILD_NUMBER` last, and removes a file only where the folder's last build shipped it, the new one does not,
and nobody changed it: the database, `var/`, `import/`, `export/` and `video/` stay. Where the folder is a git repository of its own it
commits those files as "Build <N>" and tags `build-<N>`. It reads every file back before it says it is done.

## tools/cap_trial.py

The laws of a dex with nothing left to read, a start of which hit the degree cap, that no trial has tried yet (1137): each such start run once at N=1,024 on the engine with the cap at 96. It says for each law whether
it only runs away, and writes the trials in the form of `cap_trials.json`, which decides whether such a law goes to the archive.

    python3 tools/cap_trial.py <dex folder | .zip> [--json <file>]

## tools/ends_told.py

How a law ends told from the law alone (`research/ends_told.py`), and which terms make which end (`classes/links.py`), both on a dex. It prints, for each start, how many ends are told right when every law with
a class is told from the ones of **other terms** than its own, beside always saying the commonest word; how many of those said to be certain, and of those said to be sure. With `--before` it tells the laws classed
since an older dex by the laws that one holds, which is what a folder does by itself each time it writes its dex. Then each term with its side: the ends its sets of terms reach more often than chance, seldom, and never.

    python3 tools/ends_told.py <dex folder | .zip> [--before <an older dex>] [--json <file>]

## tools/class_limits.py

How far a law can go in each of its parameters (1138): for the centre of every class of a dex, or for the laws named with `--law`. `--paper` prints what is worked out of each weight and runs nothing
(`research/class_limits.py`). Without it each law is swept on the project's engine (`research/limit_sweep.py`: about 450 runs of one start at N=1,024, some ten minutes of one core, fewer at zero temperature, where one run
answers for the weights beside its own), and `--json` keeps what was run in the form of `class_limits_run.json`. The last lines count the starts that end more than one way on five seeds of the law as drawn. A folder whose study asks for it does the same by itself (`operations/limit_sweeps.py`).

    python3 tools/class_limits.py <dex folder | .zip> [--law <id>]... [--paper] [--workers N] [--json <file>]
    python3 tools/class_limits.py <dex folder | .zip> --read <file --json wrote>   # its edges beside the ones worked out, and beside chance

### A law's temperature

Which temperature brings a law soonest to its lowest energy and holds it there, and whether one that changes along the run is sooner (1163; `research/temperature_search.py`). It takes the file a law's page saves, looks at N=64 and N=256, and says the best of each and
the line the best beta follows with N. Stopped, it goes on from the rows in its folder. For `a283415b` it took 2.1 core hours at N=64 and 5.7 at N=256. A folder whose study asks for it does the same by itself (`operations/temperature_profiles.py`).

    python3 -m graph_scale_dynamics.research.temperature_search queue <law file>... --rows <folder> [--n 64] [--cores N]

## tools/seeds_agree.py

How often the seeds of one start end in different words, by campaign and size, and how many laws hold such a start (1142; `research/seeds_agree.py`). First read on 196's log: 6.2% of the blind draw's starts at N=64,
0.4% at 4,096, none at 65,536 (`docs/agent/past/STUDY_196_READING.md`). `--named <N>` names the split starts of a size.

    python3 tools/seeds_agree.py <log> [--named 4096] [--json <file>]

## tools/to_zip.py

An older `.tar.zst` (a dex, a study bundle, a build) as a `.zip` of the same files (1136), each checked by its digest; the older file stays.
Only a host with the `zstd` program can run it, and nothing else needs it: a dex or a bundle put into `import/` is read either way there.

    python3 tools/to_zip.py <archive.tar.zst>... [--into <folder>]

## tools/partial_rows.py

No command: the rows a long run has so far, written when it fails, for the tools that run for hours.

## tools/planted_faults.py

Stable's first half, run right before study A (made at 838, contract `gsd-planted-faults-run-1`): each fault of `tests/fixtures/planted_faults.json`
planted alone in a scratch copy of the tree (a git worktree of HEAD outside the tree, the uncommitted files copied in,
`calibration/probe_calibration.json` with them), and the tests that read the fault's module run there with
`PYTHONPATH` on the copy and `-x`: caught when one fails, let by when all pass. A fault's tests are every unit and
scientific test file that names its module (`through_its_readers`: and every module that imports it), unless it lists
its own. Each test set runs once unplanted first; a set that fails unplanted is said and its fault not judged. Then
the file is given a neutral edit (a line `PLANTED_NEUTRAL_EDIT = None` at its end), and every test that fails on it
holds the file's bytes (a fingerprint, the science freeze, a recorded hash), not what the code does: it is set aside
(`--deselect`) for that file's faults and counted in the record, since it would catch any edit. A
fault's site must be in its file exactly once, and its file in the science freeze
(`tests/unit/test_the_planted_faults_are_planted_where_they_say.py`). Each fault names the numbers it would corrupt
(`tests/fixtures/numbers_and_checks.json`, below). Exits 1 if any fault is let by. Every test set runs whole twice
(unplanted and with the neutral edit) before its faults, so the whole list takes a few hours on two cores (838's
partial run: the 21 files that read `measurements/estimators.py`, about 12 minutes a whole run); the tree itself is
never written.

    python3 tools/planted_faults.py [<fault id> ...] [--list] [--json <out>] [--md <out>]

`tests/fixtures/numbers_and_checks.json` is the other half: each number the paper states, the code it passes through
(the science freeze's files) and the checks that hold it, each a known answer, two implementations that agree, or a
replay (`tests/unit/test_every_number_is_traced_to_a_check.py` holds every named test to exist).

## tools/positive_control.py

The positive control and the other controls' check (`docs/OPERATIONS.md`, "The controls").

    python3 tools/positive_control.py laws --output var/specs/positive_control_laws.json
    python3 tools/positive_control.py check <study bundle, or its folder> [--json]   # what the folder judged of each campaign of known answers
    python3 tools/positive_control.py sandbox --sizes 4096 16384 --seeds 1 [--criterion <file>]

## tools/postgres_instance.py

The folder-contained PostgreSQL: a server in an unprivileged user namespace, reached over a Unix socket.

    python3 tools/postgres_instance.py ensure | up | down | stop | status | logs
    python3 tools/postgres_instance.py runtime            # whether user namespaces work here
    python3 tools/postgres_instance.py reset-credentials  # re-key the cluster; refused while the folder's fleet runs

The server runs as PID 1 of its own PID and IPC namespaces, so `postmaster.pid` always names PID 1 and PostgreSQL's
own data-folder lock cannot tell a live server from a stale one: a second server in another namespace would take the
folder. Since 748 the start takes an exclusive `flock` on `instance/postgres/server.lock` and hands that descriptor to
the server, so the lock lasts exactly as long as some process of the server holds it. A start while it is held starts
nothing, and `status`, `stop` and `main.py reset` call the server running while it is held (or while a server started
by 747 or earlier, which holds no lock, is alive by `supervisor.pid`). The lock file records the supervisor's pid and
the server's log, which `logs` and the fleet's database watchdog read; a stop with no usable record finds the server by
the processes that hold the lock. A failed `reset-credentials` writes `scram-sha-256` back and has the server read it
(SIGHUP to the postmaster), or stops it, so no server is left accepting `trust`. `.env.postgres` is written to a
temporary file, flushed to disk, renamed, and the folder flushed after.

## tools/prepare_environment.sh

The agent sandbox's bring-up, run as root (`docs/agent/ENVIRONMENT.md`, section 10).

    setsid nohup ./tools/prepare_environment.sh > /home/claude/prepare.log 2>&1 < /dev/null &
    ./tools/prepare_environment.sh --check

## tools/probe_calibration.py

The calibration table by hand, the pipeline trial and the sweep scan.

    python3 tools/probe_calibration.py --whole                         # the table whole, collected; then it stops
    python3 tools/probe_calibration.py --probe-ladders                 # the suite: resume or complete
    python3 tools/probe_calibration.py --probe-ladders --recompute     # deliberate full regeneration
    python3 tools/probe_calibration.py --extend                        # rungs past the ladders, to about 4 M
    python3 tools/probe_calibration.py --structure                     # census of every cell that lacks one
    python3 tools/probe_calibration.py --margins                       # d_s's two AICc margins on every cell
    python3 tools/probe_calibration.py --probes                        # pipeline trial (seconds)
    python3 tools/probe_calibration.py --sweep-scan                    # ESS against sweep budget

**`--whole` is the calibration build's one command** (767; the recipe is `docs/OPERATIONS.md`, "The calibration
table"). It runs, in order, the three functions the flags beside it and the collector run: the suite on every family's
ladder at ten seeds (`calibration/suite.run_suite`), the cells past the ladders (`calibration/extension.run_extension`)
and the collection (`tools/collect_calibration.collect`). It ends on the gate's verdict in plain words and the one
file to send, and starts nothing else: no PostgreSQL, no study, no fleet. The table is written after every cell, so
the same command goes on from where it stopped and measures no finished cell again; typed on a whole table it
measures nothing and collects again. A table of another suite found in its place is copied under
`var/calibration/history/` and a new one is measured. It takes `--workers` and `--var` only; any option that would
make another table is refused. Exit 0 when the table is whole and the gate passes, 1 when a cell is not measured or
the gate fails, 130 after Ctrl-C. `GSD_CALIBRATION_PROFILE=reduced` (with `GSD_CALIBRATION_REDUCED_SEEDS` and
`GSD_CALIBRATION_REDUCED_MAX_NODES`) makes a rehearsal of it: the table and its zip go under `var/calibration/`,
nothing past the ladders is measured, and its last lines say it is not the table a study reads.

**Ctrl-C under `--whole`.** A keypress reaches every process of the terminal's foreground group, and until 767 each
worker of the suite answered it with a traceback of its own while the run ended without a word on what was kept. The
command blocks SIGINT in its main thread before the first worker is spawned: a worker, in the pool or a process of
its own, is born with the signal mask of the thread that spawns it, so no worker hears the keyboard. A thread waits
for the signal (`signal.sigtimedwait`) and raises `KeyboardInterrupt` in the main thread (`_thread.interrupt_main`),
within a second; the suite's own `finally` ends the running cells, the command ends what is left of the pool and
says how many cells are kept. Multiprocessing's resource tracker is started before the signal is blocked, because
its first start unblocks SIGINT and SIGTERM in the thread that starts it (`resource_tracker.ensure_running` blocks
them around its spawn and then unblocks them, whatever the mask was): measured on Python 3.11, 3.12 and 3.13, the
workers are born deaf only with the tracker already running. Where SIGINT is ignored at entry, as in a detached
run, nothing is arranged for it. **Ended from outside** (SIGTERM, as btop's kill sends, or SIGHUP, a closed terminal)
it stops the same way and exits 128 plus the signal's number: before 767 a suite ended so left its pool's workers
behind, idle and held by nothing, since a worker of Python's process pool never learns that its parent is gone
(measured: two workers still there ten minutes after their run was killed). SIGKILL still leaves them; they are the
`python3` processes whose parent is 1 and whose command line holds `multiprocessing.spawn`.

## tools/read_bundle.py

The first look at a study bundle: its build, its campaigns with their laws, simulations and known answers, how the
folder ran (core hours by size, what was given up and why, what stands failed) and its tables with their rows.

    python3 tools/read_bundle.py <study bundle, or its folder>

## tools/replay_bundle.py

Every decision of a study bundle replayed from the bundle alone (since 798). The bundle's
`tables/decisions.ndjson.gz` holds every row of `engine_decisions` of every campaign in it, its facts, inputs and
context as the decider stored them; each is replayed through `decisions/replay.replay_matches` and compared on its
action, rule, reason, sizes, priority and facts. It prints the counts by campaign and by rule, `same_rules` (whether
the policy fingerprint the decision recorded is this build's), and every decision that differs or has no inputs. A
released hold carries no inputs and is counted apart. Exit 0 when every decision with inputs replays and none lacks
them, 1 otherwise, 2 for a bundle without the table.

    python3 tools/replay_bundle.py <study bundle, or its folder>
    python3 tools/replay_bundle.py <study bundle> --json <where to save every count and mismatch>

## tools/record_by_replay.py

Past chains replayed onto a time grid (1023, `research/replay_grid.py`, contract `gsd-replay-grid-1`): each run of a
zone benchmark's spec (`tools/zone_benchmark.py spec`: a zone's, a class's, a law's or a sample's runs as the dex
records them, each with how it was run) run again from its seed on each engine named and stopped at a quarter, a half
and three quarters of the law's declared sweeps, at the declared sweeps and at each doubling of them to the record's
own length; at each stop every chain still running is measured by every registered probe group (the geometry and each
group of `probes/`), filed under the group's fingerprint with the processor seconds it took, and the replay's end is
compared with the record by the zone benchmark's digest. It prints, per engine, how many runs were replayed and how
many ended where their record ended, the stops, and per group its fingerprint, the chains it measured and their
seconds; `--out` holds every stop's readings. `--no-record` replays alone and measures nothing. A run whose record
ended inside a chunk has no whole length and is counted apart, not replayed. Exits 0 when every run replayed on every
engine ends where its record ended.

    python3 tools/zone_benchmark.py spec <dex> --sample 4 --to 256 --out <spec.json>
    python3 tools/record_by_replay.py <spec.json> --engine python --engine rust [--n 64] [--jobs 8] [--no-record] --out <record.json>

## tools/replication.py

The replication harness, paper 1 (Kelly, Trugenberger and Biancalana), whose shared parts serve every paper: a
published model run by its own rules and read by this instrument. `--plan <criterion>` runs every run line of a
committed criterion in one pool, keeping the runs an output file already holds (`docs/OPERATIONS.md`, "The replication
programme"). Every log G is the 2019 paper's, G = 1/beta-tilde with beta-tilde = beta N^(1 - 2/D): the coupling is
renormalised to grow as N^(1 - 2/D) (section 3, after equation 24), which puts the two-dimensional crossing at the
paper's log G of about 2. Before 748 it was beta N^(2/D - 1), the form printed after equation 24, kept as
`log_g_as_printed_at_half_order`; in two dimensions the two agree, and `--read` gives a file written before 748 the
paper's form.

    python3 tools/replication.py --models <ktb1,ktb1t,ktb1c,ktb2,ktb3> --sizes "<model:N,NxK;...>" --seeds 2 \
        --first-seed 11 [--sweeps <a step>] --workers 16 --judge <criterion>
    python3 tools/replication.py --read <run.json>[,<run.json>] --judge <criterion>

## tools/replication_conrady.py

Paper 2, Conrady (2011, arXiv:1009.3195v3), on paper 1's harness.

    python3 tools/replication_conrady.py --models conrady,conrady_p --scan "<model:N_e,...>" --anneal "<model:N_e@T[xK],...>" \
        --seeds 3 --first-seed 11 --workers 16 --judge <criterion>
    python3 tools/replication_conrady.py --read <run.json> --judge <criterion>

## tools/replication_konopka.py

Paper 3, Konopka, Markopoulou and Severini (2008, arXiv:0801.0861v2, with arXiv:hep-th/0611197v1): its
classical part, counted exactly where the paper counts and run as a chain where it does not.

    python3 tools/replication_konopka.py --chains=<r:NxK,...> --moves 30 --first-seed 11 --census 1000x200 \
        --workers 8 --judge <criterion>
    python3 tools/replication_konopka.py --read <run.json> --judge <criterion>

## tools/runs_side_by_side.py

The runs two folders both made, set side by side (1142; `research/side_by_side.py`): the same law, start, size and seed in both logs. Where both ran as long, every count of the run must be the same (moves, accepted moves,
edges at the end and at most, the largest degree, work, how it ended), and it says which are not; and how many times as fast the second folder's runs were, by size, on the seconds a unit of work took. Made to set the vector engine
beside Rust: 196's log holds the dex's check on Rust, 198's makes the same runs again.

    python3 tools/runs_side_by_side.py <log> <later log> [--json <file>]

## tools/schemes_compared.py

A study bundle replayed under every scheme, with no run (915, contract `gsd-schemes-compared-1`, on
`observability/schemes.py`, `gsd-schemes-1`; the operator, 2026-11-29 12:17: "so that all different modes can
easily be compared against each other"). It loads the bundle as `tools/conditions_reading.py` does (the dex's
campaign, the searches' points, every search with its recorded steps and edges) and, for each scheme named, or all:
judges every recorded step again by the scheme's judge (the curves' verdict is the one the search kept); takes each
recorded edge as the scheme's own where its inside is alike and its outside other at 4,096, and reads it again at
16,384 by the same judge; classes and zones the dex by the scheme's reader, classer and zoner; classes every law
the bundle read twice on the same seeds, the second reading steadied against the first where the scheme says so;
tells each start's state at 4,096 and at 16,384 from the sizes below by every forecaster, and lists the laws the
size below told wrong; says since which size each start has read its state at 4,096; counts the curvature's words
by size; and scores the dex by both scores. One table a bundle, a section a scheme, and whether each scheme passes
the two bars 915 set (70% of its edges held, 95% of the laws read twice classed the same). `--list` prints every
part and scheme with what it does. Its readings of studies 181 and 182 are in
915's notes. About two minutes on 181's bundle.

    python3 tools/schemes_compared.py <bundle or its .zip> [--scheme <name>]... [--json <out>]
    python3 tools/schemes_compared.py --list

## tools/science_freeze.py

Regenerate the science-sensitive source freeze (`tests/fixtures/science_freeze.json`), deliberately.

    python3 tools/science_freeze.py --write

## tools/scratch_holders.py

Every folder's RAM scratch on this host, named; this folder's broken down. Read-only.

    python3 tools/scratch_holders.py [--json]

## tools/selftest.py

The archive as one self-test; also writes the variance windows.

    python3 tools/selftest.py [--quick] [--no-postgres]
    python3 tools/selftest.py --build-windows --window-seeds 4    # write calibration/probe_windows.json

## tools/setup_host.sh

The research host's bring-up from a base Arch/CachyOS install (`docs/agent/TARGET_ENVIRONMENT.md`); safe to re-run.

    ./tools/setup_host.sh            # pacman packages, rustup, maturin, uv sync, the engine, PostgreSQL
    ./tools/setup_host.sh --verify   # check only

## tools/start_admission.py

Which lattices a law of the fourteen terms can tell from a random graph of the same degree, and so which can be a start
(contract `gsd-start-admission-1`, `research/start_admission.py`): each term alone with coupling 1 and scale one, its
energy a node by the Rust engine on the lattice at the ladder's sizes and on random regular graphs of the same size and
degree, judged against `graph_scale_dynamics/resources/readings/start_admission_criterion_2.json`. A term tells a lattice
by an amount a node that does not shrink with N. About a minute. It changes no start a campaign runs.

    python3 tools/start_admission.py run --json <out> --md <out>

## tools/study_twice.py

Stable's second half, run right before study A (made at 838, contract `gsd-study-twice-1`): a short study run twice,
in two folders, and the two bundles compared. Each run is a folder inside the tree (`.study_twice_<a|b>_<id>`, as
`main.py` keeps a folder in its tree) on a schema of its own in the tree's PostgreSQL: `init`, `benchmark`, study 172's
design cut short (`--laws`, 4; `--sizes`, 64, 256 and 1,024; `--seeds`, 3; its search seed, gates and starts as
committed) started as `run --study` starts a design, the fleet run until every campaign is done for two polls in a row
and then stopped (SIGTERM, since a study's campaigns never complete), and the study exported as the System page exports it. The bundles are compared member by member:
every table row and every JSON document, with what is the host's own left out (when a thing happened, how long it
took, the memory it held, which process, core or folder did it, the database's row ids and revisions, the queue's
depth, how the folder ran: `HOST_FIELDS`, `HOST_KEY`, `HOST_MEMBERS`), a table's host columns with them and
a list of laws compared as a set; the pages are counted, not compared, their data being the documents beside them.
Exits 0 when the two are the same. Both folders and schemas are removed at the end unless `--keep`; with `--json`
both bundles are copied beside the report. About 25 minutes on two cores (838: 11 minutes a folder).

    python3 tools/study_twice.py [--laws 4] [--sizes 64,256,1024] [--seeds 3] [--workers 2] [--json <out>] [--keep]
    python3 tools/study_twice.py --compare <bundle> <bundle> [--json <out>]

## tools/table_known_answers.py

The calibration table's known answers judged on the final probes (802), against
`graph_scale_dynamics/resources/readings/table_known_answers_criterion.json`, committed 2026-11-19T00:02:01Z, before
the host's table of build 801 was read. It reads the host's zip (its `probe_calibration.json`) or a table's JSON:
every planned cell must be there with 801's cell fingerprint; a family without a dimension must be refused by every
probe on every seed from 4,096 nodes; a family with one is held, probe by probe, to its band around its theory with
the table's own gate (the mean over the seeds that read, half of them at least), the 23 families the old seed held as
the table holds them today and A4 and D4 to the 4D lattice's bands from the size their own cells read on every seed
through the largest. It judges the criterion's five predictions beside the verdict: with `--against` the seed the
table replaces, whether every value and refusal repeats it bit for bit. The judged JSON carries `holds`, the bands
each family was held to, in the shape `table_holds.json` keeps. Exit 0 when it passes.

    python3 tools/table_known_answers.py <zip or table> --against calibration/seed_table.json --json <out> --md <out>

## tools/table_rule.py

What the calibration table holds each cell to, made from its rule and never by hand (765; the rule since 805). The rule
is `graph_scale_dynamics/resources/calibration/table_rule_2.json`: every family is held to what the table's known-answers
criterion (`table_known_answers_criterion.json`, committed before the table's zip was seen) holds it to, as its passing
judged reading (`table_known_answers_judged.json`) found it; a family without a dimension must be refused by every probe
from 4,096 nodes; everything else is measured and shown. The tool reads the rule and the two files it rests on, refuses
a judged reading that does not pass, and writes `graph_scale_dynamics/resources/calibration/table_holds.json`, which
`measurements/calibration.ladder_tolerance` and every family's `refusal_gated_from` read. With no flag it prints what
the rule gives; `--check` says whether the committed file is that, which
`tests/unit/test_the_table_holds_what_its_rule_gives.py` also holds.

    python3 tools/table_rule.py [--write | --check]

## tools/lane_parts.py

One lane of `tools/test_suite.py --keep`, run in parts of about three minutes (1135); the suite starts it and nobody else has to. A part that passed leaves its report and a mark in `var/gate/<the tree's digest>/`, and
each file of it is taken from there the next time, however the lanes and their parts are cut then (1137: the cut follows the files' last times, so a whole gate changed it, and a second run took none of the first's). A part that failed, or was cut off, runs again. Another tree's folder is removed.

    python3 tools/lane_parts.py <lane.json, as the suite wrote it>

## tools/test_suite.py

The test lanes with consistent resource bounds; `tools/gate.py` and the release call it.

    python3 tools/test_suite.py --lane all --require-postgres --shards auto [--keep]
    python3 tools/test_suite.py --lane fast --require-postgres [--changed-since <rev>]
    python3 tools/test_suite.py --lane capacity        # the dashboard against its target, alone (1039, 3 minutes)

With `--keep` (1135, `tools/lane_parts.py`) each lane runs in parts of about three minutes and a part that passed is kept in `var/gate/` under the tree's
own digest: a gate whose host restarted goes on where it was, a file changed anywhere starts it from the beginning, and each lane says how many of its
files had passed before. The release runs it so.

The capacity lane (`tests/capacity`, outside `testpaths`, so no other lane collects it) drives
`tools/load_dashboard.py` at the target of `docs/agent/past/PLAN_DASHBOARD.md`; the release runs it alone after the full
lane, since it measures the servers' CPU, and stamps its line beside the full lane's.

The fast lane selects the tests that import a changed file, or start it: a module after `"-m"`, every module name a
file holds when it starts one by a name in a variable (as `main.py` starts the services), and a file of the tree right
after `sys.executable` (`[sys.executable, "main.py", ...]`, as `tests/integration/slice_driver.py` does). The tests'
own helpers (`tests/conftest.py`, `tests/support/`, `tests/integration/slice_driver.py`) are files of that graph too:
a change to one selects the tests that import it and those that use a fixture it defines, and a change to
`tests/conftest.py` or to a plugin it loads (`tests/support/postgres.py`) selects the whole integration lane.

Every lane is started with the interrupt and quit signals as a terminal gives them (`start_lane`, 985): a lane
started detached from a script inherits both ignored, and a fleet a test starts would then never hear the signal 2
the test stops it with.

## tools/told_ahead.py

What was told of every run of a bundle before it ran, set beside what it did (1129, `operations/told_ahead.py`, `gsd-told-ahead-2`), in the order the runs
ended. The paper (1128): runs, those that moved and core hours by reason, the runs at a finite temperature whose odds of any move are under one in a
million, and every wrong call by name; it ends in 1 where one was wrong. On 195's bundle of 2026-12-21 it says 10,551 of 99,403 runs cannot move, and none did.
The forecast: by size, the runs told, those that needed longer, those whose graph changed later than told, the hours told and taken, and how far off the
time typically was. Then the runs at zero temperature that could have ended sooner (1130), the hours that would have spared, and any whose graph changed
after. 40 s on that bundle. `--prices` writes how the price of a move grows from size to size, the table a new folder begins from.

    python3 tools/told_ahead.py <bundle or its .zip> [--json <out>] [--prices <out>]

## tools/two_runs.py

Two runs of one design compared, the second against the first (842, contract `gsd-two-runs-1`: 173 run again on
the same seed with 32 workers, to test the replay and what SMT gains). The same: the laws, rungs, draws and chains tables row by row with what is the host's own left out
(`tools/study_twice.normal`), every law's decisions in order with the deep lane's holds and releases and what records
when a decision was made (the lane, what the law learned from and waited for) left out and counted apart; a recording gate's share of 1 is no share; each difference by
law id, and apart the laws whose readings differ by less than one part in 10^8 (the order of a sum, 843). The speed:
each run's wall time from its campaign's creation to its last decision; the seed-hours of the seeds compared (their
seconds in the engine); the slots busy from each bundle's occupancy series (its last samples, simulations and
analyses, and the host's CPU; 843); the hour at which each run had made half, nine tenths and all of the decisions
both made, overall and by size, the same work in the same order (843); the gain, the first's wall time over the
second's, only when both are done; and by size each seed's seconds in the second run over the first, matched seed by
seed. Exit 1 when the runs differ. On 172's last bundle against itself: the
same, in 61 s and 261 MB.

    python3 tools/two_runs.py <the first run's bundle> <the second's> [--json <out>]

## tools/verify_claims.py

Which stated facts about this programme still hold; writes a zip.

    python3 tools/verify_claims.py [--out <zip>]

## tools/work_unit_fit.py

The unit of work a seed's budget is counted in (806, `gsd-work-unit-fit-1`): seeds of a design's laws run on the Rust
engine with their process time and the six parts of their work, and the unit fitted to them by non-negative least
squares on each seed's relative error, the parts' weights rounded to whole units of 0.1 ns with a fixed term a node and
chain beside. The committed fit (`graph_scale_dynamics/resources/readings/work_unit_fit.json`: 48 laws of
`tests/fixtures/a_design.json`, 256 to 4,096 nodes, two seeds, 288 seeds in the sandbox) gives the shipped spec's
`engine.policy.work_unit` and `seconds_a_unit`, which `tests/unit/test_the_work_unit_is_its_fit.py` holds; it is
never refitted under a running study. `sample` is resumable and splits into parts, one a core.

    python3 tools/work_unit_fit.py sample --out <rows.jsonl> [--laws 48] [--part 0 --parts 2]
    python3 tools/work_unit_fit.py write <rows.jsonl> [<rows.jsonl> ...]     # fit them and write the reading
    python3 tools/work_unit_fit.py show                                      # the committed fit

## tools/zone_benchmark.py

The zoning as a benchmark (934, `operations/zone_bench.py`, contracts `gsd-zone-bench-spec-1` and
`gsd-zone-bench-1`): a zone, a class or a law of a dex run again by each engine from the dex alone, with no database,
and every chain compared with the record to the bit. `spec` takes the laws (a zone's, every zone's of a class the
dex's register finds, or one law), each with its spec, and every run the dex records of them as a job: its size, seed
and replicate, the way it was run (the key of its row in the dex's `executions.ndjson.gz`: the job's one-shot policy
with its budget, given starts and work weights, its sweeps multiplier, its record points and the engine's version),
the digest of each chain (`DIGEST`: termination, edges at the end and at their peak, the largest degree, the moves,
the accepted moves and the work) and the seconds the record took on its host. `run` runs each job on each engine
named and says, per engine, how many runs read to the bit and how long they took here against the record; a chain
that reads otherwise is named with its field, and an engine that does not cover one of the law's terms (the
assembly engine's coverage) says so and is not run.

    python3 tools/zone_benchmark.py spec <dex> --zone 9 [--central] [--to 1024] [--source <name>] [--rebuild] --out <spec.json>
    python3 tools/zone_benchmark.py spec <dex> --class K12 --out <spec.json>
    python3 tools/zone_benchmark.py spec <dex> --law 02c582c1 --out <spec.json>
    python3 tools/zone_benchmark.py spec <dex> --sample 16 --to 1024 --out <spec.json>
    python3 tools/zone_benchmark.py run <spec.json> --engine python --engine rust [--n 64 --n 256] [--json <file>]
    python3 tools/zone_benchmark.py run <spec.json> --engine rust --branch [--json <file>]

`--sample K` takes K laws spread evenly over every law whose runs the dex records the execution of (by id), for a
reading of a whole dex on a part of it (997's T8). `run --branch` (997, `zone_bench.branch_job`) runs each job on
its own branch to the record's own length, its cumulative sweeps the longest chain's moves over N, with no
certificate deciding where it ends, and compares every chain's edges at the end and at their peak, largest degree,
moves, accepted moves and work with the record (`BRANCH`): to the bit there means the engine reproduces the
recorded chain, whatever rule decided its length then and decides it now; a run whose record ended inside a chunk
has no whole length and is counted apart (`cut`), not run. Without `--branch`, `run` runs each job under today's
rules (`run_job`), so where a record and today part, the branch says whether the chain moved or only its end.

A dex written before 934 records no execution: `spec` counts its chains as `without_execution`. `--rebuild` makes
each one again from its study's design in this tree (`zone_bench.rebuilt`: the design's campaign of that number, its
dex campaign laddered to the design's verify level, then `job_creation.one_shot_policy` at the chain's size, with
its recorded sweeps multiplier; a chain whose multiplier is above the design's first at its size was a longer chain,
rebuilt with the ceiling and budget its folder gave it, `zone_bench.longer_chain_of`, 959), where the chain's
campaign is one the design makes; the others stay without, and a rebuild that is wrong reads otherwise, never to the
bit by chance. The record's seconds are the fleet host's, its id
in the dex's hosts table: the time here is this host's, on whatever else it runs.
