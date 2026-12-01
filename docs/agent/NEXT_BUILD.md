# The next build is 919

This file names the next build and says how to make it. `tests/unit/test_next_build_is_named.py` parses its first line,
which must read exactly `# The next build is <N>`, one above `BUILD_NUMBER`.

## Where to begin: study 183's next bundle, then the builds in order

**Starting from nothing but the repository or the archive** (the operator, 2026-11-24 23:00): bring it up by
`docs/agent/ENVIRONMENT.md`, section 10. Then `docs/WHERE_WE_ARE.md`, `docs/agent/HANDOFF.md` ("In five minutes"),
`docs/agent/ZONE_MAP.md` and this page, in that order, and `CLAUDE.md`'s rules for a shared repository. 871 to 918
are made (`docs/build_notes/`); 871 to 917 are on `main` (#18 to #54); 918's pull request is the next: branch from
`main` once it is merged, or work from 918's archive.

**Study 183 runs on 916** on the operator's host since 2026-12-01 13:45 local. Its first bundle (13:53Z, 68 minutes
in) is read in 918's notes: not judged yet. Ask for its next bundle and dex if none came with the request, and
read it before anything is built:

    python3 tools/study_183_reading.py <bundle>      # P1 to P8, each holding, failing or not yet
    python3 tools/schemes_compared.py <bundle>       # the bundle under every scheme, no run
    python3 tools/dex.py register <dex>              # the dex as zones: status, readings by size, classes found
    python3 tools/read_bundle.py <bundle>            # build, campaigns, laws

Study 184 is designed from 183's last bundle and dex, not before (`docs/ROADMAP.md`, "Next, in order", item 0).
Say first, in one plain sentence, how 183 stands by its criterion. Then find the cause of each prediction that
fails and mend it (a failure of P1 or P3 says one seed at 16,384 does not class a law as three would: then buy
three). Then what 918 could not read at 68 minutes: how long the second size took (`focus.json`,
`dex_groups.second`), each wait given up and what it named (`waits`, a search's `gave_up`), the lucky hits, the
most laws pushed at once, and **how many of its classes rest on a reading of one or two seeds** (918's fault: a
law of 916 is read before its probes end; a law's `numbers` with no standard error was read from one seed).

**The builds, in order** (the road to 930 is `docs/ROADMAP.md`, "Next, in order"). Each is one pull request. Say before a build is released
what of its plan it does not make (`docs/LESSONS.md`, 916's seventh).

**919, the pages read the register.** The Top page: every zone by its deepest reading, in the record and here
(`register.of`: `sizes`, `deepest`, `verified`), which were verified here, which read otherwise and what they then
read, each with its coordinates (its terms, its centre's couplings, its box) and the science hash it was read
under, so a claim can be set beside the calibration table and replayed to the bit; a push from there. The fleet
ladder: budget and most used become one column of work, 5/50/95/max/limit like time and memory beside it (the
scan keeps a sample of each seed's work: `observability/kappa_seconds.py` keeps only the most today). The check:
an ETA from the record's own timings (each chain's `seconds` on this host model, the probes' share beside), shown
on the one bar. A term named by its number ("term 2 c0", a count of term sets) carries its chip as the law's title
card draws it (2026-12-01 16:27: "so we know ... WHICH term is being meant here"). **Acceptance**: the Top page's smoke test lists a zone read to 1,048,576 in the record and to
16,384 here, one verified and one read otherwise; the ladder's column shows five numbers from a test's seeds and
keeps the table's shape; an ETA within a factor of two on a check replayed from a bundle's times; no reading of
any law moved; the full lane green.

**920, a law page that shows its push and says what it draws, in four tabs.** First the push (2026-12-01
16:27): in the page's push table a bar for each seed of each size, with
its ETA and spread, its state by colour (green running, blue freezing or unfreezing, grey stored, red an error,
yellow when whole), one click on a size to push to it and the ladder built from there, the point added to the
plots when a size is whole, the state shown again after a resume. Then four tabs of the same layout, sixteen plots (4x4) with
the raw table of their numbers under them (the operator, 2026-12-01 15:29: "4 times the same layout but different
plots, together, the whole story/identity of the central/law/zone"): the eight chains, every seed, the starts'
degrees, a law's sizes and timings; which sixteen on which tab is put to them first. Every point a plot lacks
says why: not run yet, refused with its reason, or not computed at this size. Find why triangles and squares a
node lack the largest size (A3, A4) and why "how much of its start each chain keeps" stops at the home
campaign's sizes (A16).
Each start's mean degree beside its name; the "(d) - 1" line where its legend is; each start's starting degree
against its end degree. A refresh that moves no scrollbar and redraws nothing already drawn. **Acceptance**: the
page's smoke tests draw a missing point with each of the three reasons and four tabs of sixteen; the two causes
written in the notes with the query or line that showed them; no reading of any law moved.

**921, known answers from empty.** The planted control the operator sent on 2026-12-01 13:32
(`docs/HISTORY.md`): a square torus with its labels permuted, the run starting with no edge, the energy the count
of edges that differ from the target, zero temperature, ten seeds named beforehand at 64, 256 and 1,024; exact
recovery inside the survey's budget, proposals tried, target edges still missing; a recovered graph at 1,024 read
by the probes against the square lattice's calibration; the same for a planted random 4-regular graph; then P1
(`resources/readings/positive_control_criterion.json`) from empty and from tori damaged more and more. Made as a
harness beside the Python engine, so no frozen source is touched; a term in the grammar needs the operator's word.
Its criterion is written first. One number to test, by count alone: all 2N target edges need about C(N,2) ln(2N)
global adds, about 4 million at 1,024, where a chain of 30 sweeps makes about 31 thousand moves. And one law's
temperature profile: the same terms at four temperatures beside zero. **Acceptance**: a result file naming where
the first failure is (the move set, the probes, or neither); nothing a study runs on is changed.

**922, how far a push can go.** Memory projected past the ceiling to the size that will not fit; the largest N
that fits with 10 GB kept free (one reserve or two is open); a size between rungs when it gains a tenth or more,
run and probed but kept out of the frozen score; a start refused when it cannot fit, with where it would break,
and an override the operator must ask for; no swap to disk. The first seed that finishes read at once. A zone's
verification from the ground up, stopping where the cost of the next size passes what the operator set
(2026-12-01 15:29: "stop at reasonable lower limits since pushing all to 1M is not feasible"). **Acceptance**: a
refusal and an override in a test with a made-up host; a size between rungs run in a test and absent from the
score; the full lane green.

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

The zone map (`docs/agent/ZONE_MAP.md`): study 178 on its design, one zone mapped and benchmarked, then the next, the
dex a list of zones; the paper's study A (100,000 laws drawn blind) waits behind the zones, the blind draw now the base
load that runs when no zone has work (the operator, 2026-11-26 19:21). The older plan's steps are in
`docs/ROADMAP.md`, "Planned builds, in order".

* **What went wrong, so it is not repeated** (`docs/LESSONS.md`, "What not to do, in short" and the sessions'
  sections). The ones that cost a release: a thing said of the code before the code was read; a turn ended on a
  request to go on; a file created as root in the tree or under `/dev/shm/gsd-claude` (`chown -R claude:claude`
  both before a lane; the PostgreSQL lane runs only as `claude`); an edit in the tree while a lane runs (edit in a
  clone); a docstring or a `zip` without `strict=`; a new file not yet `git add`ed, which `tools/package_release.py`
  leaves out; a wait outside a call (the sandbox runs only while a call is open). The operator is "they" in every
  tracked text (`tests/contract/test_the_operator_is_they.py`), and no code or test line carries a rule with its
  author and date.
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
