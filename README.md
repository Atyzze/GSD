# Graph Scale Dynamics

A blind survey of graph-ensemble laws. Every law is drawn from a declared grid and runs a base block of 64, 256, 1024
and 4096 nodes unless a named rule stops it; above that one decision engine buys deeper rungs, one at a time, for laws
whose readings settle, to 1,048,576 (and above, no real limit beyond your physical system memory available); four dimension probes (d_s, d_V, d_B, d_w) report whether a law's geometry
settles as N grows. Each stop lets a share of the laws it would stop run one rung past it (its let-through), so its
cost is measured (`docs/DECISIONS.md`).

Live on-going research: [snekpas.nl/research](https://snekpas.nl/research/)

demo show case pictures

<img width="2549" height="1440" alt="Screenshot_20261129_151232" src="https://github.com/user-attachments/assets/54201a33-1bc9-4759-bd70-4f0d17a12030" />

<img width="1708" height="684" alt="image" src="https://github.com/user-attachments/assets/3a25b663-c83a-4b64-b230-301713242421" />

<img width="2554" height="1435" alt="Screenshot_20261129_150132" src="https://github.com/user-attachments/assets/47bf5ad2-7c6e-4185-bce7-a007d671bb6a" />

<img width="1609" height="1132" alt="image" src="https://github.com/user-attachments/assets/f41ce259-2480-4997-b557-d4d6ca8d65ad" />

<img width="2531" height="1419" alt="Screenshot_20261129_151014" src="https://github.com/user-attachments/assets/de460c94-a8ee-45bb-be36-ac8d3fd052ce" />

<img width="2548" height="1428" alt="Screenshot_20261129_150659" src="https://github.com/user-attachments/assets/ef17fdd4-36ae-4b3e-91a0-691b0a93c6ca" />

## Read these first

Held under about 30,000 tokens by `tests/unit/test_the_read_first_set_is_small.py`.

    docs/WHERE_WE_ARE.md         the whole project on one page, in plain words (the operator's page)
    docs/agent/HANDOFF.md        what is true right now, and where everything else lives
    docs/agent/NEXT_BUILD.md     the next build: what it is, what blocks it, how to make and release it
    docs/agent/WORKING_WITH_THE_OPERATOR.md   how the operator sends, decides and wants answers
    docs/agent/ENVIRONMENT.md    section 10 only: the cold start in order
    docs/build_notes/            the newest build's notes

Then as needed:

    docs/paper/GSD_PAPER.md      the paper, a working draft for a reader new to the project: what was built, what the
                                 two baseline bundles show, what it cannot do yet, and what it asks of readers
    docs/agent/OVERHAUL.md       the overhaul of 945 to 953: what a class is for, the design, each build's acceptance
    docs/agent/past/             finished plans, study readings, the older handover and roadmap, as made: never needed first
    docs/agent/ZONE_MAP.md       the zone map's protocol: zones, their behaviour, how one is mapped (read first until 958)
    docs/ROADMAP.md              questions for the operator, planned builds, constraints, open questions, cadence
    docs/RESEARCH_METHOD.md      the question, the design, what the data settled, each number with its source
    docs/readings/README.md      every reading in the tree and what it is
    docs/OPERATIONS.md           campaign recipes, and how to read what the operator sends
    docs/DECISIONS.md            how the decision engine decides which laws get compute
    docs/ARCHITECTURE.md         the loop, the score, the fingerprints, the reports; where the tree has no room
    docs/TOOLS.md                what each tool in tools/ and main.py is for and how it is run
    docs/LESSONS.md              the rules learned by shipping their opposite; where defects cluster
    docs/HISTORY.md              the programme's aim, its eras, and the operator's standing decisions
    docs/build_notes/            the notes since the last consolidation and of the ten builds before it
    docs/agent/TARGET_ENVIRONMENT.md   the research host and the agent sandbox

**Only the code is real.** When you fix something a document describes, fix the description in the same pass, and
prefer deleting a sentence to qualifying it; a consolidation comes when one is needed
(`docs/ROADMAP.md`, "Build cadence").

## Bring up the host first

In an agent sandbox, bring the host up **before** concluding that any lane cannot run here: as root, from the tree,
the script does `docs/agent/ENVIRONMENT.md`, section 10, skipping each step already done.

    setsid nohup ./tools/prepare_environment.sh > /home/claude/prepare.log 2>&1 < /dev/null &
    ./tools/prepare_environment.sh --check    # each step's state; writes nothing

The research host's is `./tools/setup_host.sh` (`docs/agent/TARGET_ENVIRONMENT.md`).

## Running it

    uv run python main.py init
    uv run python main.py run          # fleet, database and dashboard on :8765
    uv run python main.py serve        # dashboard and reports, no fleet
    uv run python main.py pause / resume
    uv run python main.py campaign list | start | close | delete | archive | provenance | use | reopen
    uv run python tools/probe_calibration.py --whole   # the calibration table measured whole, collected; then it stops

`run` brings up the folder-local PostgreSQL over a Unix socket, verifies the calibration table, creates the study on
an empty database (`--study <id>` for one whose design the tree holds), repairs what a dead fleet left and starts the
fleet; Ctrl-C stops it cleanly and the same command resumes durable work. A campaign created under another policy
contract is refused, never adapted. The rest is `docs/OPERATIONS.md` ("Starting from an empty folder", "What every
start gives back").

## Verifying a tree before you change it

In a sandbox each command runs as the user through the prefix file (`docs/agent/ENVIRONMENT.md`, section 10), `su
claude -s /bin/bash -c ". /home/claude/prefix.sh && <command>"`; on the research host each `python3` is `uv run
python`. In the order they usually fail:

    python3 -m pytest tests/unit tests/contract -q     # expect 0 failures
    python3 tools/science_freeze.py                    # expect 0 drifted
    python3 tools/adopt_calibration.py --sample 1      # expect every sampled cell reproduced
    node tests/ui/dashboard_smoke.js graph_scale_dynamics/resources/ui
    python3 tools/baseline.py                          # the science is where it was
    python3 tools/test_suite.py --lane all --require-postgres    # what the release runs

The unit lane runs the Rust engine (`tools/build_engine.sh` rebuilds it) against no database; the PostgreSQL lane
finds what it cannot.

## Releasing

Only `tools/package_release.py` makes an archive, and every archive that leaves this machine bumps the build number
(`docs/agent/NEXT_BUILD.md`, "How to make a build"; the archive's contract, `docs/agent/ENVIRONMENT.md`, section 9).
`tools/apply_build.py`, which the operator keeps on the research host, refuses an archive made any other way.

## Four things that will cost you a campaign

**The clean start is three paths, together**: `instance/` (the cluster), `var/` and `.env.postgres` (the only copy of
its password), removed by `uv run python main.py reset` or, with the database stopped, `rm -rf instance/ var/
.env.postgres`. Deleting the credentials alone locks the folder out of its own database, and the obvious next move
destroys a live campaign; `uv run python tools/postgres_instance.py reset-credentials` recovers it, keeping the data.

**The probe calibration table is host state.** `calibration/probe_calibration.json` is gitignored; a folder without
one adopts `calibration/seed_table.json` after verifying every cell (`docs/OPERATIONS.md`, "The calibration table").
If a startup begins recalibrating, read its line (the candidate it examined and why it was not used) before stopping
it.

**The science fingerprint is not the survey.** `measurements/estimators.py` and its closure are frozen: a change to
their program forces a recalibration and stops the fleet (`docs/ARCHITECTURE.md`, "Fingerprints"). `tools/baseline.py`
says whether you moved it; the lane runs its freeze and calibration checks
(`tests/scientific/test_instrument_reads_known_objects.py`), not its estimator and cost checks.

**`schema.sql` has no in-place upgrade**: it is checksummed whole, so an edit strands every live database
(`docs/OPERATIONS.md`, "Resetting onto a new schema").

## Layout

    graph_scale_dynamics/engine/         the Metropolis engine (Rust in engine_rs/)
    graph_scale_dynamics/measurements/   the four probes; estimators.py is the fingerprint
    graph_scale_dynamics/scheduling/     spec validation, limits, admission, continuation
    graph_scale_dynamics/services/       proposer, controller, executor, worker, analyzer, maintenance, reporter,
                                         api, web, telemetry
    graph_scale_dynamics/operations/     the study, campaign control, the RAM scratch
    graph_scale_dynamics/reporting/      the study bundle and the study reading
    graph_scale_dynamics/decisions/      the decision engine, the evidence it reads, the decider
    graph_scale_dynamics/observability/  the readings the dashboard panels are views of
    graph_scale_dynamics/research/       the numbered reports, the stability score, the atlas
    calibration/                         probe windows, the seed table, the cost baseline
    tools/                               bring-up, release, audits, benchmarks

A render function of `resources/ui/app.js` (one long IIFE) needs a case in `tests/ui/dashboard_smoke.js` that executes
it with real rows and asserts what is drawn, including that an element survives a poll (`docs/LESSONS.md`, "Where
defects cluster").
