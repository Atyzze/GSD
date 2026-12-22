# The next build is 1135

This file names the next build and says how to make it. `tests/unit/test_next_build_is_named.py` parses its first line,
which must read exactly `# The next build is <N>`, one above `BUILD_NUMBER`.

## Where to begin

**Starting cold**: bring the tree up by `docs/agent/ENVIRONMENT.md`, section 10. Then read, in this order: `docs/agent/HANDOFF.md` (where things stand, what
the data says, what is settled), this page, `docs/WHERE_WE_ARE.md`, `docs/LESSONS.md` ("From 1081"), `CLAUDE.md`. That is enough to answer the
operator. 1123's notes say what a job is now, 1125's what study 196 is; nothing under `docs/agent/past/` need be read first.

**What the operator will send**: pictures of pages with what is wrong in them, and 196's bundles. 195's folder stays on 1122 (1123's schema refuses it).

## 1135: every start gets its sizes to 4,096, and study 197

Approved on 2026-12-22 at 13:39 (`docs/ROADMAP.md`). **It changes frozen run rules**: say in the notes which and why, re-anchor (`tools/science_freeze.py --write`), commit 197's criterion before it starts. A
fresh folder; a folder of 196 keeps 196's rules, since its campaign's spec says them.

1. **A start refused at a small size still gets the next**, to 4,096. One that hit the cap is not run on.
2. **A run still moving goes on past 64 times its sweeps** until it rests or its budget ends; then its word is "still moving": no dimension and no score from it, and its law gets a class.
   At a finite temperature it goes on only where its own samples say the budget is enough.
3. **A lattice that 1128's proof says can move is not at rest for having taken no move yet**: it goes on at least as long as its start needed at the smaller sizes. In 195, 23 runs ended so.
4. **One press fills a law to 4,096**, smallest size first, with the time told; a second takes a C0 law to 16,384, where a word is settled.
5. **Study 197**: 196's laws again from the same search seed (4729077977656253406) on these rules, its design, criterion and reader. With it, by the handover of 2026-12-22 16:08, **the 48 laws never at rest,
   run long at N=1,024** (eight starts, three seeds, 30,000 sweeps, about 10 worker hours) and not short at larger sizes: law 170d let go after about 275 sweeps at N=128 and 10,500 at 2,048.
   Its criterion says first what would count as a late ending.

**Done when** law 60c6 is read from all eight starts at every size to 4,096 with its cubic start melted on every seed, and the notes say how many of 196's first 100 laws are read from all eight before and
after, and the hours it took.

**Where it stands in the code**, read already. The limit of 64 is a campaign's own number (`sampling_contract.max_sweeps_multiplier`, `job_creation.one_shot_policy`, `run_one_shot`'s `cap`), so a study can
raise it with no change to a frozen source; past it the budget ends a run (`terminal_reason = "budget"`), and at a finite temperature `equilibration.next_multiplier` already goes straight to the length its
samples ask for, which ends it at once where the budget is too small. A start drops out in two places: `every_chain.chain_cells` stops at its first size with a seed not at rest, and
`with_the_starts_climbing` buys the next size only for the starts read at the top size (`gone_on_without_empty` where the empty start is the one lost). A policy field, off for every campaign made before,
should let all starts not at the cap go on while the next size is 4,096 or less. The floor of a run's length (`run_length_floor`, from N=256) already keeps a larger size from ending sooner than a smaller
one did, so rule 3 is left with the start that never moved at any size.

## 1135, measured already: why a law's base sizes stay unfinished

Law 60c6e534 of 196, replayed on its own seeds 21 to 23: at N=64 random holds 2 of 3 seeds, square 1, cubic 2, the 4D one 2, the rest all; cubic none at 256 and 1,024 and one at 4,096. Each lost seed was
**not at rest at 64 times the first length** (1,920 sweeps), about 1% of its budget. Let go on, each rests: at 64 by 7,680 sweeps, cubic at 256 by 30,720 (30% of the budget), at 1,024 by 61,440 (44%).
Cubic's seed 23 at 4,096 was called at rest at 960 sweeps with no move taken, and run on it melts (12,288 edges to 22,923). Of 196's first 100 laws 21 lose a start at N=64, 4 at zero temperature and 17 at a
finite one; of 72 finite seeds tried to 1,024 times, 50 still moved. So the rule and the word both change (`docs/HISTORY.md`, "The operator's standing decisions").

## When a bundle of 196 comes

Whichever build is open reads it first, in this order, and says first how the study stands against its criterion:

1. **Its bars**: `tools/study_196_reading.py <bundle>` (Q1 to Q8; Q7 and Q8 wait for the first 10,000 laws).
2. **What was told of its runs**: `tools/told_ahead.py <bundle>`. New in 196 is what **one start needs by itself**. Look at three things: any run of a start called unable to move that moved (there must be
   none); how far off the times were, by size; how many runs at zero temperature could have ended sooner and whether any graph changed after.
3. **Where the time goes** now that a start is a run: `tools/fleet_reading.py`, and beside each chain what its run cost around it (1124 halved it here; the host has not said).
4. **What the draw finds**: classes against dex 195's 78, and whether a law scores from nothing (Q8 is the find the search is for).

**Then step 1 of the operator's order**, with these already known not to work or not to be worth it: a rule that ends a run on its own looks alone (528 wrong of 6,368 on 195); any rule tried at a finite
temperature; capping a run at two to four times its told length (it spares 1 to 3 of 422 core hours). What is open: an ETA that states its range and keeps it; a forecast by class once a class has laws
enough; the length of a start that goes on moving, which is where the hours are (229 of 280 certified core hours at 65,536 in 195).

**Two switches wait on their word**, both in a design's `limits`: `proved_starts_run_short` (1128; safe in 196 too) and `runs_end_as_told` (1130; the next study only, 196's Q2 rules it out).

## Study 196, committed at 1125

| part | where |
|---|---|
| design | `study_196_design.json`: campaign 0, 193's draw with no limit of laws on 195's rules of length, `starts_alike` recording only, the focus by hand, no dex |
| criterion | `study_196_criterion.json`: Q1 to Q8, Q7 and Q8 on the first 10,000 laws |
| reader | `tools/study_196_reading.py`, held by the freeze |

## Study 195, read and closed

`study_195_design.json`, `study_195_criterion.json`, `study_195_laws.json`, `tools/study_195_reading.py`, `study_195_reading.json`: T1 to T8 hold (1124). Its bundle of 2026-12-21 15:33 is what 1128 to
1130 were measured on; it is the operator's and not in the tree.

## What every build keeps

**Acceptance, every build**: what it says is done is shown by a test or by a run here; an output of a law moves only
where its notes name it and why; a change to a science source (the engines included, since the operator lifted the
freeze on 2026-12-06 20:39) is explained in its notes and re-anchored (`tools/science_freeze.py --write`); a build
that touches what the fleet may run is started once in the sandbox before it is delivered, and a change to where a
campaign or a law runs is checked first with the PostgreSQL tests that drive it (1022); the full lane; and (the
operator, 2026-12-07 09:55) no new mechanism beside one that exists: the old one made general.

**Standing, any build**: refuse, never flag (`docs/agent/CERTIFIED_READINGS.md`); no scalar guessed where a run's own
record can say it (the operator, 19:20); every part made extensible and portable where it is meaningful (19:14); one
table of a campaign's parts; a session that can push opens the pull requests (above); a study is never read on another
criterion than the one committed before its run; a study is a number (1007); the gate's time is not cut yet (966's
notes); no queued run waits on an idle fleet (998: a mode leads, it never bars); a region the page redraws is patched
in place (1008); in the blind draw the budget is a maximum and an uncertified chain acceptable, in classifying none is
(1009); a plan says how a dex will be read in only after reading whether its laws carry their readings (1026).

## Reading a study's bundle

The readers, in this order, each taking the `.tar.zst` or its folder; copy the bundle out of the uploads first
(`/mnt/user-data/uploads/`, its name prefixed with an id, `.tar.zst` sometimes written `_tar.zst`), each into a new
empty folder, and check its first bytes (`28 b5 2f fd` for zstd: a file sent through a mention can arrive as text,
as the dex of 189 of 2026-12-08 did). A campaign that is
not **done** or **at its law budget** is said first: the reading is then a progress reading, its predictions reported
and not judged (`docs/OPERATIONS.md`, "Reading what the operator sends"). No bundle is in the tree.

    python3 tools/study_196_reading.py <bundle> --json <file>              # 196's criterion, Q1 to Q8
    python3 tools/told_ahead.py <bundle> --json <file>                     # what was told of each run before it ran, beside what it did
    python3 tools/study_195_reading.py <bundle> --json <file>              # 195's criterion, T1 to T8
    python3 tools/start_brackets.py <bundle> --json <file>                 # every lattice start frozen, flickering or rebuilt (1108)
    python3 tools/study_194_reading.py <bundle> --json <file>              # 194's criterion, S1 to S7
    python3 tools/behaviour_reading.py read <bundle> --json <file>          # every start's word by size, the rules, the classes
    python3 tools/landscape.py <dex before> <dex after> --json <file>       # did anything change, beyond chance (1096)
    python3 tools/stopped_by_empty.py <bundle> --json <file>                # 194's laws stopped with other starts at rest
    python3 tools/study_193_reading.py <bundle> --before <dex 192> --before-bundle <192's bundle>  # 193's, R1 to R7 (its split of the floor serves S5)
    python3 tools/doubling_reading.py <bundle, or a dex from 1063>          # the last doubling of every cell
    python3 tools/repeat_reading.py <dex>                                  # which repeat readings are repeats (1065)
    python3 tools/start_table.py <bundle> --measure all                     # each start of the blind draw, size by size
    python3 tools/dex.py classes <bundle> --top 30 --json <dir>/classes.json   # every law classed (13 s at 835 laws)
    python3 tools/dashboard_soak_reading.py <bundle>                        # the dashboard's soak, from its own record (1039)
    python3 tools/read_bundle.py <bundle>                                   # the first look: build, campaigns, laws
    python3 tools/catalogue_reading.py <bundle> --md <dir>/kinds.md        # every law's kind, the score in force
    python3 tools/replay_bundle.py <bundle>                                 # every decision replayed (13 s)

The readers of the older studies (188 to 192, the counters, the costs, the gates' variants): `docs/TOOLS.md`; those gone: `docs/agent/TOOLS_ARCHIVED.md`.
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

## What cost a release

* **What went wrong, so it is not repeated** (`docs/LESSONS.md`, "What not to do, in short" and the sessions'
  sections). The ones that cost a release: a thing said of the code before the code was read; a turn ended on a
  request to go on; a file created as root in the tree or under `/dev/shm/gsd-claude` (`chown -R claude:claude`
  both before a lane; the PostgreSQL lane runs only as `claude`); an edit in the tree while a lane runs (edit in a
  clone); a docstring or a `zip` without `strict=`; a new file not yet `git add`ed, which `tools/package_release.py`
  leaves out; a wait outside a call (the sandbox runs only while a call is open). The operator is "they" in every
  tracked text (`tests/contract/test_the_operator_is_they.py`), and no code or test line carries a rule with its
  author and date. A script of your own that imports the package reads the installed tree, not your clone, unless
  it puts the clone first on its path (958). The cloud machine can restart under a running release (twice, at 1022
  and 1025): the release's journal puts the tree back at the build before, and the release is run again.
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
6. Commit, then run the gate **detached** (39 to 43 minutes on two cores, nothing else beside it; a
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

   **Never wait on one gate: two at once** (the operator, 2026-12-06 16:51, who may raise it to four). While build
   N's release runs, N+1 is made and its full lane started in a second tree; only then does the session wait. N+1 is
   then rebased onto "Build N as released" and released with `--fast`. How: `docs/agent/ENVIRONMENT.md`, section 9,
   "Two gates at once".
7. The gate refuses the release if any test fails and reverts `BUILD_NUMBER`. That is the system working; read the
   failure, fix the cause rather than the test, and run it again. Build every replacement in memory, assert every
   anchor, then write all files; anchor on structure (a heading, a numbered item's prefix), not on last build's prose.

**The archive the gate writes is the delivery, and the only one**: never a patch, a tar you made, or edits to apply by
hand. If the gate will not run, fix what stops it. Before the gate, every file you created is owned by the user that
runs it (a file owned by another user fails at `stamp_gate_result`, after the whole lane).

**Then open a pull request with what the gate passed** (from 1081 to 1097 and 1107 to 1115 none was, the repository not being attached to the session: attach it first, with push access; 1116's carried 1107 to 1116, `main` standing at 1106) against `main` of `github.com/Atyzze/GSD`, which is public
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
