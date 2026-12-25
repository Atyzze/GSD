# Operating GSD

Recipes: what to type, what to expect, what goes wrong. How the loop works is `docs/ARCHITECTURE.md`; every tool's
commands are in `docs/TOOLS.md`. Commands are for the operator's fish shell (`docs/agent/TARGET_ENVIRONMENT.md`).

## Starting from an empty folder

`main.py run` brings up the folder's PostgreSQL, builds the Rust engine, adopts the archive's calibration seed ("The
calibration table") and creates the study. Check the host first:

    ./tools/setup_host.sh --verify       # checks only: the Rust toolchain, maturin, PostgreSQL, the engine
    uv run python main.py run

If Rust cannot build the engine, `uv run` fails ("The worker count and the Rust toolchain"). In the first hour laws
are proposed, started and decided within minutes, with no `DECISIONS_BEHIND` on the System page.

**The default study** (no `--study`): four campaigns of 10,000 laws, 1 and 2 at zero temperature, 3 and 4 finite, the
odd ones capped at mean degree 16 and the even at 32 (a folder made before 1001 also holds the standing controls); when all four read
**done**, make the study bundle and send it. A first start that stopped part-way is finished by the next `run` on the
same build; `run` adds no study to a folder that already has a campaign.

**A designed study**: `--study <id>` at a new folder's first start makes the campaigns of its committed design
(`docs/ARCHITECTURE.md`, "Campaigns, the search, and the fleet") and the controls; any other `--study`, or one with
`--spec`, is refused. Start it with every other fleet on the host stopped (two fleets on one host halve each one's
speed). The folders that run: `docs/agent/HANDOFF.md`, "Where things stand".

**Your own campaign**, in a new folder:

    cp graph_scale_dynamics/resources/configs/campaign_engine_survey.json my_campaign.json   # edit terms, cap, temperature
    uv run python main.py run --spec my_campaign.json

## The pilots

Runs on the host beside the builds (the operator, 2026-11-13; `docs/ROADMAP.md`, "The pilots beside the builds"): they
check a build and feed the next ones, and no law of one is a finding or reaches the paper. A build's notes say in
their first line whether it may be started for one. Each run takes a folder that has never run a study
(`/data/projects/GSD/pilots/<build>/main`), which stays on the build that started it; stop any other fleet first.

    ./tools/setup_host.sh --verify
    uv run python main.py run --study <id>       # a design the tree holds; how each past study was started: docs/agent/past/STUDIES_STARTED.md

**When it is done** every batch reads **done**: press **make the log** on the System page and send
`study_<id>_<utc>.zip`; it carries the supervisor's log (`evidence/supervisor_tail.log`, its last 2,000 lines). If it has not ended when you want the host back, stop it and
make the bundle anyway. Delete the folder once the build that read it is delivered.

**More laws in a folder whose batches are done**: on the Campaigns page, in the column "laws · graphs", each batch's
box takes a larger number and the batch opens again; the laws it holds stay as they are, since a law is drawn from its
batch's seed and its index.

**How its bundle is read**, by the build it reaches, against its criterion
(`graph_scale_dynamics/resources/readings/study_<id>_criterion.json`) and the study before it, each item on every law:

    python3 tools/read_bundle.py <bundle>                                             # its campaigns, hours, tables
    python3 tools/replay_bundle.py <bundle> --json <scratch>/replay.json              # every decision replayed
    python3 tools/fleet_reading.py <bundle> --md <scratch>/fleet.md --json <the same>.json      # cost, memory, hours
    python3 tools/gate_variants.py <bundle> --json <scratch>/variants.json           # the gates on 1 and 4 sizes, one die (838)
    python3 tools/design_on_a_bundle.py <bundle> --design <next study> --json <scratch>/design.json   # the next design on it (841)
    python3 tools/two_runs.py <first> <second> --json <scratch>/two_runs.json        # a rerun against its first run (842)

**A replication** (the operator, 2026-11-15 14:07: study A, then the same again) is a second folder of the same design, read
against the first by `tools/two_runs.py`: every law's readings and decisions, each difference by the law's id. Its reading goes
into that build's notes.

## The Campaigns page

**What each campaign is for** (954): its part under its id. A study made fresh has its blind campaigns first (*blind
draw, k of n*), then the focus's two (*zone laws*, N; *focus law's seeds*, S; to 966 a third, the depth seeker's,
which took no law), then *the dex read in* (and in a folder made before 1001 *hand-fed laws of known answer*, the standing controls) and, once a law is pushed, *the N-push*; a zone search adds *zone steps and edges*
and *zone verify*. A campaign that holds no law and runs nothing is dimmed and says why on its *empty*: in a study
whose focus takes zones only, S and D stay empty, and N gets a law only when a zone's search moves its central law
off the zone's centre.

**Pause and resume**: running chains save at their next tick (`pausing`, then **saving done**); nothing queued is
cancelled.

    uv run python main.py campaign pause <id>
    uv run python main.py campaign resume <id>

A share (`workers`) is a floor, not a fence: blank is an equal part, zero a pause, and only a declared share takes a
running job back. Raising a law budget reopens a campaign that read **done**. Both change at any time; a term set
never. **Stopping the fleet** (under the table) fences every lease at once; rungs in flight start again.
**Auto extend** (under the table, 829, acting from 830; off unless ticked; the operator, 2026-11-20 13:36): once every
campaign with a law budget reads **done** (its budget reached, nothing in flight), each gets 50 more laws and the
fleet runs on, again each time, until it is unticked or the fleet is stopped, so a study that ends at 4am does not
idle until morning. A study's fleet never ends by itself (its batches are continuous campaigns): unticked, a finished
study's fleet waits, as before. The new laws are drawn as the first were,
from each campaign's own seed; the line beside it says when it last extended and how many campaigns. It acts only in
a running fleet that is not stopped (`stop the fleet` holds it).
**`WORK_SUPPLY_STARVED`** (System) names each campaign giving no work and why: a status for your own choices (paused,
at budget, surveyed, holding at a gate), a warning for an active campaign with nothing queued or held.

### Who may control the fleet: the admin link

A start writes the admin link, `http://127.0.0.1:<port>/#admin=<token>`, to `var/run/dashboard-admin` (private to the
folder's user; from another machine, use the host's address). Every write needs it, pause and resume included; the web
process refuses a write from any other page (403). The token is never sent in a URL, and no command line carries it
(the browser a start opens reads `var/run/dashboard-open.html`). The dashboard stays reachable from outside (the
operator shows it at snekpas.nl/research, over HTTPS only). A request without the admin token gets a 500 as
"internal server error" with its request id, the exception's text going to the API's log under that id, and any other
5xx without its `detail`; the admin link sees them whole. Since 748 the token decides this, not the address: a proxy
on this machine that names no client made every viewer look local (734 had decided by the address). Reads write
nothing: `GET /api/runtime-imports` reads the API's import set live, and the admin's `POST /api/runtime-imports`
stores it. The services' console
(`/api/supervisor-log`, every service's output) needs the token too, and a page opened without it shows each fault's
summary (where, when, how often, its first line) but no traceback and no worker's stderr; the admin link shows them
whole (742). Reports and bundles download two at a time over 4 MiB, a third told to come back in four seconds. Videos are not among them: they go out in parts of 2 MB (`infrastructure/film_parts.py`, 1155); a phone's small ones in parts of 256 kB (`operations/small_videos.py`).

**The browser keeps the admin token** (985). Open the admin link once: the page asks the run whether the token is
its own (`GET /api/access`), and once it is accepted the browser keeps it (its local storage, under `gsd-admin`) and
the page takes it out of the address. Every page and every new tab of that browser is admin from then on, with no
token in any address or link; **sign out**, beside the badge on the top bar, forgets it, and the browser's other tabs
follow at once. A page offers a token on one request and sends it with the others only after the run has accepted
it. A browser that keeps nothing (storage switched off) carries the token in its links' fragment as before 985.

**Every start makes a new link** (853). A stopped fleet's link stops working the moment the next start writes its own,
however the fleet was stopped (one Ctrl-C, two, or a kill: `tests/integration/test_a_restart_makes_a_new_admin_link.py`
runs all three on a real fleet). A browser that kept an earlier run's token offers it once, is refused, forgets it and
says so; the top bar says who a page is: **admin** with this run's link, **admin, this tab** by the passphrase,
**admin link from an earlier run** or **passphrase not taken** when what it offered was refused, nothing for a viewer
(`GET /api/access`, which also counts the refused writes). Without this run's link the page greys its write controls
(the worker count, pause, a campaign's actions, shares and budgets, the early gate, a study's delete, a new campaign's
start and, since 985, the law page's push and seeds), and a refused write's note says the link is not this run's. The
services' console (System) says each accepted admin write and, at most once a minute, how many were refused and with
which kind of link, never a token (`services/api/admin_link.py`).

**A passphrase that outlives a start** (942, the operator's 2026-12-03 11:27; one file for every study since 985). The
first line of the file `.admin-passphrase`, four characters or more, is taken as this run's token too: by every
start, and read again when the file changes, with no restart. The run looks in its own folder, then in each folder
above it, and the nearest file decides: one file above the studies' folders serves every study, a folder's own file
comes first, and an empty one turns the passphrase off for that folder alone. A file above is taken only when the
user the fleet runs as owns it, so a shared folder cannot hand the fleet to whoever can write there; a folder's own
file is taken as before. `GSD_DASHBOARD_ADMIN_PASSPHRASE_FILE` names one file instead, and then no other is read. It
is ignored by git and never put in an archive, as `.env.postgres` is, so a build neither ships nor deletes it, and no
doc or test names it; take the file away to stop it. **System, "Who may change the fleet"**, tells an admin whether a
passphrase is in force and from which file, never its text, and how many wrong tokens this run has answered. Add
`#snek=<passphrase>` after any page's address, on the host or at the public address (since 1103: the part after `#` never leaves the
browser): the page takes it out of the address at once and, once the run has accepted it, keeps it for that tab only (its session
storage), until the tab is closed or signed out; a new tab is a viewer. `?snek=<passphrase>` is still taken, for links made before,
but that first request carries it in its address to the web process and to any proxy before it, whose logs may keep it.

**A wrong token waits** (985). A token that is neither this run's link nor the passphrase is answered after one
second, and only one waits at a time: while it does, nothing but this run's admin link is judged, and any other token
is told to try again, which a page does by itself after a second and a half. So guesses come one a second from
everywhere together, however many connections make them, and at most one of the API's threads ever sleeps on one.
The cost, said plainly: while someone keeps guessing, a passphrase login is mostly told to try again; the admin link
is never held up. No address is kept and nobody is locked out. A second a guess still leaves a short passphrase
within reach of a patient guesser (four lowercase letters fall in under six days), so a long line is what keeps it.

### One more seed of one start

On a law's page the **+** under a start runs one more seed of that start and nothing else (1123): one job, first in the queue, in the
push's campaign. Its time and memory are that start's own, measured where it ran and priced from its trend where it did not. A start goes
up to one size past the deepest it ran itself. The seeds column is the sum over the starts, and each run under way or waiting is a bar of its
own under its start, with its clock. The box beside a start in the chains' key hides its lines in the plots; the page remembers it.

### Starting a campaign

**new campaign** starts from *the shipped defaults*, which draw every axis uniformly over its whole range, or from a
campaign of the folder (its parent); to study a region, declare it. A sign `−` is a reward (the energy is minimised).
Over `0.01` to `100` a log draw puts about half its laws below 1.0, a linear one under 5%. The preview refuses a
selection that cannot draw a law and names identities (`degree_anchor` and `wedge_count` are both
`degree_square_sum + edge_count`). In a spec file:

    "search_policy": {"grid": {
      "betas": [100.0],
      "term_counts": [2],
      "magnitudes": {"min": 0.01, "max": 2.0, "spacing": "log"},
      "per_term": {
        "edge_count":        {"magnitudes": [1.0], "signs": [-1], "scales": ["one"]},
        "degree_square_sum": {"magnitudes": {"min": 0.015, "max": 0.2}, "signs": [1]}
      }}}

`per_term` overrides whole keys (`magnitudes`, `signs`, `scales`, `power_exponents`, `anchor_k`); law-wide keys are
`betas`, `term_counts`, `localities` and `swap_shares` (lists in [0, 1) or ranges, linear unless declared),
`local_moves` (`toggle`, the one local move since 774) and `zero_temperature` (`false`, `true`).

**`surveyed`**: the campaign has proposed every law its all-lists grid can write and goes on measuring them (one that
draws any value from a range never is). Widen with a clone: a **range**, more scales, a term with a parameter, or
another term.

**The founder** (the operator's first `engine.py`): terms `edge` and `Σd²`, two per law; edge **values** `1`, sign
`−`, scale `one`; `Σd²` **range** `0.015` to `0.2` `log`, sign `+`, scale `one`; beta a `log` **range**, temperature
**finite** (add **zero** for T = 0); locality **values** `0.99`, local move **toggle**; swap share **values** `0`. At
low temperature mean degree locks to the whole number nearest `1/(4c)`, roughly 17 down to 1 over the range.

**Holding mean degree still as N grows, at finite temperature.** `β·c·(4<d> + 2) = ln(N/<d>)`, so `<d>` climbs (4.80
to 6.94 from N = 256 to 2048); an `edge_count` with a **positive** coefficient on `log_N` (0.46 to 0.49) holds it. A
*negative* `Σd²` without a positive degree fourth sum on the same scale is refused as `unbounded_below`.

**Cautions.** With only edge and degree terms at zero temperature a swap never raises the energy: such a law rewires
on at no cost while the certificate, reading only the energy, calls it at rest. Near 0.99 locality or swap share, laws
often run out of their budget. `degree_square_sum` alone lacks the edge term, so its laws die `empty` and `too_dense`
in similar numbers; the negative two-star ERGM is `degree_anchor` (`Σd² − 4k·E`).

### Deleting a campaign

Pause it, press **delete** in its state cell, type its id; refused while running or saving, or while a clone exists.
Blobs stay until a garbage collection on a paused, drained fleet, which keeps every chain record an archived run
names: `uv run python main.py artifacts gc` lists, `uv run python main.py artifacts gc --apply --confirm GC` removes.
The command line also deletes a running campaign (typed id or `--yes`; `--cascade` for clones):

    uv run python main.py campaign delete <id>

## Adding a campaign to a folder that already has some

A new study goes in a new folder. To add one campaign here (no law budget until set; a running fleet picks it up next
tick):

    uv run python main.py benchmark        # campaign start refuses without it
    uv run python main.py campaign start --spec <spec file> --reason "<why>"
    uv run python main.py campaign use <printed id>

Keep custom specs in `var/specs/`: a json under `graph_scale_dynamics/` fences a running fleet with exit 75.

## The campaign's declared boundaries

`spec.limits` (the mean-degree window, the connectivity floor) and `spec.engine.policy` (base block, budgets in work,
audit fraction) are frozen at creation (what each stops: `docs/DECISIONS.md`). They define the population: raising the
cap makes clamped laws dearer, not more numerous. The hashes and lifecycle events are printed (and written under
`var/reports/`) by

    uv run python main.py campaign provenance <id>

## The study, as it ran, and its export

The System page's first box says how the folder ran and nothing of what it found, which is the Dex's: the core hours in
runs, in probe readings and given up, by size; why runs were given up and what stands failed; the runs that ended in each of
the last 24 hours (`observability/study_operations.py`). The **log** is one archive (`log_<study>_<time>.zip`; `study_...` before 1140) of every row the folder
holds, in its `export/` (its contents: `docs/ARCHITECTURE.md`, "The study bundle"). From 1147 the folder keeps one by itself, made again about every hour while runs end, each in
the place of the one before; **make the log now** makes one more, which stays until it is deleted. The button needs an admin tab: open the admin link, or sign in with the passphrase.
The fleet runs on: the export is a program of its own at the lowest priority, reading one moment of the database. The page
says its step of six and about how long it still takes, from how long the last one took; each log's row keeps its own time; **stop** ends it and makes nothing; an export that fails says why there, with its log in
`var/log/study_export.log`. Each archive is a row to download or delete, the same file as in `export/`. To read one:

    uv run python tools/read_bundle.py export/log_<study>_<time>.zip

`uv run python
tools/gates_map.py` redraws `docs/diagrams/gates_and_streams.svg` from the code; a test fails until it is current.

## Reading what the operator sends

**In this order**, in whichever build they reach: a study's bundles (each batch against its criterion once its ladder
empties), then any rerun of the papers ("The replication programme").
Unpack each in its own folder (while a lane runs in the tree, readers write to a scratch folder, copied into
`docs/readings/` after). Commit each reading as the tool wrote it, named in `docs/readings/README.md` and pinned by its
hash in `tests/fixtures/committed_readings.json`; the numbers an answer states are pinned by a test. Until a study's
ladder is empty its predictions are reported, never judged. A study on 784's rule is read with its own
`gates_ledger.json`; no ledger is committed from it. Answer in one plain sentence first.

### Reading a study's bundles

For a study on any list of starts; a pilot's bundle is read by "The pilots", above. No reader here judges a study's
predictions until study A's trial has its own.

1. **The readers**: the study's own first (`tools/study_<id>_reading.py`), then the list in `docs/agent/NEXT_BUILD.md`,
   "Reading a study's bundle". **Say first**, in one sentence, what grew, what held and what the map predicts, as equals
   (the operator, 2026-10-13: "we want to equally map what laws/conditions sustain existing geometry"): whether a start
   without a shape reached one that held, every chain one piece; how many laws hold a lattice they were given; how the
   predictions stand.
2. **The halves** (`tools/fleet_reading.py`): extension's share of simulation time (a half short of its share is a
   defect), what was given up and why, and what stands failed.
3. **The replays**: every decision of the bundle, from the inputs it carries (`tools/replay_bundle.py`, since 798). A
   decision that does not replay as made is a defect, and so is one with no inputs that is not a released hold.
4. **The controls** ("The controls"), and every gate's let-through (`gates_ledger.json`).
5. **Commit and pin**: a number a standing document states from a reading is held by a claim in
   `research/document_claims.py` (`tests/unit/test_the_documents_claims.py`), and those are the instrument's (the
   operator, 2026-11-15 14:07). A
   study's numbers are read from its own bundle in the conversation that reads it. What the known answers did not
   cover gets its own criterion, committed before it is read; a rule changes only by the operator's word, its cost
   stated first.

## The gate's two lanes, on any host

Either lane is one command on the host (the operator, 2026-11-01 01:10: "simply be a script that can be ran
locally"), in a folder unpacked from the archive, never a study's (it refuses a folder whose fleet or `serve` runs):

    uv run python tools/gate.py fast    # the tests that touch what changed since this folder's build, and the
                                        # release's own checks; refused for a frozen source, the schema or the engine
    uv run python tools/gate.py full    # every test, the PostgreSQL lane beside the rest over the CPUs

The fast lane reads a change against `tests/fixtures/build_files.json`, so it needs no git (`--since <rev>` reads git
instead). `--allow-skips` reports, rather than fails, the browser checks a host without node and Chromium cannot run.
The release runs the same lanes (`tools/package_release.py`, `--fast` for the fast one, never two releases in a row).

## Resetting onto a new schema

A build that changes `graph_scale_dynamics/resources/schema/schema.sql` refuses older databases. Make the study bundle
and download it, stop the fleet, unpack the new build into a **new folder** and `uv run python main.py run` there (the
old folder stays readable with its own build), then bring the anchors over:

    uv run python tools/import_anchors.py <the old folder>

To reuse the folder instead: stop the fleet, `uv run python main.py reset` (type `reset study <id>`; it removes
`instance/`, `var/` and `.env.postgres` and stops the scratch holder), unpack over it and `run`; the fleet restarts at
two slots. A backup: `uv run python main.py pause`, wait for the leases to drain, then `uv run python main.py backup
--output <dir>` (the database, the blobs, and the study's record, the controls made and the carried ledgers from
`var/`); `uv run python main.py restore <dir>` puts one back (`--force` over a folder that holds state). Reset and
restore refuse while the folder's fleet or `serve` runs.

## The controls, and hand feeding

**Hand feeding** (1001; the operator, 2026-12-07: "want to hand feed it a 'control'? then just add it to the dex and
it'll automatically pick it up"; 14:13: "our dex becomes the control on the first successfull completion"). No new
folder is given a campaign of the standing controls; a folder that holds one (189's) keeps it as it is, its laws called
*hand fed* on the pages. A law is hand fed by putting it in the study's import folder, beside where a dex goes: a
`.json` file holding a list of laws (`[spec, ...]`, or `{"laws": [spec or {"spec": spec}, ...]}`), or a dex. The
controller's dex pass, on its next pass, reads it in by the dex's own door (`operations/hand_fed.py`, `dex.files`,
`study_seed.seed`), into the study's campaign of what is read in, every law run here from the first size as a law of a
dex with no reading is ("hand fed: laws with no reading of their own"), and checked against its own readings once it
has some. `graph_scale_dynamics/resources/hand_fed/known_answers.json` holds the five laws of known answer below; it is
read only when it is put there. A law whose term the study leaves out cannot run there and is said so (`cannot_run`):
C1 needs `ollivier_curvature`, which 189's design leaves out. Read in, the lattice law P1 leads the zones (903). The
dex is the control: a study reads in the dex of the last one that completed, and its laws are run again and checked
first (the design's `verified_first`), its class numbers kept in the order they were first found.

What follows is how the controls ran before 1001, and how a bundle that holds them is judged.

Each control is a campaign of its own (how the fleet makes them: `docs/ARCHITECTURE.md`, "Campaigns, the search, and
the fleet"), hand-fed, judged by a criterion in `graph_scale_dynamics/resources/readings/` committed before its run
and never revised. The folder judges them itself, and `tools/positive_control.py check <the study bundle>` prints what it
judged: `PASS`, `FAIL` (law, chain) or `INCOMPLETE`; `sandbox` runs the job's path with no fleet.

**The positive control** (`positive_control_criterion.json`): P1 and P2 (the lattice law at beta 2 and 4, a chain
started at the square torus) must read finite on that chain and not on the one from empty; N1 and N2 on neither. By
hand:

    uv run python tools/positive_control.py laws --output var/specs/positive_control_laws.json
    uv run python tools/benchmark_campaign.py start var/specs/positive_control_laws.json --kind control \
        --spec var/specs/positive_control_campaign.json --reason "positive control"
    uv run python tools/positive_control.py check <the study bundle>
    uv run python tools/positive_control.py sandbox --sizes 4096 16384 --seeds 1

**The standing controls**: those four and C1 (the curvature action of Kelly, Trugenberger and Biancalana at degree 6,
beta 4, a chain started at the cubic lattice folded to each rung's N), three seeds, 64 to the study's top, judged at
their top two rungs from 16,384 by `controls_criterion_2.json` or the criterion the study's design names. Sandbox: `tools/positive_control.py sandbox --criterion <it> --sizes 4096 16384 --seeds 1`.

`tools/positive_control.py check` finds the standing controls in a study bundle (by their contract's campaign).

**The growth controls** (`controls_criterion_3.json`, 64 to 262,144): no design makes them; a campaign of them is
judged by that criterion (`research/control_verdict.py`): P2 and P3 must
keep their chain from the random geometric start (two dimensions at degree 4, three at 6) finite; N1, N2, N3 and N1 at
zero temperature must melt.

## The lattice benchmark

The lattice law: 5 x `degree_anchor`(k = 4), -6 x `induced_square_count`, +1 x `square_edge_overlap`, scale `one`; its
ground state is the flat square torus at -4.0 a node. The benchmark, 46 Hamiltonians with known ground states, is a
hand-fed campaign (five seeds, audit 100%, budgets of about four hours of work or more, to 262,144):

    uv run python tools/benchmark_campaign.py lattice-laws --output var/specs/lattice_laws.json
    uv run python tools/benchmark_campaign.py start var/specs/lattice_laws.json --kind lattice \
        --spec var/specs/lattice_campaign.json --reason "lattice benchmark"

On the Campaigns page: those three terms, scale `one`, anchor k **values** `4`, magnitudes **values** `5`, `6`, `1`
with signs `+`, `-`, `+` (per-term), beta **values** `2` or a range 1.5 to 4, finite temperature, swap share **values**
`0.15`.

## The let-through, learned from the study alone

A design on the let-through rule (`engine.policy.let_through_rule`) learns every gate from its own decisions, every
batch from every batch's laws at the same fixed points (831 and 832, the operator, 2026-11-20 10:32; `docs/DECISIONS.md`,
"784's one let-through rule"): nothing is carried from another study (the operator, 2026-11-15 14:07). Its bundle carries `gates_ledger.json`, every
gate at every size with how many laws it would have withheld, how many it let through, how many were withheld again
one size up, how many passed, and every signature `repeats_a_known_result` counted (`seen_enough` until 835); Home's box "The gates", under the fleet
ladder, shows the same while the study runs, always open (789, the operator: "it deserves to be visible the entire
time"): every gate grouped by kind (fact, judgment, class, settling, depth, structure) with what it reads, and at each
size its share, the laws it held back, the laws it let through and what became of them one size up. Whether confirmed gates are carried between studies is decided after study A is
run and replicated (the operator, 14:07: "then we'll close them and run again"). A design must be on the rule: one
that is not is refused at its start (`operations/study_design.start`); the default study is on it too
(`operations/study.on_the_let_through_rule`).

## When a fleet stops, and when a worker vanishes

Since 786 no seed is ever "lost", and no law is charged for its fleet. **A fleet that stops** (Ctrl-C, the bundle's
pause) gives its workers longer to close than a worker gives its simulation to save
(`artifact_store/resume_state.FLEET_STOP_GRACE_SECONDS`, 132 s against 120 since 840, when a stop began to wait for
the largest seed's save; a seed that has saved exits at once), and a worker told to stop writes its
attempt's record before it gives the seed back. **A start** queues again at once every seed the last fleet still held,
from its saved state (the start's line "seed(s) the last fleet still held queued again at once"), so none waits for
its lease to run out or counts against its law. **A worker that vanishes while its fleet runs** (killed from outside,
the machine's memory killer among them) leaves a lease that runs out: the seed is queued again from its saved state
after a wait that doubles each time it happens to that seed, one minute, two, four, never more than an hour
(`domain/model.vanished_wait_seconds`), its attempt closed as `worker_vanished`, one of the fleet's interruptions,
and an event `worker_vanished` names the seed, the times and the worker. A seed an older build marked `lost` waits as
pending, never as failed, and the start gives it back.

**A buy that makes no work** (every seed of the size it buys already ran) is recorded with "decide again" in the
same write when that size has been read, so the next decision pass, seconds later, decides the law from what it has;
when it has not been read, or the same buy comes twice with no work, an event `buy_made_no_work` says so, and nothing
loops.

## Leaving a term out

A design leaves a term out of its pool (`terms_left_out`, the operator, 2026-11-17 21:23: "why was it even in the draw
pool for this trial?? ... pick a whole number like 1000 instead"): the campaign's `operator_whitelist` lacks it, the
sampler never draws it, every law drawn runs, and the law budget is the laws that run
(`operations/study_design.without_terms`).

## The budgets in work

Since 806 no clock decides anything a study records (the operator, 2026-11-19 03:49 and 04:12): each size's seed has a
budget in units of the engines' weighted count of work, fixed in the design (`ladder.budgets`, or the shipped spec's
`engine.policy.work_budgets`), and a seed ends there, between two chunks when the next would not fit and since 840
inside a chunk that passes it all the same, read on its last whole chunk; a law whose
first chunk at the next size would not fit, priced from how its own first chunks grew over up to three sizes below
(943), or a seed of which reached its budget before a whole chunk (943), is stopped `over_budget` and
starts nothing there. So a study run again, on another machine or the same one loaded, gives the same decision for
every law and the same readings, and only takes longer or shorter. The unit is fitted once in the sandbox
(`tools/work_unit_fit.py`); the pages show each size's budget in units with its hours beside, the hours an estimate
from that unit (`engine.policy.seconds_a_unit`), slower or faster on another machine. Nothing to do by hand: there is
no window, observer or repick. A seed paused and resumed counts its work once and ends where the run never stopped
would have.

## The replication programme

A published model run by its own rules, read by this instrument, with no fleet or database; it writes
`var/readings/replication_<model>_<utc>.json` (send it). A rerun is judged by a criterion committed before it runs
(`--judge <criterion>`, or later `--read <file>[,<file>] --judge <criterion>`; `!` marks an item not as expected) and
pinned by a test of its own; a run that is not the command's is reported, not judged. The 2019 model is run again
after the paper's three studies, against a criterion written fresh on the final probes (the operator, 2026-11-19 22:05);
its earlier readings and criteria left the tree at 829 (2026-11-20 11:48), into `GSD_readings_archive_829.tar.zst`. The papers are cited by arXiv id and version
(`docs/RESEARCH_METHOD.md`, "The papers read"); the tree is public and keeps no copy of them.

**Paper 1, Kelly, Trugenberger and Biancalana** (`tools/replication.py`), 30 to 40 minutes on 16 workers, then the
connected circle (`ktb1c`) in about an hour; `NxK` runs K seeds at N, `--hysteresis-at` reheats those sizes:

    uv run python tools/replication.py --models ktb1,ktb1t,ktb2,ktb3 --sizes "ktb1:100x50,102x50,104x50,106x50,200,500,1000;ktb1t:200,500;ktb2:200,1024,4096;ktb3:200,1024" --seeds 2 --first-seed 11 --hysteresis-at 200 --workers 16 --judge <criterion>
    uv run python tools/replication.py --models ktb1c --sizes "ktb1c:100x50,102x50,104x50,106x50,200,500,1000" --seeds 2 --first-seed 11 --workers 16 --judge <criterion>

**Paper 2, Conrady** (`tools/replication_conrady.py`): `conrady` (the defined measure) and `conrady_p` (equation (13)
as printed), a **scan** of 26 temperatures and **anneals** (`N_e@T`, `xK` K a seed), about an hour on 16 workers:

    uv run python tools/replication_conrady.py --models conrady,conrady_p --scan "conrady:45,90,180;conrady_p:45,90,180" --anneal "conrady:180@0.625x3,180@2x3,360@0.625,720@0.625;conrady_p:180@0.625x3,180@2x3" --seeds 3 --first-seed 11 --workers 16 --judge <criterion>

**Paper 3, Konopka, Markopoulou and Severini** (`tools/replication_konopka.py`): the named graphs' energies counted
exactly (about ten minutes; deterministic, so a difference from the sandbox's is a defect), then a census of random
cubic graphs' cycles and the paper's exchanges (`--chains` names chains `r:NxK`; the `=` keeps a negative r from
reading as a flag), about 2 hours on 8 workers:

    uv run python tools/replication_konopka.py --chains=-7.1:256x3,-7.1:512x3,7.3:256x3,7.3:512x3 --moves 30 --first-seed 11 --census 1000x200 --workers 8 --judge <criterion>

## A new term from the literature

The same arithmetic in both engines (`engine/engine.py`, `engines/engine_rs/src/graph.rs`, named in `engines/engine_rs/src/lib.rs`'s
`op_name`); its cost in `dsl/dsl.py`; its short name in `services/api/overview.py` (`OP_SHORT`),
`services/api/landscape_worker.py` and `research/hamiltonian_preflight.py`; tested by
`tests/scientific/test_engine_parity.py` and against a direct count (as `tests/scientific/test_the_curvature_term.py`).
Bump the crate version ("A build that changes the Rust engine"); the packager re-anchors the frozen sources.

## A build that changes the Rust engine

`main.py run` compares `gsd_engine_rs.FINGERPRINT` with the crate version in `engines/engine_rs/Cargo.toml` and rebuilds with
`tools/build_engine.sh` (about a minute); the fleet refuses to start if that fails. By hand: `./tools/build_engine.sh`,
then `uv run python -c "import gsd_engine_rs; print(gsd_engine_rs.FINGERPRINT)"`.

## The worker count and the Rust toolchain

**The worker count** (the operator's): one worker per physical core, its second hardware thread left free (16 on the
research host); nothing to set. `GSD_MAX_WORKERS=<n>` in front of `uv run python main.py run` raises the ramp's
ceiling to n, and the ramp still aims at 75% host CPU, so on the research host it settles near 24. `--workers <n>`
holds n slots from the start, the ramp giving none back (843; on 841 and 842 it only set where the ramp started, its
floor 1, so 173's rerun with `--workers 32` fell to 23 slots for most of its run). Neither is the rule.

**Changing it while a study runs** (846; the operator, 2026-11-23 11:48): the System page's Workers panel takes a
number and **set**, which needs the admin link. A lower number stops the slots above it at once, without waiting for
their rungs: each saves its seed where it is and gives the rung back to the queue, and a slot that stays resumes it,
so nothing is lost or charged to a law. A higher number starts slots at once. **let the ramp decide** hands the count
back. The most it offers is one a hardware thread (32 on the research host), or `GSD_MAX_WORKERS` when that is set,
because the folder's PostgreSQL connections are sized by the same rule. Above one a core the second threads share a
core, so 16 to 32 adds less than it seems. Nothing needs a restart, and the count stays across a pause.

**The work groups and the system's CPUs** (856; the operator, 2026-11-24 17:37 and 17:39): a study that names groups
(176: A the blind draw, B the map of the best) shares the slots between them, half each by default. `uv run python
main.py workload` says the split and the CPUs; `--split A=3,B=1` changes the split (any positive numbers, read as
shares; an empty string treats every campaign alike) and `--system-cpus 0,1,16,17` keeps those CPUs, as btop numbers
them, for the database, the controller and the dashboard: every simulation and analysis child starts on the others,
from the next child each worker starts (an empty string gives them back). A group with nothing queued leaves its slots
to the other until it has work again, so the map of a study that has found nothing yet takes no slot. In btop with 16
workers and both groups working: about 8 simulations of each, none on the CPUs named. The System page's Workload panel
does the same behind the admin link, and says which kept CPU shares a core with one that is not: keep both threads of
a core when the dashboard goes stale under a full fleet (856's notes). From 1124 btop names a run by what it does and its size:
`sim N4096`, `probe N65536`; beside each worker stands one `python3 -m graph_scale_dynamics.operations.ready_children` they are forked from.

**A law run again at the record's length** (955). Where the dex read in holds a law's chains run longer at a size
than the dex campaign's first run, the law is run once more at that length on the same seeds before it is judged;
the focus line says how many laws wait on such a run ("run once more on the longer chain their record ran").

**Every start over N, and every law by a code** (956). A law opened from the Top page opens on its readings in the
dex: a line a start, this folder's solid and the dex's dashed and hollow, not verified here, to the deepest size the
dex holds; above the sizes this folder ran the dex holds the chain from empty alone until they are run once more here
(957). A folder on 956 fills each start into the rung summaries it wrote before, as its dex is next written. The Top
page is the register alone; "stop pushing" is on the law page's head line while the law is on the push list. Since 1091
that page offers no push to a far size and no push with the reserves given up: a **+** goes one size up at a time.

**A dex read in on 918.** A study that verifies a dex first says on its Dex page how the dex was read in:
**as recorded** where it is of this science and this host model (no law run again but the few the dex holds no
whole reading of: 17 of 289 on study 183's first dex), **one reading a zone** from another host, **every law** for
an older dex or another science. "Verify again" on that page buys one reading of every zone not yet read here, in
the campaign the zones' steps run in. A design that names no `search_seeds` draws one for each blind batch at the
start and prints it; `--search-seed <n>` gives the first batch's, the rest counted up from it.

**Seeding a study from the dex** (882). Put a dex (`dex_*.zip`, from a folder's `export/` or `tools/dex.py
make`) into the new folder's `import/`, before or after its start: within a minute the controller reads it in, its
scoring laws go into the seeded campaign and the focus takes the best of them at its next step on its score in the
dex. Since 1070 a study bundle in `import/` is read in the same way, all its laws, with no tick or button; one of
another science brings its laws alone. Every folder writes its own dex into `export/` when it changes, at most every 10 minutes, and
every hour a seed was read since the last (988: a new seed of a law the dex holds is one more seed of it). What it
was seeded with crosses into that dex only once verified here (a zone's reading run here within the probes'
tolerances, a law run again to the bit, or the dex's check confirming it): the rest is a suggestion, held in the
folder and named under `held_back`, and a law read here apart from the record is written as read here. Several
dexes in `import/` are several pools of suggestions; none of them reaches the export unverified. The newest dex in
`export/` is the one to carry to the next study. "write the dex now" on the Dex page writes it apart from the page:
the page draws its steps (this folder read, the archive, the register and the old copies) and keeps what each took.

**The import folder reads itself** (1070, the operator, 2026-12-12 10:24: "every dex and study bundle there is read
in, re-run, healed and merged into the folder's dex with no tick or button; the synchronize button and the ticks go.
Taking a file out of the folder lets it go, keeping the readings already taken"). The controller's dex pass reads the
folder each pass, the dashboard open or closed (`imports.settle`): a file is taken once it has stood unchanged one
pass, so one still being copied is not read half; a file that cannot be read is said once on its row, with why, and
holds nothing back; a file taken out lets go of what it brought (`study_seed.release`), the readings kept, but only a
file the folder has seen there since 1070 (`import_seen`), so a record read in before and gone since is kept; put
back, it is taken again (`study_seed.choose`); a file of the same name with another laws table lets the old go and
reads the new. A dex the folder wrote itself is refused. Under the dex check, one file at a time, a study bundle as
a dex: while one is in hand, the next waits in the folder, its row saying what it waits on; taking the one in hand
out lets the next be read. A study bundle brings all its laws, the ones that scored
nothing too, each run here again: one of a whole study is a second blind draw's worth of laws, so put it in on
purpose. The Dex page shows each row as taken, waits a pass, let go or refused; its merge ticks are gone, the folder's
dex being the merge of everything taken.

**Putting a dex in** (1109: the page no longer uploads). The Dex page names the folder's `import/`; a `.zip` as
it was downloaded (an older `.tar.zst` too, where the host has `zstd`), or its unpacked folder, put there is read in at the controller's next pass, within a minute; a
study bundle too, since 1070 (below). **One dex at a time** (1027): while a dex read in is being verified, classed or
sampled, the register's row "import" says what is in hand, and a dex put into the folder then waits there, its row
saying what it waits on. Each dex read in keeps its own read-in, said on the Dex page ("how each dex was
read in: ..."), with its laws judged so far, and its laws run ahead of the blind draw however late it came. Each row of
the import list says what reading it again to the study's level costs: its record's chain seconds times what a run
here takes against them, once five of a dex's laws have run at that size here (on the host 2.1 at N=16,384), else the
chain seconds alone, said so; and how it will be read (every law again for a dex made before every run carried a
verdict, or one whose laws carry no reading of their starts, as dex 190's do not). A dex's laws run again on the
seeds its record ran them on.

**The register and the merge** (1029; the merge's control gone from the page since 1070). Under the sync, "The
register" says what the folder's register is doing (a dex imported and checked, its laws classed, a class's zones
searched, the dex exported). The classes of the last dex written are the Dex page itself since 1126 (`/dex`): a class a row, sorted by its laws, its best
score, its number or how many stand apart, found by its number (C9), a term or a word; a row opens the class's page (`/class/9`), with each start by size, the
laws apart, its laws, its terms, its centre with the bounds of its largest set of terms, the classes nearest to it with the one number that tells them apart, and the films of its laws. What the folder does with its dex, this section and the
next, is at `/dex/work`, by the link beside the list's heading.
Since 1070 the folder's dex is itself the merge of everything its import folder holds, so the page has no merge button. By hand:
`python3 tools/dex.py make <dex> <dex> ... --out <folder>` (`docs/TOOLS.md`), written as `dex_<label>_<utc>`; a folder reads it once it is put into its `import/`.

**The heal on the Dex page, and the dex in contract 4** (1031). Under "The register", each record read in as
unverified prior says what the folder's last write found of it: its seeds verified, healed, differing, refused and
unread at each size, and why each unread seed is unread (its law stopped below that size here; above the size the
read-in reads to; beyond the seeds a read-in takes; its law never ran here; or to come). Every dex a folder writes,
and every merge, is now the dex of each start (contract 4); a dex of an older contract is read as before, and
`tools/dex.py convert --to 4` converts one by hand. Study 191 is stopped on the operator's word of 21:16, its
folder kept.

**Study 194, the dex run again, the list of behaviours and the skip rule** (committed a third time at 1093): in a new
folder on 1094 or later (a folder begun on 1093: stop it, unpack 1094 over it, start it again with the same command), with 193's last dex (`dex_193_2026-12-16T09-14-54Z.tar.zst`) alone in its `import/` before the
first start: `uv run python main.py run --allow-host <host> --study 194`. 193 may be stopped first (its folder kept). Every
one of the dex's 710 laws runs again on its record's own seeds to N=65,536 under the run-length floor and is compared with
its record chain by chain; beside them, on the workers they leave free, the 350 laws the design lists
(the list left the tree on 2026-12-23, so 194 starts from an earlier build) on three new seeds. Every gate records and none holds, each start climbs on its own certified
seeds, and nothing else runs: no blind draw, no zone, no push and no healing by itself; a press on a law's page runs first.
The dex runs one size at a time from N=64: the next opens once every law has run the one below and been compared there, and the
listed laws take the workers left free (1094). The Dex page's strip is the import, the re-run and the listed laws, each with
its share and when it ends, the sizes in one line under it; an amber line says when a size takes more than one and a half
times what was expected of it, or when no seed has ended for longer than three usual ones: look there first. Then what
the starts became, the skip rule's wrong calls and the classes; the check's card says up to which N the laws' chains matched.
A law of the dex read in is written into the folder's own dex at the next write once its runs here match the record, so a dex
written on the way holds part of them: keep 193's. Priced from 193's own runs: about 450 worker hours for the dex, 160 to 270 for the list
(193 took 625).
Since 1096 the fold "did anything change in the landscape?" on the Dex page sets the dex read in against the folder's last one by
itself, about half a minute after each is written; any two dexes of the folder can be chosen there.
Since 1097 the fold "kept as a record only, not run again" lists the laws a study reading the dex does not run, each with what its starts
ended as at N=4,096 and "run again", for one or for all; the same stands on the law's own page. After a change of the rules, press all.
`python3 tools/study_194_reading.py <bundle>` reads S1 to S7, committed before any start; a bundle is enough, at any time,
and it is judged once every law is read at 65,536 or has ended.

**Study 195, the dex made right** (committed at 1106): in a new folder on 1106, with 194's last dex (`dex_194_2026-12-18T23-20-51Z.tar.zst`) alone in
its `import/` before the first start: `uv run python main.py run --allow-host <host> --study 195`. 194's folder may be stopped first and kept. The dex's
754 members (672 laws a space probe reads at N=4,096 or above, 82 not read at 4,096 yet) run again on their record's own seeds, all eight starts, to
N=65,536, and are compared with their record chain by chain; its 306 other laws, read at 4,096 and by no space probe, are held at the import, each with
its reason, and never run. A law goes on while any of its starts is at rest;
from N=1,024 every size of a law runs the length of its longest, and from 256 none runs shorter than a smaller one; a seed ended by its size's budget is not
bought a longer run. No law is drawn blind, no gate holds, nothing is pushed or zoned by itself; a press on a law's page runs first. Priced from 194's own
runs of the same laws: about 370 worker hours, up to 410. `python3 tools/study_195_reading.py <bundle>` reads T1 to T8, committed before any start, on a bundle at
any time; T1 (no member differs from its record), T2 (no archived law runs), T7 (every chain carries its start counts and its accepted moves by kind, and they
add up; 1107) and T8 (every stored mean is its seeds'; 1107) fail at their first exception, the rest are judged once every member is read
at 65,536 or has ended. From 1107 a chain's row says how many of its own start's edges its graph still holds, after each chunk and at the end. Who left the dex, and every number that moved: the Dex page's fold "two dexes compared", dex 194 against the folder's last.

**Study 196, campaign 0** (committed at 1125): in a new, empty folder on 1125, nothing in its `import/`: `uv run python main.py run --allow-host <host>
--study 196`. 195's folder may be stopped first and kept. Campaign 0 draws laws blind whenever nothing else waits, with no limit of laws: a seed pressed
for, a film, a law pushed and a dex put in `import/` come first. 193's draw on 195's rules of length, every start a run of its own, `starts_alike` recording
only. `python3 tools/study_196_reading.py <bundle>` reads Q1 to Q8, committed before any start; Q7 and Q8 are judged on the first 10,000 laws once each has
ended.

**Study 197, campaign 0** (committed at 1135): in a new, empty folder on 1135 or later, nothing in its `import/`: `uv run python main.py run --allow-host <host>
--study 197`. 196's folder may be stopped first and kept; it keeps 196's rules, as its campaign's own record says them. 197 draws 196's laws again, in the same order from the same search
seed, with every start getting its sizes to N=4,096 whatever a smaller size did and every run going on until it rests, hits the degree cap or ends its budget. A law therefore takes
longer than in 196. `python3 tools/study_197_reading.py <bundle>` reads V1 to V8, and with `--before <a bundle of 196>` sets the two side by side, law by law.

**Study 198, every parameter of every law with a class** (committed at 1139): in a new, empty folder on 1139 or later, with the newest dex alone in its `import/` (197's where it has written one, dex 195 else):
`uv run python main.py run --allow-host <host> --study 198`. It has 197's rules, so where 197 was not started yet, start 198 in its place; a 197 that runs may go on in its own folder. The dex is checked to 4,096 first; from
the folder's first dex on (minutes after that check has begun) half of the workers sweep how far each law can go, the centre of every class first, then every law with a class that is not archived: about 450 short runs a
law, ten minutes of one core, 125 core hours for 750 laws, 16 hours of 8 workers. Every run is made by the vector engine: the start's own lines say so (`engine: the vector
engine made 56 runs here the same as rust`), and where it does not make them, or the processor lacks AVX-512, they say that every run is made by Rust. The program puts `lattice_lock_laws.json`, 13 laws made to lock lattices that no law of the dex locks, into `import/` itself, once (198, 199 and 200 do; from 201 on no study puts a law there). New laws are drawn whenever
nothing else waits. Home's Workers name a sweep "its limits". A class's page and a law's page show what was found. `python3 tools/study_198_reading.py <bundle>` reads W1 to W7.

**Study 199, every chain to its own end** (committed at 1144): in a new, empty folder on 1144 or later, with your newest dex alone in its `import/`: `uv run python main.py run --allow-host <host> --study 199`. The dex is run again
first, every law of it that is not a record only, on its record's own seeds, to N=4,096; new laws are drawn once nothing else waits. No chain is ended by time or by work. One that has not settled after its first run goes on in
further rounds, the one that ran least first; the System page, "Long runs" ("Chains carried on to their end" to 1144), says how many go on and sets the share of the workers they take (a quarter as it comes: 4 of 16). 198 may be stopped first and kept: its
dex is what 199 reads in. 199 sweeps no limits; a dex brings those 198 found. `python3 tools/study_199_reading.py <log>` reads X1 to X4.

**Study 200, one run a seed** (committed at 1145): in a new, empty folder on 1145 or later, with the dex that study 199 was given alone in its `import/` (a folder's own dex holds only the laws it has run or verified so far, so 199's is the smaller one until its check is done): `uv run python main.py run --allow-host <host> --study 200`. The dex is run again from scratch first, every law of it that is
not a record only, on its record's own seeds, to N=4,096; new laws are drawn once nothing else waits. Each seed is one run that goes on until its graph has settled or hits the degree cap, and the probes read that graph. A run that takes long gives its place up to
others and goes on later from the same move; the System page, "Long runs", sets how many long ones go at a time while others wait (a quarter as it comes: 4 of 16). `python3 tools/study_200_reading.py <log>` reads Y1 to Y4.

**Study 201, its refused moves left out** (committed at 1146): in a new, empty folder on 1146 or later, with the dex that 199 and 200 were given alone in its `import/`: `uv run python main.py run --allow-host <host> --study 201`. It is 200 with two things changed. To N=1,024 a run makes no refused move while nearly every
move would be refused, so what waited for hours is over in seconds (`docs/ARCHITECTURE.md`, "The quiet phase"); and no run ends for standing still above the lowest energy of its law, as about one in fifteen of `a283415b`'s seeds did at N=64 under 200. A row whose run went quiet says from which sweep. The program puts no law of its own
into `import/`. 200 may be stopped first and kept. `python3 tools/study_201_reading.py <log>` reads Q1 to Q4.

**Study 202, one law and many seeds** (committed at 1148): in a new, empty folder on 1148 or later, with one thing in its `import/`, the file that `a283415b`'s page saves ("save JSON"; no dex): `uv run python main.py run --allow-host <host> --study 202`. Without that file it does not start, and says so. No law is drawn blind. The law is run from all eight starts on 64 seeds
at N=64 and 256, in eight batches, and its first three seeds go on to N=1,024. **What it costs**: at N=64 minutes in all, at 256 some 6 hours of sixteen workers (512 runs; three pilots took 7, 13 and 16 minutes of a sandbox core, so 4 to 9 hours), at 1,024 some 6 to 13 days of a core a run for 21 runs, one to two weeks of all sixteen (told from the growth, never run to its end); the runs at 1,024 come last and give way to
all others, so the study may be stopped once 256 is through. Each run says in the log which closed sheet it ended as and what it cost, by engine and build, so a later build put over the folder shows whether it is faster. The folder makes one video a start and size by itself; at N=256 one takes as long as its run, and the share of the workers they
take is set on the page of the videos. `python3 tools/study_202_reading.py <log>` reads B1 to B5 and tells the sheets, the times and the engines.

**Study 203, the dex maps a law by itself** (committed at 1150): in a new, empty folder on 1150 or later, with the file a law's page saves in its `import/` (no dex; more than one law is mapped one after the other): `uv run python main.py run --allow-host <host> --study 203`. The Dex page's box "How far a law can go" shows it as it goes: what the law's own seeds do, for every weight, the
degree its anchor asks for, its temperature, its shares of swaps, additions and deletions and its locality the two values between which that is lost, and the fastest law found. Some 100 to 250 laws are run at N=64, 32 to 128 runs each, by the fleet's ordinary runs: an hour or two of sixteen workers for `a283415b`, and then the edges once more at N=256, most of a day (told from what one of its runs costs, not from a whole search). A stop loses
nothing. A law whose runs take fifteen times as long as the law as drawn is given up, and its edge says "not there in time". `python3 tools/study_203_reading.py <log>` reads E1 to E4 and prints the edges and the fastest laws.

**Study 204, the sheet at larger sizes** (committed at 1152): in a new, empty folder on 1153 or later (1152 names no sheet above 1,024 nodes; a folder begun there takes 1153 over it), with one thing in its `import/`, the file that `a283415b`'s page saves (as for 202 and 203; without it the study does not start, and says so): `uv run python main.py run --allow-host <host> --study 204`. `a283415b` at its own temperature (beta 4) and at five colder ones, 4 seeds from every start at N=64, 256, 1,024 and 4,096: 768 runs. **What it costs** is not known: at N=64 seconds a run, at 256 minutes; at 1,024 and 4,096 a run
goes on for as long as its graph still changes, at 1 to 40 millionths of a second a change on a sandbox core, so from minutes to many hours. A stop loses nothing. Each run says in the log which closed sheet it ended as, if any, and how far above the sheet's energy it stands. `python3 tools/study_204_reading.py <log>` reads H1 to H4 and prints the table.

**Unfinished work goes along** (1151): at every stop and pause the folder writes `export/blob_<study>_<time>.zip`, the newest three kept. To go on in a new folder, on the same build or a later one: stop the old fleet, put its newest `blob_...zip` into the new folder's `import/`, beside the dex. Each run goes on from the move it was saved at. "Unfinished work" on the System page names the file.

**Your work first** (1151): the newest press, push or file goes before everything else, the older ones wait their turn, saved. The runs of one press take turns of fifteen minutes. On a run's own page: pause, go on, end.

**A file taken out of `import/`** takes its laws out of the work: from 1146 on their waiting runs are let go too and the ones under way end (until then the 13 laws above kept 312 runs waiting at N=64 alone). What they have run stays. Put back, the file's laws go on where they were.

**The Custom page** (1143; its files from 1146; to 32 seeds a press from 1147): write a law from any other, and "save" gives it as a `.json` that can be put into any folder's `import/`; "save all" gives every law written here in one file. "upload" opens such a file, or the file a law's page saves. The search field finds a law by any part of its name:
`babe` finds `a283415b`. Run at N=1,024 from every start, a law that ends as no law of the dex does joins the dex's list by itself, by a file `hand_crafted_<short id>.json` in `import/`; take the file out and it leaves again. "stop" lets go of a law's waiting runs and ends those under way.

**Is the zone being mapped?** (884) The Map page, under the law in focus: the first line says how long it has been
in focus, how many of its laws are read (in the last hour, and when the last was) and about how much work is left at
the zone's workers now; the next, who runs now against the zone's share. In the rings table, "running", "queued" and
"between sizes" are neighbours under way, "held" in amber are stopped by the decider and do not move by themselves,
"not started" have no run yet. "every law of the zone" (folded) gives each law where it stands and for how long, its
kind so far against the law's; Working now lists every running simulation with its clock, its bar amber past the
typical time of one seed at its size. A neighbour is read only at 16,384, so the "read" column jumps late: the
"between sizes" and "alike so far" columns are the progress before it. **The fleet is in one of three modes**
(893), named on Home beside Workers and on the Top page: the N-push while the Top page's push list holds a
law, else the zone search while a zone is in hand (a dex being checked, a law in focus, a zone chosen), else the
blind ladder with its gates. Since 998 the mode leads and does not bar: the blind ladder runs on every worker the push
and the zone leave free, and its newest run gives its slot, its seed saved, to a run of the zone that waits with no
worker free (`scheduling/pressed.makes_room`, the press's own rule); a run the mode leaves out (a zone's run when no
zone is in hand, a side law's run of the push above its size) still stops within two seconds. 188 lost its fleet to the rule before: a law in focus whose zone
had nothing it could run held every worker, and 337 blind runs waited. In the zone search the slots its work leaves free run its lines ahead: the two points
each line may need next, the one it needs read when it comes to it (marked + on the Map page). Within a mode there is no share to set (885):
the fleet takes runs and probes in one order, in the zone search the zone of the law in focus, then the Dex laws read
again (only to the level they are verified at, since 893 also after the check: deeper is the N-push's), then earlier
laws' leftovers; the Map page's first panel says which step it is on and what each has queued. **The N-push** runs
the first law of the push list in a campaign of its own: its ladder from N=64, 3 seeds a rung as every law's ladder
runs (900), the seeds its law already ran elsewhere on the same chains counted and never run again (944), the next size bought once a run below it finishes; when memory binds, fewer of the 3 at once,
in passes; at N=1,048,576, or when not one seed of the next size fits the host's memory, the law is done and the next
is pushed. Take the first law off, or move another above it, and its runs stop at once, saved. **A push's
room** (925): a push may use the host less two reserves of 10 GiB, one for the system and one for the scouts
beside it. On a law's page each size says which it keeps; a size one seed cannot fit is refused with where it
breaks; "push to N, the scouts' reserve given" hands the scouts' 10 GiB to the push, and "push to N with no
reserve kept" the system's too, on a second click under its warning: nothing is then shed to save the host.
It lasts while that law is first on the push list. The Top page plots its
ladder ahead with the break-points marked (fewer at once than its seeds, two passes, one at a time) and when it ends,
read again with every finished run. A zone whose ring at 0.1 is not two thirds alike stands at ring 0.01 if that one
is; else the law is a lucky hit, its readings kept. **The pages follow the fleet** (894): one tab of each browser opens
the event stream (`/api/events`) for all its tabs (1035), the web process follows the API's stream once for every
browser (1037), and every page reads again when the work changes; an open law page brings a new reading within seconds of
its probe ending. A law pushed to the N limit keeps, on every page, the code it was pushed with.

**If `uv run` fails building `gsd-engine-rs`** with `rustc: symbol lookup error: .../librustc_driver-*.so: undefined
symbol ... version LLVM_...`, the system's `rustc` and its LLVM libraries are from different updates (`which -a
rustc`, `rustc -V`); an upgrade and a reboot do not mend it. Use rustup: `sudo pacman -S rustup`, then `rustup default
stable` (`tools/setup_host.sh` installs rustup when there is no cargo).

**If it fails with `rustup could not choose a version of cargo to run, because one wasn't specified explicitly, and no
default is configured`**: `rustup default stable`, then run again (`tools/setup_host.sh` does the same; `--verify`
reports it).

## The host's memory floor

Admission keeps 10 GiB available and stops children under 8 GiB (`docs/ARCHITECTURE.md`, "Memory admission"). To move
it (the stop line follows 2 GiB under):

    set -x GSD_HOST_MEMORY_FLOOR_BYTES 16106127360   # 15 GiB
    uv run python main.py run

Stopped runs are a line under the ladder's graphs number, "N halted", since 776 (`preempted_memory_floor`); a memory shed loses the chunk, a pause saves
it. A resumed run shows `↻ +21m03s`. While a deep lane's seed waits for room (minutes, at most an hour), the room is
held for it (events `memory_hold_started`, `memory_hold_ended`): seeds of at most 1% of the host still fill the slots
beside it, larger ones wait (747), and analyses are never held back (749). A seed is held for only when it can fit
once the fleet drains, the RAM scratch moved to disk as far as the relief may and nothing running (749, the formula in
`docs/ARCHITECTURE.md`, "Room held for a lane"); one that cannot is not held for and the page says so, e.g. "A
1,048,576 seed asks 22.3 GiB; with the RAM scratch spilled and nothing running, this host gives at most 18.2 GiB": it
waits, refused, and smaller seeds run meanwhile. A hold whose seed stops fitting ends (`cannot fit`) without resting
the fleet.

The verdict says MEMORY_FLOOR only when the headroom is under 1% of the host; above that it is
SEEDS_LARGER_THAN_HEADROOM, every seed that waits asking more than the room left to it. Both say, in words, the hold
(its seed's N and job, its ask, since and until, the room left to other simulations and to seeds of at most 1%, and
that no analysis is held back), a seed refused a hold with what the host gives at most, a rest after holds ran out,
and the RAM scratch (its bytes and what the relief is doing); the same as numbers is `operational_bottleneck`'s
`memory_room` (`hold`, `unfit`, `reach`, `scratch`) on the live overview (749).

## The RAM scratch

Each folder's `var/scratch` is a tmpfs in the folder's own mount namespace (`docs/ARCHITECTURE.md`, "Scratch"); `df`
on the host cannot see it, `uv run python tools/scratch_holders.py` lists every folder's. By hand: `nsenter -t <pid>
-U -m --preserve-credentials ls var/scratch` (pid in `var/run/scratch-holder.json`). **Never delete in it by hand**: a
checkpoint or result may be the only copy. Its alerts: `scratch:pressure` (past 60%), `scratch:full` (no room to
claim). While admission is short (a hold, or a seed refused for memory in the last five minutes) the relief moves it
toward 40% from wherever it is, 4 GiB a tick (749); the capacity verdict says what it is doing. Another folder's scratch is named at each start (`scratch:`), never ended. A fleet that stops moves its scratch to `var/scratch_parked/` on the folder's disk, paths kept, and ends its holder before it returns (1145: `scratch: N file(s) ... are on this folder's disk now; ... nothing of this
folder is left in RAM`). A fleet that was killed leaves its holder, which does the same once no process of its folder has joined for a minute (`GSD_SCRATCH_IDLE_GRACE_SECONDS`, 60; 0 turns it off). The next start of that
folder moves them back before anything reads them (`scratch: N file(s) ... moved back from var/scratch_parked`), so a
resume finds its checkpoints where it left them. A start refused for room says when each idle holder ends itself.
`GSD_SCRATCH_SIZE` (`46G`, `50%`) is honoured when it fits beside the others; **a
start that finds no room for its scratch stops first**, naming the others.

## What every start gives back

Before any service, `main.py run` repairs, each said in a console line: `leftovers:` (every fleet process of this user
whose folder is gone, or deleted and made again, is ended; another folder's live fleet is named and left alone;
`python3 tools/leftovers.py` lists them by folder, `--end <folder>` ends a folder's that will not start again);
`repair:` (dead workers' attempts closed, what a full scratch lost requeued, and seeds, analyses and laws failed for
the fleet or storage alone run again once per rung: **no law stays stopped for the fleet's failures**, the operator's
rule; an analysis stopped at the memory ceiling is given back once, with the deepest rung's ceiling); `queue:` (a base-block rung run again waits at the base block's rank); `hand fed:` (the standing
controls of a folder made before 1001 given a law of theirs they lacked). Every console line is also in `var/log/supervisor.log` as `<UTC time> [<who>] <line>` (`tail -f`
it).

## The calibration table

The table in force is `calibration/probe_calibration.json` (host state); the archive's seed is
`calibration/seed_table.json` (`docs/ARCHITECTURE.md`, "Calibration"). A folder with no table verifies every cell of a
seed of this tree's suite against the code's hashes and adopts it, measuring each family's cheapest cell again (minutes)
and a family whose cell moved again whole. **The seed in this tree is the host's table of 2026-11-18 and 19, measured
whole under analysis 5.3 on build 801 (installed at 805): a first start in a new folder adopts it**, saying so in its
first lines, after measuring one cell a family again (27 cells, seconds to minutes), and measures nothing else; the
lattice starts' references are cells of it. The folder that measured it already holds it as its table in force. Only a
build that changes a file of the table's key makes a folder measure a table again, and such a build says so in its
notes' first lines: the whole table is 189.6 core-hours, about 8 hours on the host's clock with 31 workers (its
`runs`). The host's newest table reaches the seed through a bundle (`evidence/probe_calibration.json`): the
build that reads it installs it when it is current (`python3 tools/collect_calibration.py --install-seed
<bundle>.zip`).

**Measuring the table whole** (767, done on 2026-11-12 and 13, and again on 801 on 2026-11-18 and 19 after d_s's error
changed and four families joined at 800; installed at 805, nothing owed). In a new folder, one command and nothing else:

    uv run python tools/probe_calibration.py --whole

It measures every family's ladder at ten seeds (2,560 cells on 27 families since 800, 390 of them new), the 24 cells
past the ladders, packs the table into one zip and stops: no database, no study, no fleet (`main.py run` would go on
to make the default study and start one). At 767 it took 163.6 core-hours and 7 hours 12 minutes on the host's clock
with 31 cells at once; 105.8 of them were the 174 cells above 262,144 nodes. The four families of 800 add, scaled from
the host's own cells of the 4D, fcc and random families by their edges, roughly 90 to 125 core-hours, most in A4 above
331,776 and D4 above 262,144 nodes: about 11 to 13 hours in all, an estimate. A sandbox rehearsal of 800 (two seeds
to 4,096 nodes, 270 cells) ran whole and its gate passed. One line a cell; the `remaining`
figure in the first lines is a guess from the smallest cells and can say thousands of hours. The large cells come
last and are paced by memory: a line that says memory holds the next cell is the pacing, not a fault, and a paused
cell in btop is a `python3` in state `T` at 0% CPU. **Ctrl-C stops it cleanly**: every finished cell is kept, a cell
that was running starts again from its beginning, and the same command goes on from there; closing the terminal does
the same without the last lines. Its last lines say whether the table is whole, the gate's verdict in plain words (a
failure names the family, the probe and the size, and the table is kept as measured), then `Send this one file, and
start nothing else:` and the zip's path, `calibration_<host>_<UTC>.zip` in the folder. The file is sent whether the
gate passes or not. If the last lines say the table is not whole, the same command measures only what is missing; a
cell held back for memory twice is named with its reason.

**An older table.** Three backfills; on a current table each finds nothing:

    uv run python tools/probe_calibration.py --extend      # the cells past each family's ladder
    uv run python tools/probe_calibration.py --structure   # every census a size limit cut short
    uv run python tools/probe_calibration.py --margins     # d_s's two margins on cells measured before

Each resumes as it goes, paced by memory; **a paused cell in btop is a `python3` in state `T` at 0% CPU**.

**After a new seed**: `python3 tools/calibrate_margins.py --write` and `python3 tools/finite_size_tolerance.py
--write`; after an estimator change, `python3
tools/selftest.py --build-windows --window-seeds 4`. `tests/unit/test_derived_files_say_what_they_came_from.py` fails
until each is current.

## Anchors

The laws the operator marks, in each study bundle's `anchors.json` and read by the advice; anchors decide nothing.
Since 790 a law enters only by the operator's hand: the automatic rule (d_s 0.3 or more off ⟨d⟩ − 1 from 16,384) was
the tree line, and left with it. From another folder, whose database is read without change (every anchor and law
named in `--picks FILE`; existing statuses kept):

    uv run python tools/import_anchors.py <the other folder>

## The structure gate

The gate (rule 8, `docs/DECISIONS.md`) stops laws as `no_finite_dimension` or `no_giant_component`, counted
under the fleet ladder's `gated` and by name in Home's gates box (792; `parked` before 839). Its panel, under the Campaigns table, has one recorded admin control: **the early stage's switch**
(folder-wide, off by default; it changes which laws are refused only once its agreements are in). Its one known
pattern, the branching line, left with the tree line's logic at 790. `structure_gate: false` under `engine.policy` exempts a new campaign.

## Rebuilding stored phenotypes

Derived data only: no decision, no simulation, **no work created**.

    uv run python main.py rebuild-phenotypes --campaign <id> --limit 50   # trial
    uv run python main.py rebuild-phenotypes --campaign <id>              # dry, whole campaign
    uv run python main.py rebuild-phenotypes --campaign <id> --apply

Only laws with a summary for every base rung (four). It recomputes extension rung states from an empty history
(`research/phenotype_rebuild.py`): fix that before a report reads rebuilt phenotypes.

## Reading the dashboard

**A refused reading** (989, `docs/agent/CERTIFIED_READINGS.md`): a start's reading at a size exists only where every
seed of it is certified, its run ended completed or frozen. Where a seed stopped at its budget, at the ceiling or at
the mean-degree cap, that start at that size has no point on the plots, no score and no class: its state is `refused`
(R on the Map and law pages), and a law with one at 4,096 or 16,384 is `unread`, parked until its seeds certify.
Every reading made before 989 is unverified prior data, in every dex and bundle. Until 991 a refused rung is not run
longer by itself: a press of more seeds or a longer chain on the law page is the way.

A campaign is picked on Home's **The study now** cards; with two
or more batches (every campaign with a law budget), Home opens on **All batches**, every batch read together. A click on a box's title folds it, and the browser remembers (792). The fleet
ladder's stops are `empty`, `dense`, `discon` (the fact gates), `gated` (every gate that reads the probes, the starts
or the structure, the structure gate's stops among them), `priced` (laws stopped `over_budget` before a run, their next
run priced above its budget; `budget` on 839 and 840) and `total` (every law stopped, a failed one only here), with
`stopped cut` beside them once a design's cut gate has stopped a law (841); `cut`, among the evolving columns, counts
laws with a seed cut at its budget, which the cut gate records and which does not stop the law in 172 or 173; each
gate's own counts are in the gates box under it. A probe's time there is its median over the seeds it ran on, the
share of seeds beneath where that moves the median, and a seed's time counts every run it took, the stopped ones too.
The work left is given twice (839, `observability/work_left.py`): at least what is queued, each seed at its size's
median, and the work expected, each queued seed at its size's mean with the sizes the laws still climbing are expected
to buy, from the share of laws that went on at each size. When something looks wrong:

- **`DECISIONS_BEHIND`** (System): laws waited over ten minutes for a decision; look here first when something seems
  stuck. The proposer's heartbeat's `admission` says why it is open or closed.
- **`MEMORY_FLOOR`** is the fleet at the floor's operating point, not a fault. Held laws are counted beside stranded
  ones; a law held for a full lane is bought as it frees.
- **`SEEDS_LARGER_THAN_HEADROOM`**: the seeds waiting each ask more than the room left to them. It names the room held
  for a lane's seed (and until when), a seed too large to hold for, and what the RAM scratch relief is doing ("The
  host's memory floor", above).
- **Underfilled**: the System page's capacity verdict names the limit; the Campaigns page shows slots and queue.
- **"capacity busy" or a slow page** (1035): the System page's **Dashboard capacity** names who holds each pool of
  database slots (the viewers' 4, `GSD_DASHBOARD_DB_CONCURRENCY`; the operator's control lane 2,
  `GSD_DASHBOARD_CONTROL_CONCURRENCY`) and for how long, the dashboard's database connections (1036,
  `GSD_DASHBOARD_POOL_SIZE`, 12), the request threads, the event streams, the shared answers and each snapshot
  (kept, its slowest build, a failing one named) (`GET /api/capacity`). A hidden tab asks nothing, a browser keeps one
  stream and a viewer reads snapshots, so many open tabs cost little; the study bundle's buttons never wait behind a
  viewer. "Being gathered once" on Home is the study's first scan, run once for every page. The load a room puts on
  the dashboard, measured here: `tools/load_dashboard.py` (`docs/TOOLS.md`). Since 1039 the panel's last line is the
  dashboard measuring itself over the last hour: the API's and the web's cores, memory, answers, server errors and
  slowest route. **The soak** is no extra step: the dashboard keeps that record a minute at a time in
  `var/log/dashboard_record.jsonl` and every study bundle carries it, so a bundle made after four hours of the
  dashboard in use (tabs open, a room) is the soak, read with `tools/dashboard_soak_reading.py`.
- `failed` on Now Researching carries its reason on hover; `gap` is no result and no job.

**A law's seeds, visualized** (1117; in a box "Videos" of their own from 1150, between the class and the controls): it lists every video of the law in `video/` by its file, also a renamed or copied one. "generate for all seeds" asks for the seeds that have none; nothing is made again or written over. "play" plays all in sight. Every seed without one has its own button. ▷ visualizes it: its run is made again from its first move to its last and drawn as it goes. ◌ is on its way. ▶ plays it in a window
on the page, and ⤓ beside it downloads it. The × beside one on its way cancels it, "cancel" all that wait; each can be asked for again. In the controls, + takes one more seed of a start and "+ all" one of every start, and "× end all" ends every run of that size that waits or runs (what was saved is kept: + and "+ all" take those up again before they add a seed, and the study leaves them alone until then); from 1146 a press takes the seed that waits already, the lowest number first, and puts it at the head of the line, and asks for a new one only where none waits. A video adds no sweep: its last frame is the graph the probes read. From 1146 it goes slower where the degree distribution changes most, the first sweeps move by move, and once the last move is made it goes on for four seconds while the drawing settles. A seed whose run has not settled (a study before 200) goes on to its end first, before any other work, and is
drawn then. Every free slot makes them while any waits and its memory fits, after the seeds pressed for and before everything else; the blind draw starts nothing until the queue is empty. Each is a file in the folder's `video/`, beside `var/`, named by the law's class, its short id, N, the start and
the seed (`C200_f5b0~45b5e5ff~8f3c_N256_fcc_seed15.mp4`; `C0` where the law had no class yet). A dot's colour is how many edges its node has; the line above the plot counts them. The tick beside a start's name draws or hides it in the plots below.
**A film's thumbnail** is its last frame. Each film carries it as its cover (1126), and from 1132 the fleet also writes it into the desktop's own store of thumbnails (`~/.cache/thumbnails`), which
Dolphin reads first: a Dolphin that passes covers by shows it all the same. The store goes by a file's name, so a film you rename shows an early frame again until the folder next starts, or at once
with `uv run python tools/film_covers.py <folder>/video`, which also serves films made before 1132 or on another folder's build (a second is added to a file's time, no frame encoded again, and a
second run changes nothing). A film you renamed keeps your name (its end must stay as it was). `main.py reset` leaves `video/`. A file deleted there is gone everywhere, and can be asked for again.
Since 1155 (195): "1 for each" makes one video a start at that size, "cancel all" lets go of all that are not made yet, each start has a line of its own, and the arrow before a size folds it away.
**On a phone** (1159) the pages play a small version of each video, about a tenth of its size, so that all of a law's play at once over a phone's line; ⤢ plays the video itself and ⤓ downloads it. The dashboard makes the small ones by itself in `var/small_videos`, a few seconds of one or two cores each: those of the page a phone has open first and beside the runs, the others behind them. After the first start with this,
a folder that holds many videos has them all only after a while. Until a video's small version is there the phone plays the video itself (1160), so a law opened for the first time may load slowly; opened again some minutes later it does not. The folder can be deleted at any time and is made again.

**Videos the folder makes by itself** (1145): the Dex page's box **Even laws** lists each law of the dex whose runs from two starts or more settled on one piece in which every node has the same number of links, as a closed sheet or a lattice has. From 1150 the folder makes videos without a press only of the central law of each class,
once the dex has confirmed it: one settled seed from every start, to N=1,024; "show" plays them there, all at once and looping (1147; elsewhere, play on one plays all that stand beside it). The buttons set the share of the workers that make them (one in eight at first, off lets go of those that wait). A law comes in once the folder has written its dex with it, which it does
at least once an hour, or at once with "write the dex now". One you cancel or delete is not made again by itself.

**A run under way** (1150): a press on a running seed's bar, or on "evolving" on Home, opens its page: how its graph came to be from the first move to the last save, over and over and turning (drag it to turn it yourself, press or drag on the line under it to go to a moment), its curves, and how far it stands above the lowest energy. One button stands beside what it is doing: "stop" while it runs (it saves where it stands, and loses nothing), "start" once it is stopped (it goes on from there when its turn comes), "put to the front" while it waits (it goes before everything else, and with no worker free another run saves itself, gives up its place and goes on later). Above 4,096 nodes the graph is a still picture.

Home is the blind map (1006): in the study's view the landscape, its counts, the Top 100 and the fleet ladder's
candidates are the blind campaigns' alone, and a law the dex has classed is out of the Top 100. A campaign chosen on
the Campaigns page shows that campaign alone. Home has no filter panel and no table per start since 1008 (the
operator's word of 2026-12-08); the landscape and the Top 100 share their row whole. **The fleet's last hour**, across
the page under Workers, says who held the fleet, part by part side by side, what gave its slot up, and any
minute with a run queued and none running. Each start of a bundle's blind draw, size by size, is read by
`python3 tools/start_table.py <bundle> --measure all`.

## Sending evidence for a diagnosis

A build that needs fleet data ships a collector in `tools/` and names it here; run it and upload the zip. Each runs
from the folder whose fleet it measures, needs no arguments, writes only its zip, and prints its path last.

    uv run python tools/verify_claims.py            # what in the documents is still true; a minute
    uv run python tools/collect_calibration.py      # the calibration table, for the archive's seed; seconds
    uv run python tools/scratch_holders.py          # every folder's RAM scratch and what fills it; prints, no zip

A collector that arrives with a newer build can be copied into the running folder's `tools/`: nothing there but the
PostgreSQL helper is in the runtime fingerprint.
