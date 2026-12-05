# The next build is 962

This file names the next build and says how to make it. `tests/unit/test_next_build_is_named.py` parses its first line,
which must read exactly `# The next build is <N>`, one above `BUILD_NUMBER`.

## Where to begin: 962, one list of what runs, one definition of a seed's time and memory, and the drops

**Starting from nothing but the repository or the archive** (the operator, 2026-11-24 23:00): bring it up by
`docs/agent/ENVIRONMENT.md`, section 10. Then `docs/WHERE_WE_ARE.md`, `docs/agent/HANDOFF.md` ("In five minutes"),
this page whole, and `CLAUDE.md`'s rules for a shared repository. 871 to 961 are made; 871 to 927 are on `main`; 928
(#65) to 937 stand open, each on the one before; 938 to 961 were delivered as their archives alone (a session that
can push takes each tree onto `build-937` in turn as `build-938` to `build-961` and opens their pull requests).

**The operator's direction of 2026-12-05** (12:01, with screenshots of Home, the Dex page and a law page: "ideally
everything is as simple/consistent as possible", 187 as "stabilization+refactor+clean+consistency/less code"; 12:17,
"yes, continue", to six decisions): three builds clean, then 187 runs on the cleaned code as the stabilization study,
judged first on nothing having moved but what 961 names, the zone-edge question beside it. The six decisions: the
ladder and ring campaign dropped; the recompute press dropped; the tools of finished pilots and studies archived; the
standing controls' ladder to 1,048,576; one price of a seed's memory for the table and the push; the pages say class
and zone. 961 made the one deliberate change of the round (one reading of a law at a size, `dex_groups.ONE_READING`)
and fixed two faults that cost a law. 186 is closed (13:04). The files the next builds read: dex 186 of 00:16Z (187's
record), 186's last bundle of 11:57Z, dex 185 of the 4th at 07:55Z.

## The plan for 962 to 966

The numbers go in the order the builds are made; the order is what each waits on. The operator's files do not carry
over between sessions: ask for them again by name (asking for a bundle is fine; never ask them to run a command).
Each build also takes the operator's points of its day first. Every removal is listed in the notes with its reader
search (`grep` of the name over the code, the tests, the pages and the docs).

**962: one list of what runs, one definition of a seed's time and memory, one push list, and the drops.** The code
half of the cleaning:
- **One list of what runs**: Home and the Dex page list the same campaigns from one function, the read-in, the zones,
  the push and the standing controls alike (12:01: Home left out campaign 9, the standing controls, and the push
  showed only on the Dex page under "pushing and leftovers": "why is it even a different section??"); that section
  goes.
- **One definition of a seed's time and memory**, the push table's (`push.counted`, `push.seed_windows`): the Dex
  page's working table, the system pages' peaks and the Top page read it, or the notes say why not; and one price of a
  seed's memory for the table and the reach (`depth_reach.price`).
- **One push list**: what the push holds, runs and waits on, one list that Home, the Dex page and the law page read.
- **The pages on 961's reading**: the law page's readings and charts (`services/api/readings_route.py`,
  `law_elsewhere.py`, the law route of `services/api/main.py`) and the every-chain report's scores
  (`reporting/every_chain_report.law_scores`) read `dex_groups.rows_of` (961's notes, "Left for 962 and 963").
- **The drops**: the ladder and ring campaign (the starts `ladder` and `ring` beside the read-in, the Dex page's
  counter of new starts beside the read-in, what makes them); the recompute press; the Top page's boxes' live hosts
  in `app.js` (`topPushed`, `topLaw`, `topClasses`); the landscape's count of the proposer's exposures
  (`landscape_worker`'s `proposal_exposures` query, `overview`'s `dimension_landscape`, shown nowhere since 958;
  `research/landscape_audit.py` reads them); "batches" on the pages (951 left 220 places of text and 470 in the
  smoke harness); the seed looked up by its identity (950).
- **The tools of finished pilots and studies archived**: of `tools/`'s 124, 47 were last named in a build's notes
  before 900 and 41 in none; each goes to `tools/archive/` with its tests once a search shows that nothing the gate,
  `docs/OPERATIONS.md` or the bundle readers below run reads it.
- **The standing controls' ladder** to 1,048,576 (from 4,194,304); **class and zone** the pages' only words for what
  groups laws and where.
**Acceptance (962)**: `tools/outputs_of_a_law.py --against` 0 changed, no frozen source touched, the lines removed
counted, the full lane no slower.

**963: the schema, the docs and the gate.** A consolidation (the notes' type says so); its schema changes start only
in a new folder, which 187 is. The old tables beside the rows of 947 (each reader moved to the rows, a table nothing
reads dropped); the view `readings`, which reads `{d_s,value}` where a measurement keeps the chain from empty's own as
`{d_s,d_s}` (`d_V_window`, `d_B`, `d_w`), so no row of the empty start carries a dimension; the view `rung_readings`,
which has no row for 2,072 of 186's 4,393 rungs of campaign 11 (959's notes); `landscape_band`'s path for a point
with no law score; report 22's buckets beside the law score; what nothing calls. The long pages carry their eras:
`docs/HISTORY.md` (259 KB), `docs/ARCHITECTURE.md` (238 KB), `docs/TOOLS.md` (118 KB), `docs/LESSONS.md` (92 KB),
`docs/ROADMAP.md` (70 KB, its "Planned builds" a list of what was made): the past moved to one archive page each,
linked, today's part kept; the questions for the operator pruned to the open ones, the answered moved to
`docs/HISTORY.md`; the read-first set under 100,000 bytes. The gate takes 24 minutes: read `tools/test_suite.py`'s
timings and cut the slowest duplicates. Measure the census's ceiling at 4,194,304 on the host if a push has read a
law there (960 counts to 1,048,576). **Acceptance (963)**: no behaviour moves; every cross-reference resolves; the
full lane.

**964: 187 started, the stabilization study.** Waits on 962 and 963 and the operator's word that the cleaning is
done. A new folder; 187's design (`study_187_design.json`, 935's, renumbered at 952) as committed; its record **dex
186 of 00:16Z**, `dex_186_2026-12-05T00-16-12Z` (taken before the presses), in the new folder's `import/` (the
recipe: `docs/OPERATIONS.md`, the paragraph on starting study 187). Its criterion's third version, written and
committed before it starts: first, nothing moved, every law's class and every zone of the record read again as the
record holds them but the laws 961's notes name (the one reading: 19 laws of 186's read-in, nine of them zones'
centres), each said apart; then the zone-edge question of `study_187_criterion_2.json` beside it (is an edge of a zone
the law's or the seeds'?), its predictions' bands unmoved unless the one reading moves what they read. Before the
operator starts it: `python3 tools/study_187_reading.py <186's last bundle, of 11:57Z> --recorded <that dex>` runs end to
end (a dry run; every prediction "not yet" or read). No ladder and ring beside the read-in. Once 187's read-in and
second size are done, a bundle, read as progress.

**965: 187 judged whole.** On the first bundle after its zoning says done, or 16 hours after its second size began
(the criterion's `passes`): `tools/study_187_reading.py <bundle> --recorded <dex 186 of 00:16Z>`, one plain sentence
first on each question: did the cleaning move anything but what 961 names, and is an edge of a zone the law's or the
seeds'? A map drawn on three seeds stands if the edges hold; if they fail where 186 held 185's, zones are drawn from
six seeds or more. Commit its judged reading as 959 commits 186's.

**966: the run without a dex, designed.** The first test of the study as an instrument that finds: the contender
build, a fresh folder, no dex read in, the blind draw and the zoning from nothing. Its question: does a study that
starts from nothing reach the classes and zones the dex holds, and at what cost? Its criterion written and committed
before it runs, its numbers from 186 and 187 (which of 187's zones, how many laws drawn before the first, the
core-hours). Then the replications (papers 1 to 3 of `docs/RESEARCH_METHOD.md`, "The papers read", by
`tools/replication.py`, each criterion committed before its run) and the short paper's draft
(`docs/paper/GSD_PAPER.md` on what 185 to 187 and the replications show) follow, and the next handover.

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
