# The next build is 959

This file names the next build and says how to make it. `tests/unit/test_next_build_is_named.py` parses its first line,
which must read exactly `# The next build is <N>`, one above `BUILD_NUMBER`.

## Where to begin: 959, 186 judged whole

**Starting from nothing but the repository or the archive** (the operator, 2026-11-24 23:00): bring it up by
`docs/agent/ENVIRONMENT.md`, section 10. Then `docs/WHERE_WE_ARE.md`, `docs/agent/HANDOFF.md` ("In five minutes"),
this page whole, and `CLAUDE.md`'s rules for a shared repository. 871 to 958 are made; `main` holds 953 (#90,
merged 2026-12-04); 954 to 958 stand as pull requests from `build-954` to `build-958`, each on the one before, the
operator's to merge in that order (opened 2026-12-05).

**958 is a handover** (the operator, 2026-12-04 21:46: "plan the coming 8 builds from here [...] so that the next
agent can do all the remaining work when given just the archive"). Its notes (`docs/build_notes/BUILD958_NOTES.md`)
hold the last reading of 186 made with the session's context: on 186's bundle of 17:24Z and dex of 10:00Z, against
185's bundle and **the dex 185 that 186 read in, dex_185_2026-12-04T07-55-10Z** (not the record's of the 3rd at
14:46Z that the criterion names: 186's `focus.json` register says so), every start apart at 4,096 has a cause and no
science moved. The plan below is 959 to 966; each build also takes the operator's points of its day first.

## The plan for 959 to 966

The numbers go in the order the builds are made; the order is what each waits on. The operator's files do not carry
over between sessions: ask for them again by name (asking for a bundle is fine; never ask them to run a command).

**959: 186 judged whole.** Waits on 186's bundle and dex taken before either press of the Dex page (958 asked the
operator for that order: the presses add runs the proof reading must not hold), with 185's bundle
(`study_185_2026-12-03T14-43-59Z`, 77 MB) and dex 185 of 2026-12-04 07:55Z, both sent again.

1. `python3 tools/study_compare.py <186's bundle> --dex <186's dex> --was <185's bundle> --was-dex <dex 185 of
   07:55Z> --json <dir>/compare.json` (contract `gsd-study-compare-5`, criterion `study_186_criterion_3.json`). On
   958's progress reading it said: P1 holds (27,148 chains to the bit); P2 fails, 2,371 of 2,520 starts' numbers
   the same and all 149 apart caused (86 starts of 14 laws read here on shorter chains than the record, 8 of 1 law
   whose dex 185 number is one seed's, 55 of 7 laws dex 185 holds from another study's run, 0 otherwise); P3 fails
   on 8 laws, all read on shorter chains (107 so read); P4 holds (294 of 295, the one decided under 942's price);
   P5 holds (14 of 14 centres, 58 edges in the very bracket). The last bundle has more: 27 zones mapped, a blind
   draw further on, and the Dex page said "20 read otherwise than the dex recorded, 11 beyond the probes' tolerance"
   at 21:40 local, so P3's count will grow: give each its cause.
2. The criterion's `what_follows`: a failing prediction is named law by law, "found by running the failing seed";
   nothing is excused. For the laws read on shorter chains (P2's `laws_by_cause` in the JSON names them all):
   `python3 tools/proof_rehearsal.py <dex 185 of 07:55Z> --law <id> [--law <id> ...] --json <dir>/rehearsal.json`
   runs each one's recorded seeds on this build, the record's longer chain included (958 found 13 of the 14 runnable from that dex: 143 runs, 2,413 s as recorded,
   eleven of them the record's 128-sweep chain at 4,096; the tool says which named law it cannot run and why). Every
   run to the bit says no build moved them; a run apart is bisected over 945 to 952 on that seed. For the 7 laws dex
   185 holds from older studies (176, 181, 182) and the one-seed law: say which run its number in dex 185 is of; P2
   covers only laws "both read at 4,096 on seeds 0 to 2".
3. One plain sentence first: whether the overhaul moved any science. Commit the judged comparison as a reading of
   its own (`graph_scale_dynamics/resources/readings/study_186_judged.json`, a line in
   `tests/fixtures/committed_readings.json`, named in the notes).
4. Beside it: the 12 lucky hits of 21:40 (S186-Z9-G22 read 3.00 from its random start at 4,096 and was pushed to
   16,384; what each reads there, said first if any keeps a d above 1 from empty or random); and, if the operator
   pushed S186-C5-G16 to 65,536 (958's answer on the Einstein band), its band (expected the fifth: the bcc lattice it
   leaves alone settles all four between 16,384 and 65,536 in the calibration table).

**Acceptance (959)**: 186's verdict in one sentence; every failing prediction with its cause, law by law; the shorter
chains' seeds run again to the bit or the build that moves them named; the judged reading committed; the full lane.

**960: the new starts and the recompute, read.** Waits on a dex and a bundle of 186's folder once both presses are
done (the Dex page's two lines say so). The two have never run on a host.

1. The recompute (`operations/recompute.py`): the Dex page's line should say no reading left with the chain from
   empty alone; each one left, why (a seed the host cannot fit, the push's ceiling of 1,048,576, a law not held
   here). In the dex, a law's `starts_to_n` (`operations/dex_law.py`) should reach its deepest size.
2. Nothing run twice: the push counts a run another campaign made under the same execution
   (`operations/kept_runs.py`), so the read-in's sizes should not run again. Where the record ran a longer chain
   than the push's design (the 107 laws of P3's count), check whether the push ran that size again at its own
   length: if so two readings of one size stand, and the push must take the record's length as the read-in does
   since 955 (`dex_groups.longer_first`, `dex_check.buy_longer`). Fix it in this build if so.
3. The ladder and the ring beside the read-in (`operations/beside.py`, a campaign of kind `beside`, in no study's
   list): what each law reads from them at 4,096 (and 16,384 where taken); any law whose words from the ladder or
   the ring differ from its eight starts' is the finding; their readings in the dex and on the law page.
4. The law page as the operator asked on 2026-12-04 15:30: a dex law opened from the Top page draws every start to
   its deepest size, this folder's solid. Check three laws of different depth.

**Acceptance (960)**: the recompute's count at zero or each reading left with its reason; nothing run twice, or the
fault fixed; the new starts' words said; the law pages to the deepest size; the full lane.

**961: study 187 started, read so far.** Waits on the host: 186's folder is closed once 960's files are taken.
187's design (`study_187_design.json`, 935's, renumbered at 952) and its second criterion (`study_187_criterion_2.json`,
957, read against "the dex 186 writes") stand as committed; its record is **186's dex of 959** (taken before the
presses): say so to the operator, and that dex goes into the new folder's `import/` (the recipe: `docs/OPERATIONS.md`,
the paragraph on starting study 187). Before they start it: `python3 tools/study_187_reading.py <186's last bundle> --recorded <that dex>`
runs end to end (a dry run on 186's own bundle; every prediction "not yet" or read). In the final dex the zones 186
searched carry its own edges (`register.py` writes a zone's edges from this folder's search; `mapped_in` names the
study that first mapped it, 178 to 184 at 10:00Z, which is not a fault). Once 187's read-in and second size are done,
a bundle: P1, P2 and P10 (the dex's campaign on seeds 0 to 2, every other on seeds from 3) said as a progress reading.
Then the ladder and ring beside 187's read-in, on a press, so its zones stay classes of eight words.

**962: 187 judged whole.** On the first bundle after its zoning says done, or 16 hours after its second size began
(the criterion's `passes`): `tools/study_187_reading.py <bundle> --recorded <186's dex of 959>`, P1 to P11, one
plain sentence first on its question: is an edge of a zone the law's or the seeds'? A pass: a map drawn on three
seeds stands; P11 failing with 186 holding 185's edges: zones are drawn from six seeds or more. Commit its judged
reading as 959 commits 186's.

**963: the cleaning round, the code** (the operator asked on 2026-12-04 15:15, "another major deep cleaning/restructure
round"). It may be made while 187 runs; it is not applied to 187's folder without their word. Scope it first from
`docs/agent/INVENTORY.md` and `docs/agent/OVERHAUL.md` ("What was made", the column "left"), then remove what nothing
reads, each removal with its reader search in the notes. Known now: `app.js`'s live hosts name the Top page's boxes
956 took out (`topPushed`, `topLaw`, `topClasses`); the landscape still counts the proposer's exposures
(`landscape_worker`'s `proposal_exposures` query, `overview`'s `dimension_landscape`), shown nowhere since 958, though
`research/landscape_audit.py` reads the exposures; "batches" on the pages (951 left 220 places of text and 470 in the
smoke harness); the seed looked up by its identity (950 left it); the old tables beside the rows of 947 (move each
reader to the rows, drop a table nothing reads: a schema change, so a new folder); `landscape_band`'s path for a point
with no law score; report 22's buckets beside the law score. **Acceptance (963)**: `tools/outputs_of_a_law.py --against`
0 changed, no frozen source touched, the lines removed counted, the full lane no slower.

**964: the cleaning round, the pages and the gate.** A consolidation (the notes' type says so). The long pages carry
their eras: `docs/HISTORY.md` (259 KB), `docs/ARCHITECTURE.md` (238 KB), `docs/TOOLS.md` (118 KB), `docs/LESSONS.md`
(92 KB), `docs/ROADMAP.md` (70 KB, its "Planned builds" a list of what was made): the past moved to one archive page
each, linked, today's part kept; the questions for the operator pruned to the open ones, the answered moved to
`docs/HISTORY.md`. The read-first set was at 119,380 of its 120,000 bytes before 958 took `docs/agent/ZONE_MAP.md`
out of it: keep it under 100,000. The gate takes 25 minutes: read `tools/test_suite.py`'s timings and cut the
slowest duplicates. **Acceptance (964)**: no behaviour moves; every cross-reference resolves; the full lane.

**965: the replications on the lean pipeline.** Papers 1 to 3 of `docs/RESEARCH_METHOD.md`, "The papers read"
(Kelly, Trugenberger and Biancalana 2019 and 2020; Conrady 2010; quantum graphity, Konopka, Markopoulou and Severini
2008), run again on the final probes by `tools/replication.py` (`docs/OPERATIONS.md`, "The replication programme"),
each criterion written fresh and committed before its run (their readings were left at 829). Sandbox-sized where it
can be, the rest a design for the host. **Acceptance (965)**: each paper's criterion committed first, then judged.

**966: the short paper's draft, and the next handover.** `docs/paper/GSD_PAPER.md` on what 185 to 187 and the
replications show: the instrument on known answers, runs reproduced to the bit across the overhaul (186), what the
dex holds (no law makes a space from empty or random; most keep a lattice they are given), the trap from empty (945),
edges the law's or the seeds' (187); the letters to the replicated papers' authors drafted, the operator's to send.
Then the question that decides the next studies, put to the operator with a design: replica exchange or a graph
grown node by node, since no run of P1 from empty reaches its lattice (945's reading C; `docs/ROADMAP.md`, "Still
open from before 886", item 1). The handover: this page rewritten for the builds after it.

**Standing, any build**: each build goes up as its branch `build-<N>` and a pull request against `main`, on the one
before while that one stands open (`CLAUDE.md`, "Several workers, one repository"; opened through the REST API,
`gh api repos/Atyzze/GSD/pulls`, as GraphQL is closed to these sessions); the operator's points of a day
come before the plan; a study is never read on another criterion than the one committed before its run.

## Reading a study's bundle

The readers, in this order, each taking the `.tar.zst` or its folder; copy the bundle out of the uploads first
(`/mnt/user-data/uploads/`, its name prefixed with an id, `.tar.zst` sometimes written `_tar.zst`). A campaign that is
not **done** or **at its law budget** is said first: the reading is then a progress reading, its predictions reported
and not judged (`docs/OPERATIONS.md`, "Reading what the operator sends"). 171's numbers are in 838's notes and 172's
in 839's, 173's predictions in `study_173_criterion.json`; no bundle is in the tree.

    python3 tools/read_bundle.py <bundle>                                   # the first look: build, campaigns, laws
    python3 tools/catalogue_reading.py <bundle> --md <dir>/kinds.md        # every law's kind, the score in force
    python3 tools/study_173_reading.py <bundle>                             # 173's criterion, P1 to P12 (46 s)
    python3 tools/study_172_reading.py <bundle>                             # 172's criterion, R1 to R7 (30 s)
    python3 tools/replay_bundle.py <bundle>                                 # every decision replayed (13 s)
    python3 tools/counters_reading.py <bundle>                              # C1 to C3 (24 s)
    python3 tools/lattice_cost.py <bundle>                                  # the lattice starts above 4,096 (842)
    python3 tools/cap_reading.py <bundle>                                   # what a lower cap would cut (6 s)
    python3 tools/gate_variants.py <bundle>                                 # the fact gates on 1 and 4 sizes, the die
    python3 tools/budget_reading.py <bundle> --md <dir>/budgets.md          # seeds cut, laws stopped, by size
    python3 tools/bundle_growth.py <bundle> --json <dir>/growth.json --md <dir>/growth.md   # what grows (2 min)
    python3 tools/design_on_a_bundle.py <bundle> --design 173                # 173's rules on it, its predictions (12 s)

From 951 a bundle's `tables/` also holds the rows (`readings`, `rung_readings`, `zones`, `zone_edges`, `classes`,
`law_class`, `outcomes`; `tables/README.json` names each), read as rows with no nested JSON to undo.

Then "The pilots" of `docs/OPERATIONS.md`: `pilot_reading.py` and `disordered_reading.py bundle` on the unpacked
folder, `study_baseline.py`, `fleet_reading.py`, `starts_bundle.py`, `score_list.py`. In a clone, copy the tree's
`calibration/probe_calibration.json` first: without the table `pilot_reading.py` calls every scorer irregular. Where
the engine cannot be compiled, `uv sync --frozen --extra dev --no-install-package gsd-engine-rs` runs every reader.
The readers that held every decision (1 GB at 2,500 laws, about 38 GB at 100,000) read them from a disk index since
842 (`tools/decision_index.py`): about 150 to 300 MB at 2,500 laws, flat with the study's size. What still grows with
a batch is a reader of report 28 or of the chains table read whole, one campaign at a time (`cap_reading.py`,
`budget_reading.py`, about 500 MB at 2,500 laws, so about 2 GB at a batch of 10,000), within the host's room.

A pilot's reading goes into the build's notes and its delivery's first lines, and nothing of it into `docs/readings/`.
Say first, in one plain sentence, how the study stands against its criterion; then the choices, each with its numbers,
the recommended one first with its cost.

**The rules a build keeps**: no schema change without need (`init_db` holds a folder to the schema's checksum); every
build says which outputs move (`python3 tools/outputs_of_a_law.py --write <file>` on the untouched tree, `--against
<file>` after); nothing under `decisions/`, `scaleflow/`, `measurements/`, `engine/` or `engine_rs/` moves without
saying why; the lock holds: no file of the table's key changes without the operator's word
(`docs/agent/HANDOFF.md`, "The instrument on known answers"). The fleet ladder carries a mouse-over on its headers only,
one fixed line each (787); a new number goes into a cell or a header's line.

## The road from here

The plan above; what each part of the tree does, `docs/ARCHITECTURE.md`; the overhaul's design and what it left,
`docs/agent/OVERHAUL.md`; the zone map's protocol, `docs/agent/ZONE_MAP.md`; the older plan's steps, `docs/ROADMAP.md`,
"Planned builds, in order".

* **What went wrong, so it is not repeated** (`docs/LESSONS.md`, "What not to do, in short" and the sessions'
  sections). The ones that cost a release: a thing said of the code before the code was read; a turn ended on a
  request to go on; a file created as root in the tree or under `/dev/shm/gsd-claude` (`chown -R claude:claude`
  both before a lane; the PostgreSQL lane runs only as `claude`); an edit in the tree while a lane runs (edit in a
  clone); a docstring or a `zip` without `strict=`; a new file not yet `git add`ed, which `tools/package_release.py`
  leaves out; a wait outside a call (the sandbox runs only while a call is open). The operator is "they" in every
  tracked text (`tests/contract/test_the_operator_is_they.py`), and no code or test line carries a rule with its
  author and date. A script of your own that imports the package reads the installed tree, not your clone, unless
  it puts the clone first on its path (958).
* **Before an engine is touched**: `tools/outputs_of_a_law.py --write` on the untouched tree, and the Boltzmann known
  answer read again after (`docs/ARCHITECTURE.md`, "The engines"); it takes 25 minutes of two cores, and nothing else
  may install an engine into the venv while it runs. The sandbox's clock stops between calls: a detached run moves
  only while a call is open.

## Known blockers

The full list is `docs/ARCHITECTURE.md`, "The blockers: where the tree has no room". Those a bundle's reading or a
sandbox tool meets: a reader is a tool of its own beside the others, never more of report 28; a reader
that reads report 28 whole holds one campaign's at a time (45 to 200 MB of JSON each). The sandbox has about 7 GB and two cores: an analysis that needs 32 GiB is
measured at smaller sizes or under a limit and its growth read, never run to the host's ceiling. The readings'
blocker is the bundles: the tree holds none, and only the operator can send them. The readings from before 169 are
not in the tree; one is read again only from the readings archive sent beside the build that took it out (from
`GSD_readings_archive_714.tar.zst` on), and never as a reference.

## Before anything

Bring the environment up detached: `docs/agent/ENVIRONMENT.md`, section 10, is the cold start in order, and the
bring-up script does its steps: `setsid nohup ./tools/prepare_environment.sh >
prepare.log 2>&1 < /dev/null &` as root, about three minutes on a warm cache; `--check` says which steps are done. The
trap that costs most time: **the sandbox pauses between tool calls**, so wait for a detached lane or release inside a
call.

## How to make a build

1. Make the change. Keep to the tree's conventions: no comment or docstring in the code (names say what the code does;
   why goes in the .md files: `docs/ARCHITECTURE.md` for how a part works, `docs/TOOLS.md` for a tool, the build's
   notes for why it changed; `tests/contract/test_the_code_carries_no_comments.py` holds it), tests that run the code
   rather than read its text, and a guard that fires is usually right.
2. If a frozen source changed, re-anchor: `python3 tools/science_freeze.py --write`. **The estimator and its import
   closure are not edited** without the operator's word (the table's key). A build that moves
   `tests/fixtures/committed_readings.json` names it in its notes, or the release refuses. After a new seed: `python3
   tools/calibrate_margins.py --write`, `python3 tools/finite_size_tolerance.py --write`, the fits' rows written into
   the shipped spec's `engine.policy.finite_size_fits`, and the freeze again. If `engine_rs/src` changed, bump the crate
   version in `engine_rs/Cargo.toml`, `engine_rs/pyproject.toml`, `engine_rs/Cargo.lock` and the `gsd-engine-rs` entry
   of `uv.lock` together, and run `tools/build_engine.sh` before any lane. If a size-ratchet bound moved, move the code
   or raise the bound deliberately and say so in the notes: both are allowed, silence is not.
3. Write the build's notes as `docs/build_notes/BUILD<N>_NOTES.md`. They open with a `**Type: ...` line, "consolidation"
   in it only for a build that changes no behaviour (`tests/unit/test_build_cadence.py`), and end with a `##
   Verification` heading whose line is the literal token `GATE_RESULT`; the packager replaces it with the full-lane
   result. Anywhere else in the notes the token is written in backticks, which the packager leaves alone.
4. Update `docs/ROADMAP.md` (what is done leaves it; a consolidation comes when one is needed, on no schedule),
   and rewrite `docs/agent/HANDOFF.md`
   and `docs/WHERE_WE_ARE.md` for the build. The handoff is what is true now. `docs/WHERE_WE_ARE.md` is one page of at
   most 90 lines in the operator's words (`tests/unit/test_where_we_are_is_current.py`), and its findings move only
   with `docs/readings/findings.json` and `docs/RESEARCH_METHOD.md` (`tests/unit/test_the_findings_manifest.py`). The
   read-first set stays under 30k tokens (`tests/unit/test_the_read_first_set_is_small.py`), the newest notes among
   it: a fact goes to its home (`docs/agent/HANDOFF.md`, "Where everything else lives"), a list to the file that holds
   it, not into the pages read first.
5. **Rewrite this file for the build after**, its first line exactly `# The next build is <N>`.
6. Commit, then run the gate **detached** (22 to 24 minutes on two cores, the PostgreSQL lane beside the rest; a
   foreground call is cut off). The gate prints only each lane's tail: `PYTEST_ADDOPTS="-rf --tb=line"` in the lane's or
   the release's script puts every failure's name in that tail. A small fix may take the fast lane, `package_release.py
   --fast`: the tests that touch what changed since the last build's record of its files
   (`tests/fixtures/build_files.json`) and the release's own checks; refused for a frozen source, the schema or the
   engine, and for two releases in a row; `tools/gate.py fast` runs it alone. By `docs/agent/ENVIRONMENT.md`, section 10
   (a script that sources the prefix file, started from root with `su claude`):

```
setsid nohup python3 tools/package_release.py --output <dir> > release.log 2>&1 < /dev/null &
```

   An interrupted release is recovered on the next run (the journal puts the tree back and spends no number), but it
   costs a full run, so detach it.
7. The gate refuses the release if any test fails and reverts `BUILD_NUMBER`. That is the system working; read the
   failure, fix the cause rather than the test, and run it again. Build every replacement in memory, assert every
   anchor, then write all files; anchor on structure (a heading, a numbered item's prefix), not on last build's prose.

**The archive the gate writes is the delivery, and the only one**: never a patch, a tar you made, or edits to apply by
hand. If the gate will not run, fix what stops it. Before the gate, every file you created is owned by the user that
runs it (a file owned by another user fails at `stamp_gate_result`, after the whole lane).

**Then open a pull request with what the gate passed** against `main` of `github.com/Atyzze/GSD`, which is public
(the operator, 2026-11-24 19:22: "create a pull request, and test it too, and when all approved, let me click the
final merge button myself"; `CLAUDE.md`, "Several workers, one repository"): the released commit on a branch of your
own, one commit `Build <N>`, its description the notes' opening, what moved and what the operator decides. Fetch
`main` first and rebase onto it: other workers deliver to the same repository and the operator edits on GitHub too
(the README's opening, 2026-11-24), so anything of theirs since the last build is taken into the tree before the gate
runs. From this sandbox the pull request is opened by the REST call, `gh pr create` being refused
(`docs/agent/ENVIRONMENT.md`, section 10, step 14). If `main` has moved past your number before the merge, renumber and run the gate again. Nothing is pushed to
`main` and nothing is force-pushed; the operator's merge is the release.

The tests that read a build's number (`tests/unit/test_next_build_is_named.py`, `test_build_identity.py`,
`test_where_we_are_is_current.py`, `test_claim_ledger.py`, `test_build_cadence.py`) accept the documents naming either
the tree's build or the one being made, so a local lane is green between releases and a page left a build behind
still fails.

## What not to do

`docs/LESSONS.md` is the list, with the cases behind each. The three that cost most often: do not ask the operator to
run a query or a command of your own (what the database holds belongs in the bundle); do not ship a fix for a fault
you have not measured; and do not change scoring or decision semantics in a build about something else.
