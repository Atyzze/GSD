# The next build is 984

This file names the next build and says how to make it. `tests/unit/test_next_build_is_named.py` parses its first line,
which must read exactly `# The next build is <N>`, one above `BUILD_NUMBER`.

## Where to begin: 984, which the operator names

**Starting from nothing but the repository or the archive** (the operator, 2026-11-24 23:00; again 2026-12-05 21:37
and 23:26: "the handover build for this convo/context, so a new agent knows where we're at and whats running"):
bring it up by `docs/agent/ENVIRONMENT.md`, section 10. Then `docs/WHERE_WE_ARE.md`, `docs/agent/HANDOFF.md` ("In
five minutes"), this page whole, `docs/agent/STUDY_187_READING.md` whole, and `CLAUDE.md`'s rules for a shared
repository. 871 to 970 are made and on `main` (959 to 970 merged together on 2026-12-06, one commit a build); a
session from an archive compares its pages with `main` before it writes what GitHub holds. **971 to 982 were another
context's candidates**, never gated; **983 repairs them and passed the gate**, so `GSD983` holds all thirteen
(`docs/build_notes/BUILD983_NOTES.md`).

**What is running** (last known 2026-12-05 23:30 local; nothing newer came with 971 to 983). **Study 187 runs on build 969** on the operator's host, in
`/data/projects/GSD/187/main`, since 22:07:17Z, with `dex_186_2026-12-05T09-49-33Z` read in. It is its second start:
the first, on 968, stood still (969's notes). Its bundle of 22:15Z, eight minutes in, reads as it should: the verify
campaign (10) running on every worker, the step never failed, nothing judged yet; at 22:27Z the Dex page showed the
first zone verified to the bit and the last size of the verify 38% done. Its criterion is
`study_187_criterion_4.json`. Neither 970 nor 983 is in the running folder; 983 goes into a folder only with every
service of it at once (its notes).

**The first message of a new session**: ask how 187 stands (which phase the Dex page shows, whether anything stands
still) and for four files by name (the tree holds none): 187's newest bundle, the dex its folder writes,
`dex_186_2026-12-05T09-49-33Z` and `study_186_2026-12-05T11-57-10Z`. Read the bundle before anything else
(`docs/agent/STUDY_187_READING.md`): 187 takes paths no study took before (its second size on seed 3, its zone
search on seeds 3 to 5), and none of those was rehearsed.

## The plan from 984

The numbers go in the order the builds are made; the order is what each waits on. The operator's files do not carry
over between sessions: ask for them again by name (asking for a bundle is fine; never ask them to run a command).
Each build also takes the operator's points of its day first, and 187's bundles are read as they come, whatever the
build in hand: a progress reading needs no build. The plan was written at 970 as 971 to 974; 971 to 983 went
elsewhere, so each part below takes the next number when it is made.

**984 is the operator's to name, between two**: (a) the three faults the review of 970 put first and no build has
touched (a malformed string that makes the C engine free a pointer it never set, `engine_c/value.c`; the Rust door
`gsd_engine_call`, which catches no panic, a frozen source; the admin's passphrase, four characters and never
throttled, `services/api/admin_link.py`); (b) the pass below. The review advised (a) first; ask before either.

**The pass for what is said or made twice** (planned as 971; the operator, 2026-12-05 23:29, on the Dex page listing the same
eleven laws twice: "I reaaaaally feel like doing a deep pass to check for general redundancy like this and spot other
inconsistencies where we've bolted together parts that can instead be unified as a whole, better"). In this order:

1. **The inventory, before any change.** Walk every page against a running study (187's bundle, the operator's
   screenshots) and the code behind it, and list each fact shown twice and each thing defined in more than one
   place, with its homes and the one home proposed. Send the operator the list, the page items with a picture in
   words of before and after: what they see is theirs to decide.
2. **What is already known**, to start the list:
   - the Dex page's "Working now": a table by law and, under it, "each run under way", the same rows whenever each
     law has one run (the operator's case); and the same counts said in the phase table, the cards and the line
     under them ("125 of 341 laws run here" three times);
   - **a focus campaign's part is known in six places**, and 187 stood still because one letter was missing from
     three of them: `modes.ZONE_PARTS`, `work_groups` (`ZONE_PARTS`, `VERIFY_PART`, `tier_of` and the same order
     again as SQL, `TIER_SQL`), `zone_search.OWNED`, `zone_live.roles_of`, `app.js` (`CAMPAIGN_ROLE`, `LAW_GROUPS`),
     `observability/study_hours.NAMES`. One table of parts (mode, tier, owner, role, the page's word) that each reads;
   - three views of the work under way, each with its own rows: Home's "Now researching", the Dex page's "Working
     now", the Top page;
   - the readers stacked on one another (`study_187_reading` on 185's on 184's: `B.B.B.second_of`), each with
     bands as constants beside the criterion that states them;
   - two comparisons of rung readings (`study_compare.rungs`, the first reading listed; `study_187_reading.
     rung_readings`, any);
   - names from before 967 that bundles still carry (`depth_now`, `depth_done`, `depths`, the plan's `depth`, group
     D; the views `batches` and `batch_laws`);
   - the dex check and the grouping each on a clock of 60 seconds of its own, so a phase can wait a minute for the
     next (970 took the largest such wait out, the verify behind three laws);
   - an event written again for a fact already said: 187's `focus.json` holds "cannot_run" for one law three times
     in five minutes.
3. **Then unify, a small build at a time**, the pages first (cheap, seen at once), then the table of parts. Each
   says which outputs move (none should), and any that touches what the fleet may run is started once in the
   sandbox (`docs/agent/ENVIRONMENT.md`, section 9) before it is delivered.
**Acceptance**: the inventory sent and answered; what is unified has one home and a test that fails when a
second appears; no output of a law moves; the full lane. None of the list above is among what 971 to 983 merged
(`tests/contract/test_what_was_merged_has_one_home.py`).

**187 judged whole** (planned as 972). Waits on the first bundle and dex after its zoning says done, or 16 hours after its
second size began; if they come first, this comes first. Everything it needs is in
`docs/agent/STUDY_187_READING.md`. `--judged` writes `graph_scale_dynamics/resources/readings/study_187_judged.json`,
pinned and held by a test as 186's is. **Acceptance**: the judged reading committed, by the fourth criterion
and no other; S1 to S3 said first; every law S3 does not judge named with its cause; a failure read before it is
believed; the full lane.

**What a dex records of a zone, on the operator's word** (planned as 973). A dex keeps a zone's first mapping (958 saw it for
186's P5, 968 for 187's P11): 45 of the 50 zones dex 186 records edges for carry the edges of studies 178 to 184,
and on the same seeds 185 and 186 each found about 45% of those elsewhere while 186 found all 73 of 185's own.
Whether the dex records the latest search, both, or stays as it is, is theirs to say, with 187's P11 in hand.

**The run without a dex, designed** (planned as 974). A fresh folder, no dex read in, the blind draw and the zoning from
nothing: does a study that starts from nothing reach the classes and zones the dex holds, and at what cost? Its
criterion committed before it runs, its numbers from 186 and 187, its reader run dry on the study before it (968)
and the study itself started once in the sandbox (969). Then the replications (`docs/RESEARCH_METHOD.md`, "The
papers read", by `tools/replication.py`) and the short paper's draft (`docs/paper/GSD_PAPER.md`).

**Standing, any build**: each build goes up as its branch `build-<N>` and a pull request against `main` once its
gate passes ("How to make a build"; the operator, 2026-11-29 12:56: "push them to github too when finished a build,
so that I can merge it"); the operator's points of a day come before the plan; a study is never read on another
criterion than the one committed before its run. The gate's time is not cut yet (966's notes: run each lane by
itself with pytest's `--durations` first).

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
