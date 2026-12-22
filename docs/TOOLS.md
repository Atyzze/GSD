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
    python3 main.py campaign pause <id> | resume <id> | close <id> | reopen <id> | delete <id> | archive <id>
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

## tools/base_block_reading.py

The laws whose chains read nothing on the base block (781; the operator's first gate of 2026-11-14 18:37): from an
unpacked study bundle's report 28 (`every_chain.laws`, each chain's probe means by size, and `seeds`, each seed's
seconds), the control campaigns left out by `study.json`. For every law that ran 4,096 nodes: whether any chain read
any probe at 64 to 4,096, and at 1,024 and 4,096, where a reading is relied on; for each that read nothing there and
was measured at 16,384, what each chain read from 16,384 up, its class in the starts' reading, the decision that took
it there, and the seconds its seeds spent from 16,384 up. Since 782 it also counts what the gate itself did (the laws
`nothing_read` parked, by id, and its row of report 28's gate tree: withheld, let through, spent) and the laws a seed
of which ended at its budget in work somewhere (report 28's `budget_ended_at`, since 806). A reading means a probe mean any seed gave, which a refusing bucket may
still carry: the gate reads the engine's readings, so the two counts can differ, and the reader says both.

    python3 tools/base_block_reading.py <unpacked bundle> [--json <out>]

## tools/baseline.py

Whether the science still holds: the freeze, the calibration, the estimators, the cost.

    python3 tools/baseline.py                     # all four, against the stored baseline
    python3 tools/baseline.py --skip estimators   # the slow one
    python3 tools/baseline.py --candidate <16-efficiency.json or a report bundle>
    python3 tools/baseline.py --adopt <bundle>

## tools/benchmark_campaign.py

Hand-fed law sets and their campaigns: engine parity and speed, the lattice benchmark, depth, the controls.

    python3 tools/benchmark_campaign.py laws <campaign> --bundle <campaign part> [--ids <file>] \
        --output var/specs/<laws>.json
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

## tools/budget_reading.py

What the budgets in work did to a study, from its bundle alone (821, the operator, 2026-11-20 02:54: "are these
current budgets for 170 sound?"): each size's budget and budget a node, the seeds cut and the laws they belong to, the
connected laws cut beside the rest, the laws that passed every gate and were then stopped `over_budget`, the seeds
past their budget by law id and the part of the work that led, the host's seconds a unit by mean degree, and what 2,
4 and 8 times a size's budget would buy. That last is an estimate: a cut seed's need is its law's most moves to the
chain cap a size below, times the sizes' ratio, at its own units a move, so it holds only where cost a move does not
climb further; a stopped law's is its own predicted first chunk. A gate's verdict is read from the decisions (a
withholding rule, or the gates a let-through carried in `salted`), not from `gates_ledger.json`, which leaves out
the verdicts on a law stopped `over_budget`. The controls are left out.

    python3 tools/budget_reading.py <bundle or its folder> [--json <out>] [--md <out>]

## tools/build_engine.sh

Build the Rust engine (`gsd_engine_rs`) into the project's Python and print its fingerprint; `main.py run` calls it
when the crate version moved.

    ./tools/build_engine.sh

## tools/bundle_growth.py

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

## tools/calibrate_census_memory.py

Each calibration family's census memory price.

    python3 tools/calibrate_census_memory.py            # measure and write the committed table
    python3 tools/calibrate_census_memory.py --check    # compare, write nothing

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

## tools/cap_reading.py

The mean degree cap read on a study bundle (836, contract `gsd-cap-reading-1`; the operator, 2026-11-21 04:23): for
each lower cap (`--caps`, 12, 16, 20 and 24 by default) the chains and laws that reach it at each size, the laws the
too dense gate would hold back under it (every chain still going at the cap on every seed at the design's sizes in a
row, before the let-through; a law goes on while one chain does), the scoring laws it touches (`finds.json`) and the
memory a seed takes at each size by its densest chain, with the top size's memory scaled to 262,144 and 1,048,576. It
reads every seed's peak degree from the bundle's chains table (836); on a bundle without one it reads each chain's
final degree from report 28 and says that what a cap would touch is at least that. A chain that reaches a lower cap
would have ended there, so its readings at that size are not what this reads. About 10 s on 171's progress bundle.

    python3 tools/cap_reading.py <bundle or its .tar.zst> [--caps 16 24] [--json <out>]

## tools/class_compression.py

A dex's zones named by their role and the lattices they keep (936, `operations/compressed_classes.py`, contract
`gsd-compressed-classes-1`), from each central law's start words that hold at the two largest sizes it was read at
(`settled`). The role, first that applies: **makes a line** (empty or random reads a line), **changes a lattice**
(one reads another dimension), **turns a lattice into a line**, **keeps a lattice**, **keeps nothing**; beside it the
lattices kept. Each group lists the classes the register finds for its zones. Every unread start is named too: **a
random graph at its degree** where one piece holds 99% of the nodes and its reach is within 1.5 times a random
graph's of the same degree, **in pieces** where the largest holds under half, else unread otherwise.

    python3 tools/class_compression.py <dex> [--json <out>]

184's dex of 14:11Z: 116 zones in 30 groups where the register finds 44 classes (keeps a lattice 69, changes a
lattice 26, makes a line 11, turns a lattice into a line 6, keeps nothing 4); of 1,433 unread starts 1,032 are a
random graph at its degree (72%), 254 in pieces.

## tools/cluster_reading.py

Every law read at 1,024 on every chain it runs (the eight starts, from `measurements/starts.py` since 824; contract 2)
clustered by what its chains read there and on to 4,096 (k-means, k by the silhouette), the starts' classes, the dimension test's kinds and
the fates read against the clusters after. Recorded, never judged. A k at the edge of the range searched is said as
the search's bound, not a finding (at 736 it was the lowest, 4), and so is the share of laws whose unread probes were
given their feature's mean (748).

    python3 tools/cluster_reading.py <study bundle> --json <out> --md <out>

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

## tools/counters_reading.py

The gates' counters read two ways on a study bundle (831): what each batch of the study learned from its own laws,
recomputed from the bundle's decisions at the fixed points and held to what every learned decision recorded, and what
it would have learned from every batch of the study at the same points, with each decision whose shares change
replayed on them (`decisions/replay.replay`). Since 835 it holds the shares and signatures a law met at its size, not
the rows its decision listed, so a decision 834 made the determined way, which lists none, is compared on what it met
(on 171's progress bundle: 2,687 learned decisions, 0 differ). Criterion `study_counters_criterion.json` (C1 to C4);
exits 1 unless C1 to C3 hold. It reads every decision of the bundle, about 15 s on 170's 9,843; since 842 from a
disk index (`tools/decision_index.py`), one decision at a time, so 139 MB on 172's last bundle where it held 1 GB.

    python3 tools/counters_reading.py <bundle or its .tar.zst> [--json <out>]

## tools/coverage_reading.py

How evenly a stratified blind study drew and ran its declared space, axis by axis within each stratum (contract
`gsd-coverage-reading-1`); about five minutes on two cores.

    python3 tools/coverage_reading.py <bundle> [--sample 100000] [--seed 160] [--workers 2] --json <out> --md <out>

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
decisions at a time, so their memory stays flat with the study's size: on 172's last bundle `tools/counters_reading.py`
went from 1,032 MB to 139, `tools/study_172_reading.py` from 1,033 to 144 and `tools/design_on_a_bundle.py` from
1,278 to 273, each reading as before byte for byte. The disk is the decisions' own size (about 40 GB at 100,000 laws).
A library, not a command.

## tools/deep_reading.py

The laws of a study that reached 65,536 nodes or more, and every start of those that hold, select or grow nothing
(contract `gsd-deep-reading-1`; analysis round 4).

    python3 tools/deep_reading.py <study bundle> --json <out> --md <out>

## tools/diagrams/export_mermaid.js, tools/diagrams/flatten_in_browser.js

A Mermaid chart exported as a flat standalone SVG through Playwright's Chromium (`docs/agent/ENVIRONMENT.md`, section
9); check it with `tools/check_svg.py`.

    node export_mermaid.js <chart.mmd> <out.svg> "<title>"

## tools/d_s_error_check.py

d_s's reported error judged against the spread of its readings over eight seeds (800), on the held-out graphs of
`graph_scale_dynamics/resources/readings/d_s_error_criterion.json`, committed before they were measured; it writes
`d_s_error_judged.json`. The error is the bootstrap over the walk's own probes; the analytic bound beside it ran about
ten times the seeds' spread.

    python3 tools/d_s_error_check.py --json <where to write the judged reading>

## tools/design_on_a_bundle.py

A study's design on another study's bundle (841, contract `gsd-design-on-a-bundle-1`): every decision of the bundle's
own campaigns (the controls apart unless `--every-campaign`), law by law in the order they were made, replayed from
its recorded inputs under the policy the design gives (`--design 173`, or a design file), the ledger's state as
recorded. A law is followed until the design stops it; where the design lets it on and the record has nothing later
(the record stopped it, bought another run, or the law was in flight) it counts as going on and is not followed.
By size: the laws followed, the ones a gate that acts under the design would hold back, the ones of those that go on,
the stops by rule, the verdicts of the gates that only record, the laws with a seed cut at its budget, and the seconds
a law takes, evolving and probing, from report 28's seeds. It carries each size's shares to the design's number of
laws (`--laws` for another), with the core-hours, and lists the bundle's scoring laws the design would stop below the
size they score at. A seed's ending is the record's: one the record cut on a budget the design doubles still counts
as cut. On 172's progress bundle it gives back 172's recorded stops under 172's design (about 750 core-hours against
880 committed), and study 173's predictions are taken from it under 173's (12 s, 9,000 decisions). Since 842 it
reads one law at a time from a disk index (`tools/decision_index.py`): 273 MB on 172's last bundle, 1.3 GB before.

    python3 tools/design_on_a_bundle.py <bundle or its folder> --design <study or file> [--laws <n>]
                                        [--every-campaign] [--json <out>]

## tools/dimension_reading.py

A study's bundle read with the dimension test (contract `gsd-dimension-reading-1`): every chain of every law from
1,024 nodes judged by `research/dimension_test.judge_chain` as frozen at 729; the laws grown into a dimension from empty
or the random start, the lattice starts that changed theirs, each marked a line or beyond what the test was checked on,
and what the old rules did with them.
The test reads a chain only at the sizes it can use (one piece, a degree inside its window), so a chain whose larger
sizes fell apart or left the window is judged at its last usable one: each is named with its top size and why every
larger size was dropped, and counted (748; the dimensional ones on the page, all in the JSON).

    python3 tools/dimension_reading.py <study bundle> --json <out> --md <out>

## tools/dimension_test.py

The dimension test on its known answers (contract `gsd-dimension-test-1`, `research/dimension_test.py`): `measure`
builds and reads one part of a criterion (by default 808's, `graph_scale_dynamics/resources/readings/dimension_test_criterion_4.json`;
`--criterion` takes an absolute path), `judge` reads the measured parts with the frozen rule.

    python3 tools/dimension_test.py measure --part training|held_out --out <file> [--workers 2]
    python3 tools/dimension_test.py judge --measured <file> [<file>] [--json <out>] [--md <out>]

## tools/disordered_reading.py

Whether any chain reached a disordered geometry: a reader beside the score. On a study bundle it reads the study's
laws alone: a campaign its design does not name (the standing controls) is named and left out (837).

    python3 tools/disordered_reading.py calibrate --run <detection run> --criterion <criterion> [--rule 2] --json <out>
    python3 tools/disordered_reading.py bundle <unpacked study bundle> [--rule 2] --json <out> --md <out>

## tools/finite_size_tolerance.py

The settling rule's finite-size slack, fitted from the seed calibration table.

    python3 tools/finite_size_tolerance.py            # whether the committed fits are current
    python3 tools/finite_size_tolerance.py --write    # fit again from calibration/seed_table.json

## tools/lattice_cost.py

What the six lattice starts cost above 4,096 (842, contract `gsd-lattice-cost-1`; the operator, 2026-11-21 19:52:
"that's the one I want to investigate more on for sure"), from the bundle's chains table, which carries each chain's
moves, accepted moves, work in the campaign's unit and seconds since 841. By size, the twins' work (the chains from
empty and from random) and the lattices', by start, and the lattice chains frozen there (no move accepted on any of the
law's seeds: no edge changed); from 4,096 on, the lattices' share of the work and of the engine's seconds; for each
scoring law, the share of its work above 4,096 its lattice chains took and whether a twin chain earned any of the
score's points. A bundle made before 841 has no chain's work, and the reader says so.

    python3 tools/lattice_cost.py <bundle or its folder> [--json <out>]

## tools/damaged_torus.py

The lattice law from damaged tori (924, contract `gsd-damaged-torus-1`; criterion
`graph_scale_dynamics/resources/readings/damaged_torus_criterion.json`, D1 to D9, committed before its seeds ran):
how much of a square torus P1's law must be given before it keeps it, and before it mends what is missing. `run`
runs the criterion's 90 runs on the engine a worker resolves on the host (`research/damaged_torus.py`): one run a
seed holds the chain from empty and a chain from the torus whole and with 1 in 256, 1 in 64, 1 in 16, 1 in 4 and
all of its edges rewired, by the law's own moves or by the engines' local walk, at beta 1, 2, 4, 8 or zero
temperature, 250 sweeps or 2,500; a run already in the file is not run again. `judge` reads the file against the
criterion and writes, for each way of moving, temperature and length, the largest damage that is mended (none),
where each failing prediction fails, and every start's end: the edges that differ from the torus beside the
start's, the energy beside the torus's, squares, nodes of degree 4, and the probes on the ladder's first seed. The
90 runs are `graph_scale_dynamics/resources/readings/damaged_torus_1_runs.json` (a quarter of an hour of two
cores on the Rust engine); judged: `docs/readings/damaged_torus_1_judged.md` (D1 and D8 fail).

    python3 tools/damaged_torus.py run --out <runs.json> [--jobs 2]
    python3 tools/damaged_torus.py judge <runs.json> [--out <judged.md>] [--json <judged.json>]

## tools/load_dashboard.py

The dashboard under load (1036, `gsd-load-dashboard-1`; the operator, 2026-12-10, a room of a few dozen viewers). It
runs the dashboard's own web and API servers in one process over a timed stand-in database (an overview snapshot
1.2 s, a query 25 ms, a connection 5 ms, a landscape 20 s, a work event every 2 s, the study's scan 2 s; each a flag
or `TIMINGS`), and drives `--viewers` browsers of six connections each, `--tabs` tabs a browser sharing one event
stream and polling as the pages do while shown (`--hidden` of them hidden), with the operator pressing make the study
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

## tools/mender_screen.py

The parked keepers tested for mending (926, contract `gsd-mender-screen-1`; criterion
`graph_scale_dynamics/resources/readings/mender_screen_criterion.json`, M1 to M4, committed before its seeds ran).
`keepers` reads a dex's `dex.json` and writes the laws its classing parks as keeping a lattice, each with the
lattices it keeps (`resources/readings/mender_screen_1_keepers.json`: 150 laws, 175 pairs, of the dex of study 183;
the operator's dex stays outside the tree, so unpack it in a directory of its own and run this with `-I`). `run`
starts every law at every lattice it keeps, whole and with 1 edge in 256 rewired, at 4,096 nodes for 250 sweeps
on three seeds, with P1 as the control, on the engine a worker resolves and under the survey's cap of mean degree
and work budget (`research/mender_screen.py`); a run already in the file is not run again. `judge` gives each pair
one of seven words on the medians (mends, clears, eases, frozen, spreads, collapses, loses), counts them by
lattice, names the ten that end nearest, reports the probes on the first seed and judges the four predictions.
The 528 runs are `graph_scale_dynamics/resources/readings/mender_screen_1_runs.json` (25 minutes of two cores on
the Rust engine); judged: `docs/readings/mender_screen_1_judged.md` (passes; none mends).

    python3 -I tools/mender_screen.py keepers <dex folder>/dex.json --out <keepers.json>
    python3 tools/mender_screen.py run --out <runs.json> [--jobs 2]
    python3 tools/mender_screen.py judge <runs.json> [--out <judged.md>] [--json <judged.json>]

## tools/healing_screen.py

Every zone's central law ranked by what it heals (940, contract `gsd-healing-screen-1`; criterion
`graph_scale_dynamics/resources/readings/healing_screen_criterion.json`, H1 to H6, committed before its seeds ran).
`laws` reads a dex's `dex.json` and writes each zone's central law with its spec, its found class and what its
starts end as in the dex (`resources/readings/healing_screen_1_laws.json`: 45 laws of 108 zones, of study 185's dex
of 2026-12-02 17:40Z; unpack the operator's dex in a directory of its own and run this with `-I`). `run` starts
every law at all six lattices, whole and with 1 edge in 256 and 1 in 16 rewired in the same run, at 4,096 nodes for
250 sweeps on three seeds, with P1 on the square lattice as the control, on the engine a worker resolves and under
the survey's cap of mean degree and work budget (`research/healing_screen.py`); a run already in the file is not run
again. `judge` gives each pair and damage one of eight words on the medians (926's seven and *fills*), ranks the
laws by points, reads the pairs that heal closer (how far each damaged end lies from the whole start's end, of the
damage put, and what the probes read on the first seed), counts the words by lattice and damage and judges the six
predictions. The 813 runs are `graph_scale_dynamics/resources/readings/healing_screen_1_runs.json` (35 minutes of
two cores on the Rust engine); judged: `docs/readings/healing_screen_1_judged.md` (H3 and H6 fail; none mends).

    python3 -I tools/healing_screen.py laws <dex folder>/dex.json --out <laws.json>
    python3 tools/healing_screen.py run --out <runs.json> [--jobs 2]
    python3 tools/healing_screen.py judge <runs.json> [--out <judged.md>] [--json <judged.json>]

## tools/healing_longer.py

The laws that clear a damage, run longer and larger (941, contract `gsd-healing-longer-1`; criterion
`graph_scale_dynamics/resources/readings/healing_longer_criterion.json`, K1 to K6, committed before its seeds ran).
`laws` takes every pair of a law and a lattice that 940's healing screen read as healed nearer the lattice than the
damage put it, and every pair 926's mender screen read as cleared, with their specs from the two screens' law files
(`resources/readings/healing_longer_1_laws.json`: 9 pairs of 8 laws). `run` runs them and P1 on the square lattice in
the criterion's three arms (4,096 nodes for 2,500 sweeps, 16,384 for 250 and for 2,500), whole and at 1 in 256 and 1 in
16 in one run, three seeds each, the heaviest arm first; a run already in the file is not run again. `judge` sets each
arm's word beside what 940 or 926 read of the same pair and judges the six predictions. The 90 runs are
`graph_scale_dynamics/resources/readings/healing_longer_1_runs.json`; judged: `docs/readings/healing_longer_1_judged.md`.

    python3 tools/healing_longer.py laws --out <laws.json>
    python3 tools/healing_longer.py run --out <runs.json> [--jobs 2]
    python3 tools/healing_longer.py judge <runs.json> [--out <judged.md>] [--json <judged.json>]

## tools/planted_control.py

The planted control (923, contract `gsd-planted-control-1`; criterion
`graph_scale_dynamics/resources/readings/planted_control_criterion.json`, C1 to C6, committed before its seeds
ran): whether the sampler can build a known graph from an empty one inside the survey's budget when the energy
tells it each edge. `run` runs the criterion's seeds on the Python engine's own run
(`research/planted_control.py`: the state's edge count is signed by the target, so the law "one unit an edge"
charges an unwanted edge +1 and a target edge -1; no source of the engine is changed), a chain of 30 sweeps run
longer in steps of a quarter until the target is recovered edge for edge or the budget is spent; a run already in
the file is not run again, so it can be stopped and started. `judge` reads the file against the criterion: the
share of the target present as drawn against what counting gives, unwanted edges kept, seeds recovered, the moves
of a recovery against the count, the recovered torus read by the probes beside the plain one, and names the
first failure: the move set, the probes, or neither. Its page also gives, for each graph and size, the runs the
engine stopped at the budget, the move the last target edge went in, which moves put the edges in, the seed's
second chain, and the count carried to the survey's larger sizes as a projection. The 53 runs are
`graph_scale_dynamics/resources/readings/planted_control_1_runs.json` (two hours of two cores); judged:
`docs/readings/planted_control_1_judged.md` (neither).

    python3 tools/planted_control.py run --out <runs.json> [--jobs 2] [--sizes 64,256]
    python3 tools/planted_control.py judge <runs.json> [--out <judged.md>] [--json <judged.json>]

## tools/islands_effect.py

What running a seed's chains as islands changes (948, `research/islands_effect.py`, contract
`gsd-islands-effect-1`). From a study bundle it finds the seeds whose lattice chains were skipped because the chain
from empty reached the cap, picks some of each size, each of its own law, and runs each again in this tree twice,
tied and as islands, with the campaign's own policy from the study's design: whether tied it is the bundle's record
to the bit, whether as islands the recorded chains are the same, and which skipped chains now run, with what they
ended at. On 185's bundle, 60 seeds to 1,024 in nine minutes: `graph_scale_dynamics/resources/readings/islands_effect_1.json`.

    python3 tools/islands_effect.py <bundle> [--at-most 1024] [--per-size 4] [--engine rust] [--json <file>]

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

## tools/central_laws.py

What every class's central law must hold (1058; `graph_scale_dynamics/observability/central_held.py`,
`gsd-central-held-1`, the operator's word of 2026-12-11 17:49): an entry of the register with `of_central_laws` (its
sizes, its seeds, its version, where it reads from, `reads` and `said`) is asked of each class's central law in a dex's
class table. A folder keeps what it read in its store beside its blobs (`central/`,
`graph_scale_dynamics/artifact_store/central_store.py`, `gsd-central-store-1`: one file a requirement, version, law,
size and seed, written once); the dex it writes carries the overview (`central`: each central law, each requirement
held, partial, outdated or missing, size by size) and each size's summary (`central.readings`), and a dex read in
counts as held where its version is in force. A version changed in the register turns every reading at the old one
outdated. `show` prints the overview, `owed` what is missing or outdated, smallest size first, `keep` puts the
own-space screen's records into a store, a seed once every start of it is read.

    python3 tools/central_laws.py show <dex> [--store <folder>/central] [--json out.json]
    python3 tools/central_laws.py owed <dex> [--store <folder>/central]
    python3 tools/central_laws.py keep records.ndjson [...] --store <folder> --root <graph archive>

## tools/seed_spread.py

The seed spread read on a study's bundle (1052, `graph_scale_dynamics/observability/seed_spread.py`,
`gsd-seed-spread-1`; the operator's file `docs/roadmap/measurements/measurement_register.md`, "Seed spread"): for each
law, size, start and readout read on two seeds or more, s (the standard deviation over seeds), r = s / |mean| and, for
a probe, s over the root mean square of the seeds' own errors, from the bundle's `readings` (d_s, d_V, d_B, d_w, the
half-volume radius) and `chains` (final and peak edges, final mean degree, largest degree, accepted moves, work); and
each series' slope of log s on log N over its last four sizes (log r for a count that grows with N): "falls" below
-0.1, "flat or rises" at zero or above, a red flag to research, not a verdict. Recorded only, no vote. On the bundle
of 2026-12-11T09:22:44Z: the metrics fall as self-averaging quantities (final mean degree -0.59, final edges -0.66,
work -0.70), the probes slower (d_B -0.49, d_V -0.32, d_s -0.26, d_w -0.17), and a probe's spread is its own error
from 1,024 on (d_s 1.01 of it at 1,024, 0.91 at 16,384). 50 s.

    python3 tools/seed_spread.py <unpacked bundle> [--certified] [--json <file>] [--rows <spreads.ndjson.gz>]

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

## tools/class_shadow.py

The class reader in shadow (1056, `graph_scale_dynamics/research/class_shadow.py`, `gsd-class-shadow-1`): a start the
class reader calls "another dimension" at 4,096 keeps the word only where its d_V moved by a quarter or less from 1,024
(every lattice of the calibration table does) and its reach grew as its d says (`law_score.scale_at`); otherwise it is
"unsettled" and the law's class key is read again. Says how many starts settle and why the rest do not, the laws that
change class key and the moves, the class keys and their behaviours under both readings. On the dex of
2026-12-11T14:56:19Z: 15 of 142 starts settle, 126 fail on d_V (which rises, median +0.51), 59 of 65 laws change key.

    python3 tools/class_shadow.py <dex> [--json <file>]    # 18 s

## tools/own_space_healing.py

The healing of a law's own space (1054, `graph_scale_dynamics/research/own_space_healing.py`,
`gsd-own-space-healing-1`; the operator's file `docs/roadmap/measurements/measurement_register.md`, "The healing
experiment"): a law's own end state and a damaged copy (scattered: 1 in 256 or 1 in 16 of its edges rewired; local:
the edges inside a ball of whole shells holding 1 in 256 or 1 in 16 of the nodes taken out) each run on by the law on
the same seed's streams, 250 sweeps and on to 2,500; ten readouts each time; the operator's five words per law, start,
size and damage, each difference counted in the pooled seed spread of the two runs' ends. `known` runs the committed
criterion's known answers (`own_space_healing_criterion_2.json`), `judge` reads them, `price` says what healing would
cost on a dex's classed laws from what their moves cost and a reading's measured seconds. Recorded, no vote.

    python3 tools/own_space_healing.py known --out runs.json [--engine rust] [--n 1024] [--case K1] [--criterion <file>]
    python3 tools/own_space_healing.py judge runs.json [--json judged.json] [--criterion <file>]
    python3 tools/own_space_healing.py price <dex> [--size 4096 --size 16384] [--seeds 3] [--read-seconds '{"4096": 8.0}']

`--criterion` names a criterion in `graph_scale_dynamics/resources/readings/` (default: the one in force). Criterion 3
(`own_space_healing_criterion_3.json`, 1057) reads the probes and the half-volume radius only at the long arm's end;
a readout read at the arms' ends alone counts in the distance at the end and not in the one the damage put, and one not
read at all is named `not_read`, apart from one read and found invalid (`unread`).

## tools/own_space_screen.py

The healing of a law's own space read on a study's classes (1057, `graph_scale_dynamics/research/own_space_screen.py`,
`gsd-own-space-screen-1`; not the healing screen of lattice starts, `tools/healing_screen.py`): `plan` takes each
class's central law from a dex's class table and its first seeds at one size, as a zone benchmark's spec that
`tools/graph_archive.py fill` runs again and keeps where it reproduces the dex to the bit; `run` heals every start of
the archived runs whose end state the law made (an accepted move, from the dex's chain rows) and certified, with the
probes at the long arm's end, one JSON line a start, appending, so a stopped run resumes; `read` gives the words per
law, start and damage and, per class, the central law's words at the long arm as shares of its cells. Recorded, no vote.

    python3 tools/own_space_screen.py plan <dex> --out plan.json [--n 1024] [--seeds 3] [--law <fingerprint>]
    python3 tools/graph_archive.py --root graphs fill plan.json [--engine rust]
    python3 tools/own_space_screen.py run <dex> --plan plan.json --root graphs --out records.ndjson [--engine rust]
    python3 tools/own_space_screen.py read <dex> records.ndjson [--json read.json]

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
    python3 tools/graph_archive.py export --out graphs.tar [--law <fp>] [--n 4096]

## tools/compression_prediction.py

The behaviours' rules committed before study 192 is read (1045, `research/compression.py`'s `frozen`, `told_by`,
`agreeing`, `judged`; criterion `graph_scale_dynamics/resources/readings/study_192_behaviour_rules_criterion.json`,
contract `gsd-behaviour-rules-criterion-1`). `freeze` grows the behaviours' tree on a dex and writes it, its 18 rules
named by the law numbers they read, beside its predictions: C1, of 192's classed laws dex 191 does not hold, in zones
whose words agree with a behaviour of dex 191 (an unread or unknown start agreeing with any word), each zone once,
the rules tell at least 35%; C2, at least 15 points more than dex 191's most common behaviour alone (on dex 191 held
out by zone, each zone once: 38.5% to 49.7% over the five folds, the most common 0% to 15.6%). `read` judges them on a
dex, from ten zones; `--with-trained` judges the rules' own laws too (83% of dex 191's laws, 60% of its zones).

    python3 tools/compression_prediction.py read <the dex of 192's folder> [--json <file>]
    python3 tools/compression_prediction.py freeze <dex> --rules 18 --write   # done once, at 1045: never again for 192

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

## tools/early_gate.py

The early gate replayed (1033, `graph_scale_dynamics/research/early_gate.py`, `gsd-early-gate-1`; the operator,
2026-12-09 20:03: "after enough hits, we should try and make a dynamic gate for those kind of chains to see if there
is to gain from pre filtering them without filtering out the potential others"). For a study bundle's folder it reads
every law at N=256, 1,024 and 4,096 from report 28 (`class_prediction.words_of_bundle`) and the hours of its runs at
4,096 and above (`tables/runs.ndjson.gz`); for a dex, the dex's own readings. Laws taken in the order their 4,096
reading came, it says for each pattern (the words at 1,024; at 256 and 1,024; those in the law's term set) and each
setting (laws to settle a pattern, the share alike) the laws the gate would have held at 1,024, the hours spared, the
held laws that read otherwise at 4,096 (misses) and the words no law let on showed (hidden), with the misses of the
chosen setting. Its let-through is the one rule's die (`gates.die`). The folder's dex carries the reading at every
write (`dex_written`'s `early_gate`), drawn on the Dex page; measured only, it holds nothing.

Since 1046 it also replays **deferring** (`early_gate.deferred`, `DEFERRED` the words at 1,024, 50 laws, 98% alike):
a law the gate would hold queued last instead of never, the hours at 4,096 and above one queue in the study's own
order; it says how much sooner the laws let on are read and that every law is read. On 191's final bundle: 104 of
2,595 laws queued last (2% of 201 core-hours), the rest read a median 0.9% of the hours sooner, 36% of them read by
half the hours either way: in 191, deferring buys almost nothing.

Since 1074 it also reads **the dex's keys** (`early_gate.dex_reading`, `gsd-dex-gates-1`), apart from the early gate
the dex writes: the twins at 1024 (the twin starts' words at 1,024 as the pattern, judged on those two words at 4,096,
acting only on a pattern that foretells empty or dark twins), each held law whose twin grew counted (`held_grew`),
and for a dex the rule on paper that a law penalising induced squares keeps the triangular lattice (`paper_rule`). With
`--criterion` (by default `study_193_dex_gates_criterion.json`) it says G1 to G3, and `--leave-out <dex>` judges them
only on laws that dex does not hold. On the final dex of 192: of 341 laws, the twin key at 50 laws and 98% would hold
116 and spare 55% of the hours at 4,096 and above, none of them grown; 120 of 122 laws that penalise induced squares
keep triangular. Since 1076 the default criterion is the second commitment (`gsd-dex-gates-criterion-2`, the first
kept as `study_193_dex_gates_criterion_1.json`): G1 a count, G2 every law the key stops, held or let through
(`gate_rows`, `held_grew`'s `stopped_grew`), G3 and G4 (a lattice start kept at 1,024 still kept at each size read
above, `kept_stays_kept`) failing at their first exception; and it prints each pair of twin words at 1,024 with its
laws, those quiet at 4,096, its growers and the first grower's place (`twin_patterns`). On 193's first bundle (965
laws, dex 192's left out) the key at 50 laws all alike held none; dark|dark grew in 24 of 458, empty|empty in 0 of 134.

    python3 tools/early_gate.py <bundle folder or dex>... [--json <file>]   # minutes on 190's bundle (2,936 laws), 12 s on dex 191
    python3 tools/early_gate.py <193's bundle> <its dex> --leave-out <dex 192>   # 193's dex gates, G1 to G4 (41 s)

## tools/class_reading.py

Reading B of 945, what a class is (contract `gsd-class-reading-1`; criterion
`graph_scale_dynamics/resources/readings/class_reading_criterion_1.json`, B1 to B5). From a study bundle it reads
every law's eight words at 4,096 by today's rules and measures how many of them the paper and the law's terms predict
on held-out laws (`research/class_prediction.py`: nearest neighbours and a table, no dependency beyond numpy), and how
many each start's word adds beyond the other seven. From a dex it measures which probes decide a word or an anchor,
four ways to group settled readings into outcomes (anchored on the calibration table's lattices, complete linkage, a
fixed grid, today's first example) and four classes of a law (role, scheme 916, the eight settled words, the settled
words and outcomes), each under noise of one standard error, random orders and the projection onto scheme 916
(`research/class_audit.py`). `--write` writes `graph_scale_dynamics/resources/readings/class_reading_1_judged.json`;
`--page` writes the page (`docs/readings/class_reading_1_judged.md`). About 40 seconds on 185's bundle and dex.

    python3 tools/class_reading.py --bundle <bundle> --dex <dex.json> [--draws 20] [--write] [--page <judged.md>]

## tools/class_anchors.py

The class reader's anchors on the instrument's own known graphs (949, `classes/known_answers.py`, contract
`gsd-class-anchors-1`; criterion `graph_scale_dynamics/resources/readings/class_anchors_criterion_1.json`, A1 to A3,
committed before it was read): every cell of the seed table from 4,096 read as a reading and anchored against the
table's own ring, square, cubic and 4D lattices; family by family, which dimension each anchors at. `--write` writes
`graph_scale_dynamics/resources/readings/class_anchors_1_judged.json`.

    python3 tools/class_anchors.py [--table <table.json>] [--write]

## tools/class_reader.py

949's acceptance of the class reader on a dex (`classes/checked.py`, contract `gsd-class-reader-checked-1`): each
law's 916 class against its class's projection, the classes that would hold two of 916's, the laws moved under
`--orders` random orders of the zones and laws, and the law pairs whose outcomes move under one standard error of
noise (`--draws` draws). `--write <name>` writes the reading into `graph_scale_dynamics/resources/readings/`; on dex
185 it is `class_reader_185.json`.

    python3 tools/class_reader.py <dex.json> [--table <table.json>] [--orders 30] [--draws 20] [--write <name>]

## tools/class_audit.py

The soundness of the classes on any dex (`research/class_audit.py`, the overhaul's sections 4 and 5): the words read
back from the stored numbers, how many flip under one standard error of noise, how many change between 4,096 and
16,384, the four groupings of reading B, the zones whose laws differ in class and the faults of the dex's class block
(a name given twice, a block older than the dex). Prints JSON.

    python3 tools/class_audit.py <dex.json> [--table <table.json>] [--trials 200] [--draws 20] [--orders 30]

## tools/data_audit.py

The data of a study bundle and a dex as they stand (`research/data_audit.py`, the overhaul's section 6): bytes held
in copies (one calibration table a campaign), the seeds whose lattice chains never ran because the chain from empty
reached the cap, seeds at two multipliers, each start's share of a seed's edges by size, how seeds ended, the focus
flag's keys by size, and a dex's reading and chain rows against the distinct ones. Prints JSON.

    python3 tools/data_audit.py [--bundle <bundle>] [--dex <dex folder>]

## tools/reach_geometry.py

Reading C of 945, can the moves reach a geometry (contract `gsd-reach-geometry-1`; criterion
`graph_scale_dynamics/resources/readings/reach_geometry_criterion_1.json`, R1 to R5, committed before its seeds ran).
`run` runs P1 from empty, with the whole square torus given beside it, as the fleet runs it, ten and a hundred times
longer at beta 2, and cooled by the language's own `dynamics.cooling` from beta 0.5 to 2 and to 8 over 25,000 sweeps,
at 1,024 and 4,096 on three seeds and the coldest at 16,384 on one (`research/reach_geometry.py`, damaged_torus.py's
run); a run already in the file is not run again. `judge` reads the file against the criterion: each end's share of
the torus's energy, squares a node, nodes of degree 4 and, on the first seed, the probes. The 31 runs are
`graph_scale_dynamics/resources/readings/reach_geometry_1_runs.json` (about 40 minutes of two cores);
judged: `docs/readings/reach_geometry_1_judged.md`.

    python3 tools/reach_geometry.py run --out <runs.json> [--jobs 2]
    python3 tools/reach_geometry.py judge <runs.json> [--out <judged.md>] [--json <judged.json>]

## tools/study_record.py

A study's record from its dex (`research/study_record.py`, contract `gsd-study-record-1`): the dex's sha256 and
science, every law's eight words at its size and at the size above as letters, its scheme 916 class and its zone,
and every zone's status, centre and edges. `--write` writes `study_<study>_record.json` into
`graph_scale_dynamics/resources/readings/` (185's, from dex 185, is the reference 186 is read against);
`--against` compares a dex with a committed record word by word and exits 1 on any difference. The dex is a
`dex.json`, a dex folder or its `.tar.zst`, of any contract `operations/dex.py` reads (991: 187's record, from
dex 187, is the base a study started on 991 or later is read against).

    python3 tools/study_record.py <dex.json | dex folder | dex .tar.zst> --study <id> [--write] [--against <record.json>]

## tools/blind_census.py

The blind draw of a study bundle counted (`research/blind_census.py`, contract `gsd-blind-census-1`): its blind laws
by regime, how far each was read (its largest size), how many score and in which band, the chain each scorer scores
best on and the dimension a twin reads where a twin scores. Read from the bundle's `tables/laws.ndjson.gz` and the
blind campaigns its `study.json` names; nothing is run again. 193's, from its bundle of 2026-12-15 09:26Z, is
committed as `study_193_blind_census.json`.

    python3 tools/blind_census.py <bundle folder | bundle .tar.zst> [--json <file>]

## tools/low_n_reading.py

What a start's reading at N says of the same law and start at 4N (`research/low_n.py`, contract `gsd-low-n-1`): for N
of 1,024, 4,096 and 16,384, whether a start no probe reads stays so (twins and lattices apart), and whether each
probe read at both sizes reads within 0.1. `freeze` grows the rules on the readings a dex imported from other studies
and, with `--write`, writes `low_n_criterion_1.json` into the tree; `read` judges the frozen rules on the readings run
in the dex's own folder, each rule holding where it has no exception there, its exceptions counted and named, and the
hours its dark starts' chains took at 4N said. 193's reading is committed as `study_193_low_n_reading.json`.

    python3 tools/low_n_reading.py freeze <dex folder | dex .tar.zst> [--write]
    python3 tools/low_n_reading.py read <dex folder | dex .tar.zst> [--criterion <file>] [--json <file>]

## tools/healing_scaling.py

The healing in a dex's central section read as a finite-size reading (`research/healing_scaling.py`, contract
`gsd-healing-scaling-1`): each cell (a central law, a size, a start and a damage that took an edge out) by its word at
each length; the share of each word by size and length; cells matched across sizes; the restoring share by the word
the start holds in its law's class; and, once the healing ten times longer is read, each class said as slower,
stopped or open by the counts of its cells that ease at 2,500 sweeps and restore at 25,000. 193's, from its dex of
2026-12-15 09:20Z, is committed as `study_193_healing_scaling.json`.

    python3 tools/healing_scaling.py <dex folder | dex .tar.zst> [--json <file>]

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

    python3 tools/behaviour_reading.py read <bundle folder | .tar.zst> [--json <file>]
    python3 tools/behaviour_reading.py read <dex folder | .tar.zst> --dex [--json <file>]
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

    python3 tools/study_194_reading.py <bundle folder | .tar.zst> [--json <file>]

## tools/study_196_reading.py

Study 196's eight bars (`study_196_criterion.json`, committed at 1125) on its bundle: how many laws campaign 0 drew and how many of the first ended, in the
order drawn; **Q1** no run's record holds more than one start; **Q2** the floor by start from 256 (`scheduling/run_length_floor.audit`), none missed;
**Q3** 195's T7 over every chain; **Q4** 195's T8; **Q5** 193's R6 over the bundle's runs; **Q6** no law the gates that hold (`empty`, `disconnected`,
`too_dense`, `nothing_read`) stopped or let through scores; **Q7** at least 85 of the first 10,000 laws score (193's count); **Q8** none of them scores on
the empty or the random start at a dimension of 1.5 or more. Beside them the draw's census (`research/blind_census.py`) and the degree predictor.
Q7 and Q8 are judged once the first 10,000 laws have ended, the rest at any bundle.

    python3 tools/study_196_reading.py <bundle folder | .tar.zst> [--json <file>]

## tools/study_195_reading.py

Study 195's eight bars (`study_195_criterion.json`, committed at 1106 and again at 1107 with T7 and T8) on its bundle, over the 754 members of dex 194 its law list names.
From 1109 each line names its bar beside the letter (`NAMES`: T1 no member differs from its record, T2 no archived law runs, T3 the run-length
floor holds, T4 no seventh word, T5 as many members read at 65,536 as in 194, T6 as many read again by a space probe as in 194, T7 every chain
carries its counts and they add up, T8 every stored mean is its seeds' mean), and the JSON gives each bar its `name`
(`study_195_laws.json`): how many are read at 65,536, ended below it and why, or still going (a progress reading while any is); **T1** no member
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

    python3 tools/study_195_reading.py <bundle folder | .tar.zst> [--json <file>]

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

    python3 tools/start_brackets.py <bundle folder | .tar.zst> [--json <file>]

## tools/richer_words.py

What each start's word holds beside it, in shadow and deciding nothing (1110, `research/richer_words.py`, `gsd-richer-words-1`; the build map of
2026-12-19, decisions 3 and 8). At every law's largest size, from the conditions scheme 916 reads (`observability/schemes.enriched`, as the dex keeps
them): a **dark** start by why, in pieces (largest piece under half the graph), a random graph at its degree (whole, reach within the catalogue's
bound, `operations/compressed_classes.dark_of`) or unread otherwise; **a line** on pieces or on a giant (the rule's own bound); and every start's
**shape** from its curvature (a web, branching, flat, triangled, clumps: `observability/schemes.shape_by_curvature`). Each by temperature. Then
**from size to size**, a start's word against the next size's, a line and dark split on pieces or on a giant; **the empty and random starts**, whether
their ranges of end edges over the seeds meet at each size; and **the Einstein ratio** d_s d_w / 2 d_V seed by seed from each chain's own probe
values (1109), against the span the frozen lattice chains of the same size give in the same bundle, every start with all its seeds outside it named.
On `study_195_2026-12-20T00-12-11+0100`: 718 laws; dark a random graph at its degree 1,435, in pieces 446, unread otherwise 407; a line on a giant
492 and on pieces 461; from 1,024 to 4,096 a line on pieces reads another word at 4,096 in 30 of 225 starts and on a giant in 11 of 513, dark on
pieces in 218 of 604 and on a giant in 76 of 1,613; 1,549 of 3,127 laws and sizes end their empty and random starts in ranges that do not meet; the
frozen lattices span 0.892 to 1.052 at 4,096 and 129 starts have every seed outside their size's span. Not yet read here: each seed's own word, and
the words by the folder's own route (`docs/ROADMAP.md`). From 1111 the same tags stand beside each law's class in the dex the folder writes
(each law's `tags`, each class's counted in the class table), never in the class's key, and the Dex page finds a class by a word or a tag.

    python3 tools/richer_words.py <bundle folder | .tar.zst> [--json <file>]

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

    python3 tools/floor_audit.py <bundle folder | .tar.zst> [--from N] [--json <file>]

## tools/shadow_classes.py

Which classes would change if the words were read the shadow's way (1105)? For every law of a bundle a space probe reads at N=4,096 or above:
its class by scheme 916 at N=4,096 beside the shadow's at the largest size where all eight starts read (`research/behaviours.shadow_words`:
a line read on a piece under half the graph is dark, a lattice kept off its own degree is another, a start whose every seed ended at the cap
is full, from the starts' ends 1102 records). Each law that would change is named, with how many change by the words alone and by the size alone.

    python3 tools/shadow_classes.py <bundle folder | .tar.zst> [--json <file>]

## tools/landscape.py

Did anything change in the landscape between two dexes, one from before and one from after a change of the rules (1096)? The first
line is the answer; then whether the new code still gives the old runs, how many laws moved at each size beside how many new seeds
alone move, and each law that moved, from what to what. Exit 3 where the old runs do not come out the same. The Dex page shows the
same under "two dexes compared". Then (1101) every difference, law by law, none cut: laws in one dex and not the other and why, read deeper,
another class, a start ending otherwise, a probe value moved; `--json` keeps every row. `docs/ARCHITECTURE.md` says how it is judged.
From 1111 a combination no law showed before is weighed against the chance pairs by the same exact count as the words, and laws that
moved where chance was measured on too few laws read "too early to say", never "nothing beyond chance" (the outside review of 2026-12-18).

    python3 tools/landscape.py <dex before> <dex after> [--json <file>]

## tools/stopped_by_empty.py

The laws of a bundle's study that stopped at a size their start from empty was not at rest at while another start was, each
with the size and those starts (1095). A start is at rest where no seed of its longest run there was refused on its own
(`refused_alone`) and none filled up to the degree cap. Study 195 begins with 194's.

    python3 tools/stopped_by_empty.py <bundle folder | .tar.zst> [--json <file>]

## tools/certificate_audit.py

The certificate audited on known answers (`research/certificate_audit.py`, `research/certificate_judged.py`,
criterion `certificate_audit_criterion_1.json`, committed before its runs). `sample` draws 187's laws of parts B and
C from a bundle (`certificate_audit_1_laws.json`); `run` makes the runs not yet in its file, two at a time, under a
counting window (`late_run`, the rule since 992, or `last_chunk`, 991's) and the drift's widening (`lag_one`, the rule,
or `tau`); the split between the twin starts that 992 and 993 set two ways left with 1123, so the recorded runs that
differ in it are read and not made again; `judge` reads them against the criterion,
writes the judged reading and, with `--compact`, the runs with each one's last two checks
(`certificate_audit_1_runs.json`). Since 1021 each run also says every start's own verdict (`alone`: certified on
its own, or the codes its last two checks name it by, and how many checks it had). About 25 minutes of two cores for
both windows.

    python3 tools/certificate_audit.py sample <bundle> [--n 256] [--count 12] [--write]
    python3 tools/certificate_audit.py run --out <runs.json> [--jobs 2] [--parts KBC] [--window late_run|last_chunk]
        [--drift lag_one|tau]
    python3 tools/certificate_audit.py judge <runs.json> [--md <judged.md>] [--json <judged.json>] [--compact <out>]

## tools/study_188_reading.py

Study 188 read against its criterion (`graph_scale_dynamics/resources/readings/study_188_criterion.json`, P1 to P6)
and set beside 187's census: the blind draw's share at zero temperature (P1); the certified share of sizes by regime and
N, by `research/certified_census.py`, against 187's (P2 at zero temperature, P3 in equilibrium); every chain row's
verdict and time (P4, 994); the runs read along their course at 1,024, 4,096 and 16,384 (P5, 995); the most common
class under 916 and the classed laws that read another dimension from empty or random (P6). Beside them, reported and
not judged: the census whole, the classes and zones, the runs read along their course at every size. A bundle that is
not 188's is read and set beside 187's with nothing judged: run dry on 187's last bundle at 996 (35 s).

    python3 tools/study_188_reading.py <bundle | bundle folder | bundle .tar.zst> [--json <reading.json>]

## tools/study_189_reading.py

Study 189 read against its criterion (`graph_scale_dynamics/resources/readings/study_189_criterion.json`, P1 to P7): P1 to P4 and P6 by `tools/study_188_reading.py`'s own code (its `fetch` and `read`, the bundle read once), against 187's census as 188's criterion has them; P5, no law left live whose latest decision is a buy that made no work 10 minutes or more before the bundle (the laws table's state, the decisions' latest by id); P7, no queued run waiting while none runs, by the first campaign's report 25 (its live compute by campaign, host-wide) at the bundle's time, not judged where every campaign is paused. Beside them, 188's reported numbers, the laws left live and the fleet's queue. A bundle that is not 189's is read with nothing judged: run dry on 188's last bundle at 998 (8 s), it names 188's six laws and its 337 queued runs with none running.

    python3 tools/study_189_reading.py <bundle | bundle folder | bundle .tar.zst> [--json <reading.json>]

From 1005, where a bundle holds `tables/runs.ndjson.gz`, it also reports the fleet over the hour before the bundle
(`fleet_last_hour`, `observability/fleet_order.py`), beside P7, which is read as 189's criterion has it. From 1007 it
reports the seeds' end times (`seeds_ending`, `fleet_order.quiet_stretches`): the longest stretch with no seed ending
and how many reach five minutes. On 189's bundle of 2026-12-08T06:00:18Z: 65,726 seeds, the longest stretch 2.0
minutes, the bundle's own pause, where P7 read 422 queued and none running (`docs/agent/past/STUDY_189_READING.md`).

## tools/study_190_reading.py

Study 190 read against its criterion (`graph_scale_dynamics/resources/readings/study_190_criterion.json`, P1 to P10):
P1 to P4 and P6 by `tools/study_188_reading.py`'s own code and P5 by `tools/study_189_reading.py`'s, as 189's; P7, no
whole minute of the hour before the bundle with a run queued and none running (since 1006; the seconds of every
shorter gap said beside it), and P10, the runs that gave their slot up at
most 5% of all runs' wall seconds, both from `tables/runs.ndjson.gz` (1005) by `observability/fleet_order.py`; P8, no
frozen law the focus ended mapped ring by ring, and P9, every law it ended mapped carrying its knockouts, from
`focus.json`'s laws ended. Beside them, the fleet's last hour by the order's parts and the fleet by hour. A bundle that
is not 190's is read with nothing judged: run dry on 189's last bundle at 1005 (6 s), P8 and P9 name Z1 and Z2,
frozen, mapped ring by ring with no knockout first, and P7 and P10 wait on a bundle with its runs.

    python3 tools/study_190_reading.py <bundle | bundle folder | bundle .tar.zst> [--json <reading.json>]

## tools/study_191_reading.py

Study 191, the merge, read against its criterion (`graph_scale_dynamics/resources/readings/study_191_criterion.json`,
M1 to M6, committed at 1026 before any start). From the bundle alone: M1, each dex uploaded read in at most 120
seconds after the event its upload writes (`focus.json`'s events beside its seeded records); M2, each dex's own
read-in mode in the register and every judged law of a dex beside its record's prior flag (`register.modes`,
`dex_check`); M6, 190's P7 and P10 by `tools/study_190_reading.py`'s code. With the folder's dex and the two dexes as
uploaded: M3 and M4, dex 187's H1 and H2, by `heal.reading` as `tools/dex.py heal` reads them; M5, the merge (every
law of both dexes in the folder's dex or held back with a reason, no run without a verdict, no two classes with the
same eight words, dex 190's classes numbered as dex 190 numbered them). A bundle of another study is read with
nothing judged. Run on the rehearsal's bundle at 1026 (45 s): M1 holds (0 and 20 seconds), M2 fails on its words
"dex 190 as recorded" (a dex of 1006 is read as every law), M3 and M4 not yet, M5 and M6 hold so far.

    python3 tools/study_191_reading.py <bundle> [--dex <the folder's dex>] [--recorded <dex 190>] [--record <dex 187>] [--json <reading.json>]

## tools/study_192_reading.py

Study 192, the default explore from empty, read against its criterion
(`graph_scale_dynamics/resources/readings/study_192_criterion.json`, E1 to E7, committed at 1034 before any start).
From the bundle: E1, nothing read in before the first upload and every record read in one uploaded (`focus.json`'s
uploads and seeded records, `study.json`'s campaigns); E2, the upload read in at once (191's M1); E3, the dex read in
as recorded or one reading a zone (`register.modes`); E4, what the folder found of dex 191 by itself before the dex
entered: each law of the folder's own campaigns (every one but the dex's) by its eight words at N=4,096
(`class_prediction.words_of_bundle`) and its first run there, matched to dex 191's classes (`dex.with_classes`), the
classes and laws found and since when, judged where the dex entered 12 hours or more into the blind draw; E6, 191's
M6; E7, the early gate's chosen setting over the same laws (`early_gate.replay`), measured. With the folder's dex: E5,
the merge. Before any upload it says what has been found so far. A bundle of another study is read with nothing
judged. Run dry at 1034 on 191's bundle: E5, E6 and E7 hold; on 190's own campaigns E4 reads 54% of dex 191's classed
laws by 12 hours, 59% by 24.

    python3 tools/study_192_reading.py <bundle> [--dex <the folder's dex>] [--uploaded <dex 191>] [--json <reading.json>]   # 71 s on 191's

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

Study 193, 192's draw again at a run length that does not fall with size, read against its criterion
(`graph_scale_dynamics/resources/readings/study_193_criterion.json`, R1 to R7, committed at 1066 before any start).
From the bundle: R1, no size of a law and start from 1,024 ran a chain fewer moves a node than a smaller size of it
did (a seed ended by its budget or frozen left out, as the floor allows); R2, the rings of law 23b6e2e4 at 65,536,
mean extra edges a chain and mean degree; R5, the lead 2d87fd91's d_B step to 1,048,576 on its triangular start, if
pressed; R6, the share of core-hours given up (190's P10) and the runs that waited while a later tier began; R7, D1
and D2 (`tools/density_reading.py`'s counts on all of the folder's blind laws) and E7 (192's). With dex 192
(`--before`): R3, its cells' last doubling (`observability/doubling.py`) against the cells run again here at twice
their moves a node or more. With 192's bundle (`--before-bundle`): R4, the d_B steps it read across a budget drop
(`steps_of`), read again here. A bundle of another study is read with nothing judged. Run dry at 1066 on 192's bundle
and dex: R1 7,665 of 25,521 sizes under a smaller one, R2 56.1 extra edges (the size), R4 19.3% of 924 steps, R6 17.9%,
R7 D1 97%, D2 10%, E7 none missed; R3 and R5 not read. 30 s. Since 1077 (`gsd-study-193-reading-4`, its verdicts as
committed) R1 also says why each chain ran under its floor (`split`): it never passed its certificate and ended at its
ceiling; it passed before the longer run of the smaller size was recorded, in another campaign or in its own; or it
passed after, the floor's own miss. On 193's first bundle: 868, 287, 112 and 66.

    python3 tools/study_193_reading.py <bundle> --before <dex 192> --before-bundle <192's bundle> [--json <file>]

## tools/start_table.py

A bundle's classes take the numbers of the folder's class register it carries since 1013 (`dex.py classes`;
`tables/class_register.json`). Each start of a bundle's blind draw, size by size, as Home drew it from 1006 to 1007 (`observability/start_table.py`,
`gsd-start-table-1`): from `tables/chains.ndjson.gz`, the chains of the campaigns `study.json` names blind, the number
that ran, the share that ended with no edge, a chain's seconds at the median, at the 90th percentile and in all, the
median moves, the median chain's mean degree at its end (twice its edges over N), and each size's median seed memory
(the last whole attempt's peak). Home no longer draws it (1008); a test reads a folder's chain rows through the same
`cells_of` a bundle's take. Read on 189's last bundle at 1006 (1 s, the blind batches 1 to 4; the focus's campaign 5 is
not the blind draw's) and on 190's of 08:04:07Z at 1008.

    python3 tools/start_table.py <bundle | bundle folder | bundle .tar.zst> [--measure <a measure or all>] [--json <table.json>]

## tools/dex_history.py

A dex's tree of times (`operations/dex_history.py`, contract `gsd-dex-history-1`), read from its own chain runs and
laws: for each law, size and start, the first and last time a run of it was recorded, its runs, seeds, certified and
refused seeds; for each law how many times it was verified, first and last, by which builds and rules; the classes in
the order they became known. A run from before 994 carries no time of its own and is dated by the bundle or dex it came
in (`dated_by_source`).

    python3 tools/dex_history.py <dex.json | dex folder | dex .tar.zst> [--json <tree.json>] [--classes 20]

## tools/certified_census.py

How much of a study the rule of 989 would have let through (`research/certified_census.py`, contract
`gsd-certified-census-1`): each law's latest decision record of each size, read from the bundle's decisions table,
counted by regime and N twice: certified (every seed ended completed or frozen) and completed only (how the P0
handover counted). Beside them, the classed laws whose two class sizes are in those records and how many are
certified at both. The campaigns the decision engine does not decide (the zone search, the dex's verify, the push)
write no decision, so their seeds are not in it. `--write` writes the census into
`graph_scale_dynamics/resources/readings/` (991: `study_187_certified_census.json`).

    python3 tools/certified_census.py <bundle | bundle folder | bundle .tar.zst> [--write <file name>]

## tools/starts_bundle.py

Every law's starts in a study bundle, read against what was decided for it.

    python3 tools/starts_bundle.py <bundle> [--json <out>] [--md <out>] [--laws <laws out>]
        [--against <an earlier bundle's laws file>]

## tools/starts_check.py

The starts' reading checked on graphs whose answer is known, against the references the calibration table's cells
give (`docs/ARCHITECTURE.md`, "Calibration"): this folder's table, or another's with `--table`. The references are
measured by the fleet with its table, at its first start; no command writes them. Its chains are the starts a law
runs (`measurements/starts.run()`), and its criterion by default
`graph_scale_dynamics/resources/readings/starts_known_answers_criterion.json`. About eight minutes on two cores.

    python3 tools/starts_check.py check --judge <criterion> [--out <file>] [--table <a calibration table>]
        [--first-seed 10 --sizes 1024,4096,16384]   # held out: reported, not judged

## tools/film.py

A film of one chain of a law, from a dex (1115, on `research/film.py`, contract `gsd-film-3`; the operator's films of 2026-12-20). It
runs the chain's seed again by the engine from its start (empty, the random start as `given`, or a lattice start by its name), building
the start as the fleet builds it from the family the record names, to the moves the record ran; reads the graph at stages spaced evenly
in the logarithm of the sweeps (220 asked, fewer where they round to the same sweep) and drops each once drawn; refuses (exit 2,
nothing written) where the last stage is not the record's end (edges, largest degree, pieces by size), where the record's moves are not
whole sweeps, or where it ended at the mean-degree cap. Each stage is laid out until it settles; the dots move only between stages that
keep at least half their edges, else the film cuts with a fade of three frames and says so on the frame. The head is the law page's:
the name (`law_code.name`), the composition (`law_label`), the rows of temperature, locality and global moves, the paper screen; under it
the sweep, mean degree, H per node (the chain's own energy over N, with its lowest where the law has a floor), junctions, the share
of moves accepted, the largest piece and the pieces; above the bottom plot, how many nodes have each degree, in its colour (1126). A chain whose edges still change, or whose energy
still falls (1126), at its record's end is carried on past it, marked as such. It runs on the fleet's engine (1126; the Python engine before). Written as H.264 (matplotlib draws, imageio-ffmpeg encodes) with a JSON beside it of what each stage
read (`course`). The law C9 334e~03cad673~cdca from empty at N=256 on seed 15: 150 stages, 1,282 frames, its end its record's,
in 86 s here.

    python3 tools/film.py <dex folder or .tar.zst> --law "<name as the law page writes it, or its id>" --n <N> [--start empty]
        [--seed <seed>] [--stages 220] [--out <file.mp4>]   # default: films/<short id>_N<N>_<start>_seed<seed>.mp4

## tools/film_covers.py

Gives films already made their last frame as their cover, the picture a file manager shows in place of a frame from early in the film (1126; the operator, 2026-12-22 00:44). It takes folders
or films by name and skips those with a cover (`--again` makes them anew). `film.cover` reads the last frame, writes it beside the film's own pictures as an attached picture (`covr`
in the MP4) without encoding a frame again, and replaces the file only where the pictures' SHA-256 is the same as before. The file's time moves by one second, so a thumbnail kept by the
desktop is made again and the files keep their order. A file it cannot read is named and left as it was (exit 1). `film.film` calls the same function, so a film made from 1126 has its cover.

    python3 tools/film_covers.py <folder of films, or films> [--again]

## tools/fleet_reading.py

How a study's fleet spent its simulations, from a study bundle, and between two bundles. From 1109 it also lists the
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

## tools/frozen_on_paper.py

The frozen zone on paper, set beside what a study ran (913, contract `gsd-frozen-on-paper-reading-1`, on
`research/frozen_paper.py`, `gsd-frozen-on-paper-1`; the operator's question of 2026-11-28 23:16 about a formula, and
their word of 2026-11-29 08:14 to build it as a reader first). At zero temperature a move is taken when the energy
does not rise, so a lattice start is untouched exactly when every single move raises it. For a law and a lattice the
reader takes the reference engine's own energy change (`engine._energy_model`, `engine.swap_change`) for every move
at one node of the lattice built at `--n` (1,024): each delete, each add to every other node, and where the law
swaps, every swap of an edge at that node with an edge within four steps and with one far away; a lattice start is
the same at every node (held by a test). It runs no chain. Two readings on a bundle: the dex's laws at zero
temperature, six lattices each, against the starts no seed moved at 1,024 and at 4,096; and, along each coupling
line of every zone searched at zero temperature, each step's lattices the centre leaves untouched, on paper against
the run, with the first step that moves each. A law at a finite temperature is not read: a move that raises the
energy is taken at a rate there. On study 181's bundle the paper and the runs agree on 1,248 of 1,248 lattice starts
and 168 of 168 steps. About six minutes on two cores for the dex, twenty with the lines.

    python3 tools/frozen_on_paper.py <bundle or its .tar.zst> [--n 1024] [--workers 2] [--no-lines] [--json <out>]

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

## tools/first_chunk_prices.py

The ways to price a first chunk judged on what a study's laws cost (943, contract `gsd-first-chunk-prices-1`). It
reads a bundle's `tables/decisions.ndjson.gz`, where each decision that bought a size records its law's cost a move in
its first chunks at the size it came from (`facts.first_chunk`), takes each law's next size as what it cost in fact,
and counts for each way, over every size a law climbed to: those over their budget in fact, those it would have
started that ran past, and those it would have parked that would have fit. On study 185's bundle of 2026-12-03 10:22Z:
4,600 sizes priced, 13 over their budget; one size below started all 13; two sizes 3, parking 14 that fit; three
sizes fitted 3, parking 9 (943's way); the steepest of the last two 3, parking 15.

    python3 -I tools/first_chunk_prices.py <study bundle folder, or its decisions.ndjson.gz> [--json <out>]

## tools/gates_map.py

The map of gates and streams, drawn from the code.

    python3 tools/gates_map.py            # write docs/diagrams/gates_and_streams.json and .svg
    python3 tools/gates_map.py --check    # exit 1 when the committed map is not what the code says

## tools/gsd_pgdata_cow.py

Copy-on-write placement of PGDATA, and moving it to a nodatacow directory.

    python3 tools/gsd_pgdata_cow.py inspect
    python3 tools/gsd_pgdata_cow.py migrate [--yes]

## tools/held_lattice_exactness.py

How near its exact lattice each lattice a study's laws held ends.

    python3 tools/held_lattice_exactness.py <unpacked study bundle> --json <out> [--md <out>]

## tools/history_reading.py

The laws whose starts end apart, by what keeps them apart, and every law whose lattice keeps its reach while
changing up close (contract `gsd-history-reading-1`; analysis rounds 2 and 3).

    python3 tools/history_reading.py <study bundle> --json <out> --md <out>

## tools/holders_lowest_energy.py

Where each law that holds a lattice (`holds`, `selects`, `grows` or `converts`) ends lowest in energy: a held
lattice, alone or not, or another start (contract `gsd-holders-lowest-energy-2`), from report 28's starts' reading
`lowest`, which a bundle made on 742 or later fills. Another start is apart only by the margin a held lattice needs
(2% or two standard errors); within it, `another start, not apart` (748: before, any margin counted, and `converts`
was left out).

    python3 tools/holders_lowest_energy.py <study bundle> --laws <its starts' law file> --json <out> --md <out>

## tools/holds_reading.py

Which holds survive: the laws holding a lattice from one bundle's law file to the next.

    python3 tools/holds_reading.py <law file> <law file> [...] [--md <out>] [--json <out>] [--judge <criterion>]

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

## tools/laws_of_a_bundle.py

Every law of a study's bundle, whole (860): taken from the bundle's laws table where it carries `spec` (since 860),
else a blind batch's laws drawn again from its design's search seed on this tree and the standing controls' from
their criterion, each checked by its fingerprint against the law's id. A bundle whose design differs from this tree's
(its `design_sha256`) is refused. Exit 0 when every law is had whole.

    python3 tools/laws_of_a_bundle.py <bundle folder>                       # per campaign: carried, drawn again, neither
    python3 tools/laws_of_a_bundle.py <bundle folder> --out laws.ndjson.gz  # one row per law: campaign, id, spec

On 174's bundle of 2026-11-24 23:19Z: all 10,005, the 10,000 blind laws drawn again bit for bit in 3.4 s.

## tools/law_rows.py

No command: every law of a study's campaigns as one compact row, from each campaign's report 28, for the readers. Its
`LATTICES` are the one definition's (`measurements/starts.py`); a reader that lays out a column or a key a lattice
(`tools/starts_bundle.py`, `tools/sample_reading.py`) takes the lattices its bundle's laws were given
(`lattices_given`), so a bundle of three lattices reads as it did and one of six shows six. Since 771 it also loads a
bundle whole for a reader, as the judges' loader did: `study` gives each campaign with its report 28, its ledger, its
chains and the sections that failed or are absent, and `drawn_laws` every blind law with its fate, regime and score.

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

## tools/neutral_moves_check.py

Whether a hold is the law's or the rounding's (`run`, `judge`), and every hold of a bundle marked by what its law sees
(`mark`).

    python3 tools/neutral_moves_check.py run --criterion <criterion> --out <run.json> [--md <out>] [--workers 2]
    python3 tools/neutral_moves_check.py judge <run.json> --criterion <criterion> [--json <out>] [--md <out>]
    python3 tools/neutral_moves_check.py mark --bundle <study root> --laws <the starts' law file> --json <out> --md <out>
    python3 tools/neutral_moves_check.py select --bundle <study root> --laws <law file> --out <file>
    python3 tools/neutral_moves_check.py scorers <run.json> --bundle <study root> --laws <law file> --out <file>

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

## tools/score_list.py

The score's list, read on a pilot's record (the chain from empty, which a bundle's rung rows carry; a record is what
`tools/pilot_difference.py --record` writes, and none is committed since 785) or on a study bundle, where every chain of every law is scored again from report 28's values and its starts' reading's fates, one
campaign's report at a time. Each scored law with its points (of 15 since 784), the size it reached them at and why; a
control's given start is named by its family (report 28's `given_family`). A bundle carries no seed's settle class,
so on a bundle the score reads its floor, its scale and its next step, and counts every seed (848).

    python3 tools/score_list.py <study bundle, or a record> --md <page> --json <file>

## tools/perturb_reading.py

Study 175's verdicts, read on its bundle (847; `gsd-perturb-reading-2` since 849): for each holder of
`study_175_holders.json` found in the bundle, what its scoring chain read at its top size in 174 (the median of its
probes there, and its mean degree), whether its run again reads the same values at every size it has decided, and
each variant's state at each radius. A variant is read when its law was decided at the holder's size, other than by
buying longer chains there: alike (the same chain at that size, its d and mean degree within the criterion's tenth) or
unlike. One stopped, parked or done below that size ended there and is not alike, as the criterion has it; one still
running is unread. A radius holds at three alike, fails when its alike and unread together cannot reach three, and is
open otherwise. The verdict is the criterion's (`study_175_criterion.json`): a stream when the 1e-9 variants do not
hold, a point when 0.001 does not, or a region to the largest radius up to which every radius holds; a holder whose
deciding radii are open is open, with the region it has so far. With every variant read it is 847's verdict. Beside
it, recorded only and added after the study started: kept or made, which of the holder's other starts read alike its
chain at its size (made when one does), and its chain's accepted moves per edge there (`tables/chains.ndjson.gz`).
The laws are made again from the design, so a law is told by its id.

    python3 tools/perturb_reading.py <bundle of study 175> --md <page> --json <file>

## tools/catalogue_reading.py

Every law of a bundle placed in the catalogue of behaviours (850; `docs/ARCHITECTURE.md`, "The catalogue of
behaviours"), control campaigns left out: each law's kind at every size report 28 reads and at its deepest; for the
laws read from 16,384, each kind called at 1,024 and at 4,096 against the kind at the deepest size (held: the early
call was right; caught: the deepest kind was already called); the lattice chains still at 1,024 and 4,096 and whether
they stayed still; and every scoring law under the score in force (gsd-law-score-9 since 856: a still lattice scores
1), each beside what it scored with no chain read as still. Since 856 a chain is also read for the small-world kind
(the catalogue's `rule.small_world`), which needs its reach and the size a quarter below it, and each law is scored
with its chains' accepted moves an edge from `tables/chains.ndjson.gz`, so a bundle made before 856, whose report 28
has no `moved` column, is scored as the fleet scores it now. Seconds on 175's bundle, under three minutes on 174's.

    python3 tools/catalogue_reading.py <bundle> --md <page> --json <file> [--no-scores]

## tools/small_world_reach.py

The random reach the small-world rule assumes, read on known answers (856): the random start
(`measurements/random_starts.build`) at mean degrees 2 to 32 and 1,024 to 16,384 nodes, three seeds each, by the
estimator's own reach (`estimators.volume_growth`), against ln(N/2)/ln(k) plus the catalogue's offset; and the six
lattice starts as built, with each one's reach over the random reach of its degree. Exit 1 when a random start reads
more than 1.05 steps off or past the rule's band. About 35 seconds.

    python3 tools/small_world_reach.py --json <file> --md <page>

## tools/held_by_a_gate.py

The laws a gate holds at one size, and which of them read something there (864): every law whose latest decision
in a study's bundle stops it at the gate and size named (`starts_alike` at 16,384 by default), each classed by the
best reading of any of its starts at that size in report 28's `every_chain` values. A chain reads where any of its
four probes has a mean there, its d the median of those it reads; the best chain reads the most probes, the chain
from empty first among equals, then the random start's, then the lattices in their order. Under 1.3 is a line or a
ring, 1.3 to 2.5 the middle, above 2.5 the rest, no chain reading is nothing read. The run-on list is every held law
that reads something; the Map page's "run them on" names those of them the folder holds (`operations/run_on.py`).
On 174's bundle of 2026-11-25 09:59Z, in 2 s: 193 held, 40 lines or rings, none in the middle or above, 153 nothing
read (`study_174_run_on.json`).

    python3 tools/held_by_a_gate.py <bundle> [--gate starts_alike] [--at 16384] --write <file.json>

## tools/top_laws_alike.py

What the laws the score settles share, read on a study's bundle (847): the drawn laws the score settles, their
scoring start not frozen, beside the laws that reached 4,096. Each term's share among them
over its share among those (with its signs), their term sets with the chains and dimensions they read, the same by the
dimension read, and their dynamics (zero temperature, beta at finite temperature, locality, swap share). The laws'
specs are the law ledger's of report 28; `--as-carried` reads the scores the bundle carries instead of scoring again.

    python3 tools/top_laws_alike.py <bundle> --md <page> --json <file>

## tools/lexicon_reading.py

Every law of a bundle against every known type (878, `observability/lexicon.py`): each law at its deepest size, its
distance to each of the lexicon's types in the type's own spreads, its nearest type or "a new zone", the count of laws
by type and the best-scoring laws with their nearest two. The types are read from the bundle's own calibration table,
else this tree's (`--table` names another).

    python3 tools/lexicon_reading.py <bundle> [--md <page>] [--json <file>] [--top 100]

## tools/phenotype_reading.py

Every law's phenotype in a bundle (879, `observability/phenotype.py`): its mean degree, giant piece, four d's and
reach over N from `tables/rungs`, each described by the fewest of a constant, a power of N and a line in log N; the
categories those make, counted over the laws; and the calibration geometry whose phenotype each law shares most.

    python3 tools/phenotype_reading.py <bundle> [--table <calibration table>] [--json <file>]

## tools/conditions_reading.py

A study bundle read by the condition of every start (913, contract `gsd-conditions-reading-1`, on
`observability/conditions.py`; the operator, 2026-11-29 08:19: "more 'probes' that check for specific conditions").
It is the handover's scratch script made a tool on the build's own module, and it runs nothing: each law's chains are
rebuilt from report 28's values and the chains table (the accepted moves of every seed, so "untouched" is every
seed's). Six parts: the dex by class (what its laws keep, change or turn into a line, the classes, the zones offered
and parked, the recorded scores by what a law does, any twin start reading above a line); every step of every search
judged again by all eight starts against the curves' verdict, and where each line's first change falls by each
judge; the edges (across which a condition changes, on which it still does at 16,384, which are edges by the new
judge and hold by it); a kept lattice told early, per start and per law; each start from 4,096 to 16,384; where the
search's time and the push list went by the centre's class. On study 181's bundle: `docs/build_notes/BUILD913_NOTES.md`.
`--json` keeps every row, the lines and edges one by one.

    python3 tools/conditions_reading.py <bundle or its .tar.zst> [--json <out>]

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

## tools/dex_patterns.py

What the laws of a dex are, read on a study bundle from the campaign that ran them again (911, contract
`gsd-dex-patterns-1`; the operator, 2026-11-28 23:16: "a deep study on all the dex data, are there any other patterns
were missing or questions we should be asking?"). Seven tables from the bundle's laws, chains and report 28: what each
recorded score is (which starts read which dimension, how their lattices ended, the degree the law's terms want on
paper); the laws that read anything from empty or random, and how high; the lattice starts by how far the law moved
them, with the one threshold on accepted moves a node that best says which still read their own dimension; what the
probes read on a lattice no law moved, by lattice and size (the instrument alone); the plainest pattern (which
lattices stand, a ring-maker or not, what the chain from empty does) and how many of them there are; where the
evolving time goes, by size and start; and how the starts that read nothing end. It reads the dex campaign named in
the bundle's `focus.json` unless `--campaign` names another. Under a second on study 180's bundle (230 laws to 4,096);
its reading is in `docs/build_notes/BUILD911_NOTES.md`.

    python3 tools/dex_patterns.py <bundle or its .tar.zst> [--campaign <id>] [--json <out>] [--md <out>]

## tools/dex.py

The dex outside a folder (882, `operations/dex.py`). `make` reads any number of dexes and study bundles, old or new,
and merges them into one new dex: every law that scores in any of them by its spec, every code and every reading of
its score with the source and science that read it, its chains (what a run again must reproduce) and rungs, the
regions; its score stands only where a part of the dex's science read it (this tree's science unless `--science-of`
names a part). `show` prints a dex's or a bundle's laws best first, with their checks.

    python3 tools/dex.py make <dex or bundle>... --out <folder> [--label 174_176]   # writes dex_<label>_<utc>.tar.zst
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

`--against` compares the two files key by key, every name as written: a renamed key is a change (822). `reports`
builds every numbered report from a snapshot, as `tools/report_audit.py` does.

## tools/package_release.py

Validate the tree and write the numbered source archive, `GSD<N>.tar.zst`.

    python3 tools/package_release.py --output <dir>          # the full lane, then the archive
    python3 tools/package_release.py --fast --output <dir>   # the fast lane (never two releases in a row)

Refused in a folder where a fleet or a dashboard is live (`tools/gate.py`'s refusal), and while a switch that makes a
test write its own fixture is set (`GSD_WRITE_REPORT_SNAPSHOT_FIXTURE`). Since 742 it also refuses: a tree that moved
while its lane ran (every shipped file but those the release writes, hashed before the lane and checked after); a
moved `tests/fixtures/committed_readings.json` its notes do not name, against the last build's record of its
files; and `--skip-tests`, `--skip-compile` or `--skip-wheel` without `--no-bump`, which then
writes `GSD<N>_unverified.tar.zst` and spends no number.

Since 748 one tree packs to the same bytes: members in path order, owner 0:0 with no names, mode 644 or 755, and one
time for the whole build (2026-01-01 00:00 UTC plus the build number in seconds, so a folder unpacked over another
build keeps no stale bytecode). A link ships as a link, never as what it points at (a link to `.env.postgres` would
have shipped the password); a link out of the tree, or a file reached through one, is refused. The archive is checked
against the hashes taken before the lane (`tested_tree`), and only the files the release writes itself against the
tree as it is, so a file that moved after the lane cannot ship. Since 837, in a git checkout it ships only the files
git tracks, and names every file it left out (`left out, not tracked by git: ...`), so a host's or a tool's leftovers
in the tree never reach an archive; an unpacked archive with no git ships what it holds.

## tools/paper_keepers.py

Which lattices a law keeps, read from its energy with no run (936, `operations/paper_keepers.py`, contract
`gsd-paper-keepers-1`). Each lattice is built at `--n` (64 by default) and every move the law proposes from one node
is priced (each lattice is the same from every node): the deletion of each of its edges, the addition of each edge
it lacks, each swap of one of its edges with any other; a move the law's mix never proposes is not priced. At zero
temperature a move that does not raise the energy is taken, so a lattice whose every move raises it is **a strict
minimum**, kept for ever; one with a move that holds it has **level moves**, one with a move that lowers it **a move
downhill**. Three rules call a lattice kept: `strict`; `shape`, no add or swap downhill; `shape_level`, no add or swap
downhill or level. Each is scored against the state each start's reading records in the dex, and judged by
`graph_scale_dynamics/resources/readings/paper_keepers_criterion.json` (Q1 to Q3, committed before it was read on
any law outside 184's dex).

    python3 tools/paper_keepers.py <dex> [--n 64] [--zero-only] [--new-since <older dex>] --json <out>

184's dex of 14:11Z, 277 laws at zero temperature (1,662 pairs, 323 recorded kept, 460 s): `strict` called 123 kept,
122 of them kept on the fleet (99.2%), finding 38%; `shape_level` 183, 178 kept (97.3%), finding 55%; `shape` 256,
189 kept (73.8%). The one the strict rule missed, 55b19e8f84b8 on bcc, emptied on the fleet.

## tools/partial_rows.py

No command: the rows a long run has so far, written when it fails, for the tools that run for hours.

## tools/pattern_scan.py

What the readers do not look for: every drawn axis against every outcome, found on half the campaigns and kept only
where the other half repeats it.

    python3 tools/pattern_scan.py <study bundle> [--md <out>] [--json <out>] [--judge <criterion>]

## tools/pilot_difference.py

A study's bundle against another bundle of the same seeds, or a record written from one, law by law (`docs/OPERATIONS.md`,
"The pilots"): how a replication is read against the study it replicates. No record is committed since 785. Every law
whose last decision, depth or reading moved, by id with both values; a record is a bundle's blind laws, each with its
decision and its readings at every size. A law a deep size's lane held (its last decision `deep_lane_full` or
`lane_resumed` in either run, read from the bundle's `tables/decisions.ndjson.gz`) and a law named before the run are
listed and not judged; since 806 no clock ends a seed, so a seed that ended at its budget in work is judged as any
other. R1 asks
only that every law of the record is in the run: a run of a larger budget holds more, counted, listed in the JSON
(`only_in_the_run_laws`) and read as a wide pilot's (the operator, 2026-11-13 22:06). Exit 1 when a law of the record
is missing, or one moved that none of the three explains.

    python3 tools/pilot_difference.py <bundle> --against <a record, or another bundle of the same seeds> \
        [--declared <law,law>] [--md <out>] [--json <out>]
    python3 tools/pilot_difference.py <bundle> --record <out.json>      # write the bundle's record and stop

## tools/pilot_reading.py

A pilot's predictions read off its bundle (796): each scorer of the study's own campaigns by its kind (a ring, no
edge changed, reshaped the same per node, thinning, irregular), and the criterion's predictions K1 to K5 and K8 on
every law, each with the laws that break it; each study's criterion says which it is read for. The
steady chain is `decisions/steady_chain.block`, the gate's own reading.

    python3 tools/pilot_reading.py <study bundle, unpacked> [--json out.json] [--md out.md]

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
    python3 tools/positive_control.py check <study bundle, or its campaign part> [--criterion <file>]   # a criterion of several campaigns is judged campaign by campaign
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

## tools/probes_baseline.py

Every probe's reading, to the last digit, on a wide set of small graphs, and what moved between two such files (contract
`gsd-probes-baseline-1`, `research/probes_baseline.py`): the seven lattices `measurements/known_answers.py` builds, at
64 to 65,536 nodes, and 320 graphs of 9 to 3,025 nodes drawn by seed, each named for whether it has a dimension (random
and random regular graphs, random recursive trees, preferential attachment and rings with rewired edges, which have
none; random geometric graphs in the plane, diluted squares and lattices of 1, 3 and 4 dimensions, which have one).
Write it before a probe is touched and compare after: a mended probe moves its own numbers and no other's, and the
comparison names every reading lost or gained by kind of graph. It caught three mistakes in 760 to 762 before any test
did. About five minutes on two cores.

    python3 tools/probes_baseline.py write <file> --workers 2
    python3 tools/probes_baseline.py against <before> <after>

## tools/read_bundle.py

The first read of a study bundle (or one campaign's), on one screen.

    python3 tools/read_bundle.py <study bundle, or its folder>
    python3 tools/read_bundle.py <study bundle> --against <an earlier study bundle, or its reading .json>
    python3 tools/read_bundle.py <study bundle> --json <where to save its reading>

## tools/replay_bundle.py

Every decision of a study bundle replayed from the bundle alone (since 798). The bundle's
`tables/decisions.ndjson.gz` holds every row of `engine_decisions` of every campaign in it, its facts, inputs and
context as the decider stored them; each is replayed through `decisions/replay.replay_matches` and compared on its
action, rule, reason, sizes, priority and facts. It prints the counts by campaign and by rule, `same_rules` (whether
the policy fingerprint the decision recorded is this build's), and every decision that differs or has no inputs. A
released hold carries no inputs and is counted apart. Exit 0 when every decision with inputs replays and none lacks
them, 1 otherwise, 2 for a bundle without the table. Report 28's `decision_record` still replays a sample inside the
folder; this replays the whole from what the operator sends.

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

## tools/report_audit.py

Which reports are read, by what, and what they cost.

    python3 tools/report_audit.py                                    # from the code and the snapshot fixture
    python3 tools/report_audit.py --bundle <study bundle> [--json <out>]

## tools/sample_reading.py

What more laws buy: a study's sample read against itself, from its bundle.

    python3 tools/sample_reading.py <study bundle> [--md <out>] [--json <out>]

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
`docs/build_notes/BUILD915_NOTES.md`. About two minutes on 181's bundle.

    python3 tools/schemes_compared.py <bundle or its .tar.zst> [--scheme <name>]... [--json <out>]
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

## tools/seed_edges.py

Each edge of a zone, found on one set of seeds, read against the same zone's edge found on another (935,
`operations/seed_edges.py`, contract `gsd-seed-edges-1`). Both sides are a dex (its zones' `edges` at the size) or a
study's bundle (its `focus.json` zones' search edges); zones are matched by their centre law, edges by term and side.
An edge found again in the same bracket, or with a gap of at most one step (the wider bracket's width) between the
two, is **the law's**; one found further, or not found again on a zone searched again, is **the seeds'**; one found
only on the new seeds, or on a zone not yet searched again, is said and not judged.

    python3 tools/seed_edges.py <recorded dex or bundle> <dex or bundle searched again> [--n 4096] [--json <out>]

184's dex of 08:09Z against 184's bundle of 08:21Z (the same seeds 0 to 2): 4 of 20 edges the law's, 11 moved further,
5 not found again. Those 20 were recorded by the scheme before 916 and searched again under 916: the scheme moves an
edge as a seed would, so a comparison of seeds is made within one scheme and one build (study 186 against 185).

## tools/study_compare.py

Study 186 read against study 185 (952, `research/study_compare.py`, contract `gsd-study-compare-6` since 959;
criterion `graph_scale_dynamics/resources/readings/study_186_criterion_3.json`, P1 to P5, which supersedes the first
two). By default 186's own runs against every run dex 185 holds under the same execution (`--study 186`;
`--was-study 185` for 185's own alone). A run the new dex folded into an earlier row as the same (its `again` list) is
the study's own (955). P1: every chain both hold under the same execution (law, N, seed, start and the run, recorded or
rebuilt from the study's design, a longer chain with the ceiling and budget its folder gave it since 959) to the bit,
and apart from it the runs the same under an execution recorded otherwise, apart under one, or run here alone. P2:
each start's numbers at 4,096 to `--digits` (12) significant digits, and each rung reading against one read from the
very same chains (law, N, seed, start, length and digest; the folder a reading was taken in is not a reading); each
start apart is given the first cause it has (958's rule: read here on shorter chains than the record, the old dex's
number one seed's, the old dex holding the law from another study's run, otherwise), and since 959 the reading
behind it (`provenance`, from the new bundle's rows): the old number read here too on the chains it was read from
(a campaign's `tables/rung_readings` gives it to every stored digit), read on fewer of the very same seeds (the mean
and error of some of a campaign's seeds in `tables/readings` and `tables/chains` give it), or read on chains not run
here, each law named (`laws_by_reading`), the verdict staying the criterion's. P3: every word at 4,096, the words at
16,384 and the class of scheme 916 where both read those sizes, against `study_185_record.json`, each law apart with
the chain lengths read here and in the record and, since 959, the reading behind its numbers. P4: each decision
sequence of 186 against 185's own facts replayed on this build's rules; one 185 kept no inputs for is read as
recorded, one whose 185 seed ran past its budget is said as decided under 942's price, which the criterion lets
differ (957), and since 959 one that is the first of 185's and ends on `run_next` is still deciding, its next
decision not made when the bundle was taken. P5: each zone the new bundle's focus mapped against the old study's
zone of its centre, 185's own focus first and dex 185's after, else of its very class and term set; a second zone
of a class and term set the old study mapped once is said apart with the old study's try at its centre
(`focus_tries`); its edges within a step (`operations/seed_edges.py`) against the zone of the same centre alone.
With no bundle's focus, every zone both dexes hold. Without `--was-dex` the new dex's runs of every other study are
the record and P2's numbers are said not read; without `--was`, P4. On 186's last bundle (2026-12-05 00:47Z) and dex
(00:16Z) against 185's bundle and the dex 185 186 read in (959's notes): P1 37,332 of 37,332; P2 2,371 of 2,520,
the 149 apart 63 read here too, 71 on fewer seeds, 15 on chains not run here; P3 307 of 315; P4 6,006 of 6,018, 10
still deciding, 2 under 942's price, 0 apart; P5 18 of 19, the 19th a second zone, 73 of 73 edges within a step;
68 s. On 185 against itself (952's notes): P1, P2, P3 and P5 whole; 62 of 185's 17,127 decision sequences are given
otherwise by its own facts on these rules (61 `stop` where 185 ran on, 942's price; one with no inputs).

    python3 tools/study_compare.py <186's bundle> --dex <186's dex> [--was <185's bundle>] [--was-dex <dex 185>]
        [--study 186] [--was-study <study>] [--digits 12] [--json <out>]

## tools/proof_rehearsal.py

952's rehearsals of the proof run (`research/proof_rehearsal.py`, contract `gsd-proof-rehearsal-1`): laws of dex 185
taken by rule, one class of scheme 916 at a time (the laws with no class after them), run again from the dex alone
(the executions rebuilt from each study's design, `operations/zone_bench.py`) on seeds 0 to 2 at 64, 256 and 1,024
and seed 0 at 4,096; each chain against its record to the bit, each rung read by the analyser's own analysis and
rung summary against the dex's reading, to the last digit or to `--digits`; a seed run twice under two executions is
two runs, each against its own chains (`zone_bench.spec_of` since 952), and `--again <its --json>` runs again only
those of an earlier rehearsal; `--law <id>` (repeatable, an id or its first characters) runs those laws in place
of the rule's choice and says which it cannot run from the dex (958; for 186's laws read on shorter chains).
`--longer` (959) runs at 4,096 the law's longest recorded run on every seed it ran (`longest_runs`), reads its rung
with the conditions reader and holds its starts' numbers against the dex's and its words against the record's
(`top_read`, the JSON's `top`). On 959's two laws whose dex 185 number is the record's 128-sweep chain: S183-C5-G67
12 of 12 runs to the bit, at 4,096 its numbers the dex's and its words the record's; S186-Z17-G0 cut at its budget
at 4,096, its record's first chunk 1.06 to 1.13 times its budget, which 943 made a ceiling (959's notes).
Rehearsal 1 (criterion `proof_rehearsal_criterion_1.json`, 20 laws of any study) and
rehearsal 2 (`proof_rehearsal_criterion_2.json`, `--study 185 --digits 12`, every law whose runs 185 made itself);
`--write` writes the judged reading `--name` into the tree's readings.

    python3 tools/proof_rehearsal.py <dex 185> [--laws 20 | --law <id> ...] [--longer] [--study 185] [--digits 12] [--engine rust]
        [--again <an earlier --json>] [--criterion <name>] [--name <judged name>] [--json <out>] [--write]

## tools/study_baseline.py

A study's bundle read law by law into one baseline (784): each law's campaign, kind, terms, last decision, largest
size, core-hours by size, lattice fates and score on this tree's rule, with the study's totals by size and by end.
Nothing is committed from it since 799; a law's end is the folder's last word on it (the bundle's `tables/laws.ndjson.gz`), and its title names the bundle's own study.

    python3 tools/study_baseline.py <study bundle folder> --out <path without .json>

## tools/study_172_reading.py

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

## tools/study_explorer.py

A study bundle's front page, explorer, gate trees and advice, written for a bundle made without them.

    python3 tools/study_explorer.py <study bundle> [--out-dir <dir>] [--out explorer.html] [--calibration <table or bundle>]

## tools/study_twice.py

Stable's second half, run right before study A (made at 838, contract `gsd-study-twice-1`): a short study run twice,
in two folders, and the two bundles compared. Each run is a folder inside the tree (`.study_twice_<a|b>_<id>`, as
`main.py` keeps a folder in its tree) on a schema of its own in the tree's PostgreSQL: `init`, `benchmark`, study 172's
design cut short (`--laws`, 4; `--sizes`, 64, 256 and 1,024; `--seeds`, 3; its search seed, gates and starts as
committed) started as `run --study` starts a design, the fleet run until every campaign is done for two polls in a row
and then stopped (SIGTERM, since a study's campaigns never complete), each campaign's report cycle and the study bundle
made as the Reports button makes them. The bundles are compared member by member, a campaign's part by its campaign:
every table row and every JSON document, with what is the host's own left out (when a thing happened, how long it
took, the memory it held, which process, core or folder did it, the database's row ids and revisions, the queue's
depth, the host's reports 14 and 25: `HOST_FIELDS`, `HOST_KEY`, `HOST_MEMBERS`), a table's host columns with them and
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

## tools/test_suite.py

The test lanes with consistent resource bounds; `tools/gate.py` and the release call it.

    python3 tools/test_suite.py --lane all --require-postgres --shards auto
    python3 tools/test_suite.py --lane fast --require-postgres [--changed-since <rev>]
    python3 tools/test_suite.py --lane capacity        # the dashboard against its target, alone (1039, 3 minutes)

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

## tools/trial_campaign_manager.py

Whether the Campaigns page does what it says, against a real database.

    python3 tools/trial_campaign_manager.py           # twenty-two steps, about a minute
    python3 tools/trial_campaign_manager.py --json
    python3 tools/trial_campaign_manager.py --keep    # leave the trial campaigns behind

## tools/two_runs.py

Two runs of one design compared, the second against the first (842, contract `gsd-two-runs-1`: 173 run again on
the same seed with 32 workers, to test the replay and what SMT gains). The same: the laws, rungs, draws and chains tables row by row with what is the host's own left out
(`tools/study_twice.normal`), every law's decisions in order with the deep lane's holds and releases and what records
when a decision was made (the lane, what the law learned from and waited for) left out and counted apart, and report
28's seeds without their timing (a seed's die is timing); a recording gate's share of 1 is no share; each difference by
law id, and apart the laws whose readings differ by less than one part in 10^8 (the order of a sum, 843). The speed:
each run's wall time from its campaign's creation to its last decision; the seed-hours of the seeds compared (every
evolve and probe second); the slots busy from each bundle's occupancy series (its last samples, simulations and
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
