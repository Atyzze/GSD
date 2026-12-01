# The next build is 918

This file names the next build and says how to make it. `tests/unit/test_next_build_is_named.py` parses its first line,
which must read exactly `# The next build is <N>`, one above `BUILD_NUMBER`.

## Where to begin: read study 183's bundle, then the four builds in order

**Starting from nothing but the repository or the archive** (the operator, 2026-11-24 23:00): bring it up by
`docs/agent/ENVIRONMENT.md`, section 10. Then `docs/WHERE_WE_ARE.md`, `docs/agent/HANDOFF.md` ("In five minutes"),
`docs/agent/ZONE_MAP.md` and this page, in that order, and `CLAUDE.md`'s rules for a shared repository. 871 to 917
are made (`docs/build_notes/`); 871 to 916 are on `main` (#18 to #53); 917's pull request is the next: branch from
`main` once it is merged, or work from 917's archive.

**Study 183 runs on 916** on the operator's host since 2026-12-01 about 13:50 local. Ask for its bundle and dex if
none came with the request; read it before anything is built:

    python3 tools/study_183_reading.py <bundle>      # P1 to P8, each holding, failing or not yet
    python3 tools/schemes_compared.py <bundle>       # the bundle under every scheme, no run
    python3 tools/dex_changes.py <dex 182> <dex 183> # what the study added to the dex it read in
    python3 tools/read_bundle.py <bundle>            # build, campaigns, laws

Say first, in one plain sentence, how 183 stands by its criterion. Then what no host had run before it: how many
laws the second size read and how long it took (`focus.json`, `dex_groups.second`), whether one seed at 16,384
classed the laws as their zones' three seeds later did, each wait given up and what it named (`waits`, a search's
`gave_up`), the lucky hits, the universality classes, and the most laws pushed at once (`push_most`). 916's notes
hold the same reading of study 182, to compare.

**The four builds, in order** (the operator, 2026-12-01 13:56: "paint the road map + what 4 builds to make next for
the following agent"; the rest of the road to 930 is `docs/ROADMAP.md`, "Next, in order"). Each is one pull
request. Put the plan to the operator in a short table with a recommendation for every question before the first
one, and say before a build is released what of its plan it does not make (`docs/LESSONS.md`, 916's seventh).

**918, study 183 read and the dex made the register.** First the bundle, by `tools/study_183_reading.py`: say how it
stands, find the cause of each prediction that fails and mend it (a failure of P1 or P3 says one seed at 16,384
does not class a law as three would: then buy three). Then the dex's new form: every reading by its size, each
marked run here or imported and from where; the universality classes and the lucky hits in it; written when it
changes (a zone mapped, a push ended, a class added), kept 24 of the last day, 7 daily, 1 monthly; study 182's
readings to 1,048,576 kept. **The register is of zones only** (the operator, 2026-12-01 14:41, asked whether a
zone's central law is checked again like a drawn law: "I basically want there to only be zones ... that have
multiple readings of course, probes can be sent to it to test boundaries again or push N and we want that to remain
its own blob of data repeat-able/recorde-able from just the pure law make up + known probe tolerances"). A zone is
one record: its class, its term set, its edges at each size, its central law, and every reading taken of it, each
a law's make-up, a size, its seeds, what the probes read, the host, and whether it was run here. A law is a
reading inside a zone, not an entry of its own; of study 182's 289 laws 40 are central laws its zones made
(`S182-C5-...`; the dex's `changes` says 249 to 289) and belong to their zones. A law no zone holds, a lucky hit or
a law alone, is a zone of one reading, not yet mapped. A zone is "verified here" once a run in this folder reads
its dimension as the record does, within the probes' tolerances of the calibration table (a chain the same to the
bit is the stronger form where seeds and engine are the same); a reading that does not match is one more reading
of the zone's range, never an error, and nothing recorded is rewritten. A check then runs one reading a zone.
Zones that read alike across term sets are one class (`operations/universality.py`), and the fewer classes that
hold every zone the better ("obviously not less than 4"): classes are found, not named beforehand. The rule to
keep: fixed observables (each start's state and (d_s, d_V, d_w) at its largest settled size), two zones one class
when the instrument cannot tell them apart within the calibration's tolerance, a class split only when a probe
appended with its own known answers tells two of its zones apart, and what does not settle kept as unsettled,
never forced into a class. Then the check made once only: a dex of this host model and this science is read in
with no second run, a zone's centre run when it is chosen (today `zone_search.advance` reads the centre's own runs
in the check's campaign, which is why 916 did not skip it), and a button to verify again. **Acceptance**: a dex
written and read back with each reading's size and whether it was run here; a dex of the same host and science
read in with no law run again and a zone still searched; an older dex read as before; no score, kind, gate or
decision of any law moved; the full lane green.

**919, a law page that says what it draws.** Every point a plot lacks says why: not run yet, refused with its
reason, or not computed at this size. Find why triangles and squares a node lack the largest size (A3, A4), why
"how much of its start each chain keeps" stops at the home campaign's sizes (A16: its values come from one
campaign's reading), and why the curvature's timings stop at 16,384; none is found yet. Each start's mean degree
beside its name; the "(d) - 1" line drawn where its legend is; a plot of each start's starting degree against its
end degree. A refresh that moves no scrollbar and redraws nothing already drawn, with when the next point is due.
**Acceptance**: the page's smoke tests draw a missing point with each of the three reasons; the three causes
written in the notes with the query or line that showed them; no reading of any law moved.

**920, known answers from empty.** The planted control the operator sent on 2026-12-01 13:32
(`docs/HISTORY.md`): a square torus with its labels permuted, the run starting with no edge, the energy the count
of edges that differ from the target, zero temperature, ten seeds named beforehand at 64, 256 and 1,024; exact
recovery inside the survey's budget, proposals tried, target edges still missing; a recovered graph at 1,024 read
by the probes against the square lattice's calibration; the same for a planted random 4-regular graph; then P1
(`resources/readings/positive_control_criterion.json`) from empty and from tori damaged more and more. Made as a
harness beside the Python engine, so no frozen source is touched; a term in the grammar needs the operator's word.
Its criterion is written first. One number to test, by count alone and not yet against the engine's own proposal
rule: all 2N target edges need about C(N,2) ln(2N) global adds, about 4 million at 1,024, where a chain of 30
sweeps makes about 31 thousand moves. And one law's temperature profile: the same terms at four temperatures
beside zero, with the grammar's `cooling` where the law has a temperature. **Acceptance**: a result file naming
where the first failure is (the move set, the probes, or neither); nothing a study runs on is changed.

**921, how far a push can go.** Memory projected past the ceiling to the size that will not fit; the largest N
that fits with 10 GB kept free (their question, one reserve or two, is open); a size between rungs when it gains
a tenth or more, run and probed but kept out of the frozen score; a start refused when it cannot fit, with where
it would break, and an override the operator must ask for; no swap to disk. Each pushed law's progress and time
left on the Top page. The first seed that finishes read at once, its largest probe first, the next big seed
started as memory frees. **Acceptance**: a refusal and an override in a test with a made-up host; a size between
rungs run in a test and absent from the score; the full lane green.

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

* **What went wrong, so it is not repeated** (`docs/LESSONS.md`). Twice a thing was said of the code before the code
  was read. A turn was ended on a request to go on. Print a key's or a diff's size before its value; grep code files
  only. Wait inside a call: the sandbox runs only while a call is open, a detached lane included. Grep for every reader
  of what a step removes. A file created as root in the tree or under `/dev/shm/gsd-claude` stops the PostgreSQL lane
  run as `claude`; `chown -R claude:claude` both before a lane. Edit in a clone while a lane runs in the tree. A page's
  test goes through the path the page reads. The code carries no docstring either, a test included, and every `zip` says
  `strict=` (821 and 828 each failed their release lane on one). Make each build's changes on the
  tree it delivers. 806: a clock hides in more places than the engine: grep for every reader of time, and for every
  rule that reads what is in flight. 807: a confirmation must do work. 809: the fast lane runs in one process; when it
  touches most of the tree the full lane is faster on two cores. 884: `tools/package_release.py` leaves out a file git
  does not track (its log says "left out"): `git add` a new file before the release. The PostgreSQL lane runs only as
  `claude` (`runuser -u claude -- bash -c 'source /home/claude/prefix.sh && ...'`); as root it is skipped. The operator
  is "they" in every tracked text (`tests/contract/test_the_operator_is_they.py`), and no code or test line carries a
  rule with its author and date.
* **Before an engine is touched**: `tools/outputs_of_a_law.py --write` on the untouched tree, and the Boltzmann known
  answer read again after (`docs/ARCHITECTURE.md`, "The engines"); it takes 25 minutes of two cores, and nothing else
  may install an engine into the venv while it runs. The sandbox's clock stops between calls: a detached run moves
  only while a call is open.
* 839 planned a mouse-over on the fleet ladder's cells before reading 787's rule (headers only): read the standing
  decisions on a page before changing it. 840's plan named `stop_at_move`, which the engines no longer have: a name
  in a plan is checked against the code. 840's notes said no top scorer had a cut seed, read from an earlier score;
  841's replay of the whole design found 7 scoring laws a stopping cut gate would lose: a gate is replayed on a
  bundle's decisions under the whole design (`tools/design_on_a_bundle.py`) before it is called safe.

## Known blockers

The full list is `docs/ARCHITECTURE.md`, "The blockers: where the tree has no room". Those a bundle's reading or a
sandbox tool meets: a reader is a tool of its own beside the others, never more of report 28; a reader
that reads report 28 whole holds one campaign's at a time (45 to 200 MB of JSON each). The sandbox has about 7 GB and two cores: an analysis that needs 32 GiB is
measured at smaller sizes or under a limit and its growth read, never run to the host's ceiling. The readings'
blocker is the bundles: the tree holds none, and only the operator can send them. The readings from before 169 are
not in the tree; one is read again only from the readings archive sent beside the build that took it out (from
`GSD_readings_archive_714.tar.zst` on), and never as a reference. The 2019 model's readings and criteria are in `GSD_readings_archive_829.tar.zst`, sent beside
829; its run again is judged by a criterion written fresh, never by them.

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
