# The next build is 1146

This file names the next build and says how to make it. `tests/unit/test_next_build_is_named.py` parses its first line,
which must read exactly `# The next build is <N>`, one above `BUILD_NUMBER`.

## Where to begin

**Starting cold**: bring the tree up by `docs/agent/ENVIRONMENT.md`, section 10. Then read, in this order: `docs/agent/HANDOFF.md` (where things stand, what
the data says, what is settled), this page, `docs/WHERE_WE_ARE.md`, `docs/LESSONS.md` ("From 1081"), `CLAUDE.md`. That is enough to answer the
operator. 1123's notes say what a job is now, 1125's what study 196 is; nothing under `docs/agent/past/` need be read first.

**What the operator will send**: pictures of pages with what is wrong in them, and 199's and 198's logs (a folder's archive of every row; "study bundle" before 1140). 196 was read and closed at 1140 (`docs/agent/past/STUDY_196_READING.md`). 195's folder stays on 1122 (1123's schema refuses it).

## 1146: the random source, and the base assembly engine

The operator, 2026-12-24 02:02: "different random generator will every seed look different ... so sure, but then also make sure tis clear in the records what rng source was used, let that also be swap-able basically, just like the engines themselves,
btw can we complete the base x86 asm impementatioon instead of leaving it hanging at just its current terms? and rename it properly, base asm? for when the more modern xv512 instruction wasnt created yet".

- **The random source.** Every engine draws from the Mersenne Twister as CPython's `random.Random` does, and no record says so. A table of sources beside `engine_registry.ENGINES`, each with its contract and known answers; a run's record, the dex and the
  ledger name the source, and a record without one is the Mersenne Twister's. Two runs are the same run only where their source is the same: ask every place that compares runs by seed.
- **The base assembly engine.** `engine_asm/kernel.S` has the Mersenne Twister, the acceptance and a part of the terms, the rest in C. Every term, in x86-64 without AVX-512, the same chain to the bit; its name says what it is.

## 1147: the quiet phase

1144 took the budget away, and the hours now go where a chain waits: `a283415b` at N=64 takes one to eight million sweeps, once 33, nearly all of them refused moves.

**An engine for the quiet phase** (the operator, 20:15: "once we are in the quiet phase, ... perhaps we can swap out engines to one thats is optimized for that kind of work? where the majority of moves is rejected?"). Measured on
`a283415b` on 2026-12-24, before either way was built:

- **Every move it takes late is a swap.** From the random start, seed 1, at N=64: in the doubling to 512,000 sweeps, which ended on the lowest energy, it took 712 swaps of 2.2 million tried, and none of 13.9 million additions and
  deletions. Nine in ten of the swaps it took in the whole run changed the energy by nothing. So it does not wait for a rare rise: it wanders over graphs of one energy until it finds the way down.
- **How long it waits**: 20,900 moves tried for one taken at N=64 (128,000 to 256,000 sweeps, seed 2), 11,300 at N=256 (32,000 to 64,000), 3,800 at N=1,024 (8,000 to 16,000). At N=64 the wait no longer grows from doubling to doubling; at the larger sizes it still did. At about half a microsecond a try that is
  10, 6 and 2 milliseconds for one move taken.
- **The sampler without refusals that is in the tree does not do it.** `research/heat_bath.py` adds and deletes and never swaps: from the random start and the empty one, three seeds each, it stood at -3.59 to -3.81 a node after a minute
  of one core each, where the engine reaches -4.0. This page called it the same law of motion until now; it is not.

What follows, estimated and not measured: **the same chain to the bit**, each pair's cost kept until a move is taken, spares the additions and deletions only (85% of the tries), about twice as fast. **A chain with no refused move** must know the
chance of every swap (241,000 at N=64) and pays only where one move taken costs it less than those milliseconds, so only with the swaps near the last change worked out again. It uses other random numbers, so its runs are no runs of the engines that make
the same chain to the bit: it may make a study's runs where their records name its source (the operator, 2026-12-24 02:02), once it was set beside the engines on laws both settle.

**Read first, if a log of 199 has come**: `tools/study_199_reading.py`, then which chains ran longest and what they did all that time ("Chains carried on to their end", System page); which laws of the dex changed their class; how `a283415b` ends at N=256 and above.

**What 1144 and 1145 leave open.** A chain that ran under the old rule and was called at rest too early is found only by running it again, as 199 does with the dex; nothing marks such a reading in an older folder. In a dex campaign the decision
engine still buys a cut seed one long run by itself (`longer_chain`) and parks the law where that run is cut too; a chain carried on after that settles, and the law stays parked: it should be decided again. A film of a chain under 199 ends by the film's own
rule, not by `settled.py`, and thirteen workers of sixteen made films in the last hour of 198: whether films take a share, as long chains do, is the operator's to say. 198's W3 asked for a lock at every size where the 13 laws were made to lock at N=4,096
(`lattice_locks.AT_N`): the next criterion asks for it where `frozen_paper.untouched` says it holds.

## A bundle's reading, or how far a start gets

The ten builds of 2026-12-22 are made. 198's log of 2026-12-24 01:44 was read at 1145 (its notes); a later one, or 199's, is read first (below), and `tools/seeds_agree.py` with it: on 196's the seeds of a start agreed in all but 0.4% of the starts at N=4,096, so no rule was asked for; a start that splits is worth showing on
its law's page, which nothing does yet.

**Asked on 2026-12-23, not made.** *A law's address* (14:58): `/law/<hash>`, as `/class/<n>` is, in place of `/candidate?candidate=<hash>`, the old one still read.
**The dashboard's passphrase login** (19:30, no rush, 1147's): after it the page says admin and its buttons can be pressed, but a press answers "refused: not found"; by the host's own socket the same press works.

**The two engines set side by side.** 196's log holds the dex's check on Rust (19,713 runs, 14.0 core hours, on the operator's machine), and 198 makes the same runs on the same seeds with the vector engine: the first log of 198 says run
by run how much faster it is there, by size, beside whether every count came out the same (`tools/runs_side_by_side.py <196's log> <198's log>`).

**The stored words.** "full" becomes what the pages already say, and "kept" is split into locked and the share left, both with the class numbers they carry. That moves class numbers, so it goes with the first new study after 198 and
not over a folder that runs.

**What 1142 leaves open.** A finite temperature: there the random number sets each move's bound, so a run's range is narrow (13% of runs told, against half and more). The temperature, the locality and the share of swaps are still stepped.

**What 1141 leaves open.** The regions where a law should empty by its degrees, or lock nothing and end as a web, hold many classes. What tells those apart is not the lock and not the least degree: look at the cheapest move from each start that can
move (its sign alone puts 466 of the 543 laws right, but in 137 regions, 75 of them of one law), and at how far a start gets before it stops. A region with one class is where a law need not be run at all: `docs/roadmap/science/known_before_it_runs.md`.

**What 1140 leaves open.** The told ends are in shadow (`operations/ends_shadow.py`): look first at "told before, since" on the Dex page of the folder that sends a bundle, on laws of the blind draw, which the test on dex 195 could not show.
If it holds there, the use is the draw: laws told, with nine in ten, to empty from every start need not be drawn ahead of others. A criterion first. Beside it stands the other session's exact way (`research/run_range.py`): one run says for
which laws it stands, to the bit. The two answer different questions: this one says what is likely for any law, that one what is certain for a few.

## 198's or 197's first bundle, whichever build is open when it comes

198: `tools/study_198_reading.py`, W1 to W7; then which classes have formulas for every edge, and what the edges that lie on none have in common ("At no edge worked out": in the sandbox mostly lattices that can move,
leaving the half that counts as kept).


Answer 197's criterion on it ("Study 197", below), first the starts that hit the cap and the laws never at rest. **A question to ask of it**: of the laws that never rest most stand at one
mean degree from all eight starts (seen in the sandbox at 1135: 1.0, 2.0, 3.0, 29.0). What fails there is the count of independent samples, not the state. May eight starts that agree stand in for it? A criterion
first, on known answers, and no wrong call.

## What every log is read for

Written for 196, whose log was read so at 1140; the same questions for 198's.

Whichever build is open reads it first, in this order, and says first how the study stands against its criterion:

1. **Its bars**: `tools/study_196_reading.py <bundle>` (Q1 to Q8; Q7 and Q8 wait for the first 10,000 laws).
2. **What was told of its runs**: `tools/told_ahead.py <bundle>`. New in 196 is what **one start needs by itself**. Look at three things: any run of a start called unable to move that moved (there must be
   none); how far off the times were, by size; how many runs at zero temperature could have ended sooner and whether any graph changed after.
3. **Where the time goes** now that a start is a run: `tools/fleet_reading.py`, and beside each chain what its run cost around it (1124 halved it here; the host has not said).
4. **What the draw finds**: classes against dex 195's 78, and whether a law scores from nothing (Q8 is the find the search is for).

**Then step 1 of the operator's order**, with these already known not to work or not to be worth it: a rule that ends a run on its own looks alone (528 wrong of 6,368 on 195); any rule tried at a finite
temperature; capping a run at two to four times its told length (it spares 1 to 3 of 422 core hours). What is open: an ETA that states its range and keeps it; a forecast by class once a class has laws
enough; the length of a start that goes on moving, which is where the hours are (229 of 280 certified core hours at 65,536 in 195).

**One switch waits on their word**, in a design's `limits`: `runs_end_as_told` (1130; 196's Q2 rules it out there). `proved_starts_run_short` (1128) is on in 197.

## Study 199, committed at 1144

| part | where |
|---|---|
| design | `study_199_design.json`: 198 with `limits.settles_by` `gsd-settled-1`, without `limit_sweeps_share` and `moving_starts_run_to`, a search seed of its own, a dex read in |
| criterion | `study_199_criterion.json`: X1 to X4; X2 is `a283415b` at N=64, the closed square lattice from all eight starts |
| reader | `tools/study_199_reading.py <log>`, held by the freeze |

## Study 198, committed at 1139

| part | where |
|---|---|
| design | `study_198_design.json`: 197 with `limits.limit_sweeps_share` a half, `limits.runs_on_engine` vector, `focus_plan.search.hand_fed`, a search seed of its own, a dex read in |
| criterion | `study_198_criterion.json`: W1 to W7; W4 to W6 once 100 laws were swept in the folder |
| reader | `tools/study_198_reading.py <bundle>`, held by the freeze |

## Study 197, committed at 1135

| part | where |
|---|---|
| design | `study_197_design.json`: 196 with `engine.every_start_to` 4,096, `ladder.longest` 1,048,576, `limits.unmoved_starts_run_to` 4,096, `run_length_floor_of` rested, `proved_starts_run_short` |
| criterion | `study_197_criterion.json`: V1 to V8; V7 and V8 on the first 10,000 laws |
| reader | `tools/study_197_reading.py <bundle> [--before <a bundle of 196>]`, held by the freeze |

**When its bundle comes**: its bars first, then the four things below for 196, which hold for it too. With a bundle of 196 beside it, law by law (the same laws, the same seeds): which starts 196 lost, how
they ended when let go on, and whether any law's class changed.

## Study 196, committed at 1125

| part | where |
|---|---|
| design | `study_196_design.json`: campaign 0, 193's draw with no limit of laws on 195's rules of length, `starts_alike` recording only, the focus by hand, no dex |
| criterion | `study_196_criterion.json`: Q1 to Q8, Q7 and Q8 on the first 10,000 laws |
| reader | `tools/study_196_reading.py`, held by the freeze |

## Study 195, read and closed

`study_195_design.json`, `study_195_criterion.json`, `tools/study_195_reading.py`, `study_195_reading.json`: T1 to T8 hold (1124). Its bundle of 2026-12-21 15:33 is what 1128 to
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

The readers, in this order, each taking the `.zip` (an older `.tar.zst` too) or its folder; copy the bundle out of the uploads first
(`/mnt/user-data/uploads/`, its name prefixed with an id), each into a new
empty folder, and check its first bytes (`50 4b` for a zip, `28 b5 2f fd` for zstd: a file sent through a mention can arrive as text,
as the dex of 189 of 2026-12-08 did). A campaign that is
not **done** or **at its law budget** is said first: the reading is then a progress reading, its predictions reported
and not judged (`docs/OPERATIONS.md`, "Reading what the operator sends"). No bundle is in the tree.

    python3 tools/study_199_reading.py <bundle> --json <file>              # 199's criterion, X1 to X4
    python3 tools/study_198_reading.py <bundle> --json <file>              # 198's criterion, W1 to W7
    python3 tools/study_197_reading.py <bundle> --json <file>              # 197's criterion, V1 to V8; --before <a bundle of 196>
    python3 tools/study_196_reading.py <bundle> --json <file>              # 196's criterion, Q1 to Q8
    python3 tools/told_ahead.py <bundle> --json <file>                     # what was told of each run before it ran, beside what it did
    python3 tools/study_195_reading.py <bundle> --json <file>              # 195's criterion, T1 to T8
    python3 tools/start_brackets.py <bundle> --json <file>                 # every lattice start frozen, flickering or rebuilt (1108)
    python3 tools/study_194_reading.py <bundle> --json <file>              # 194's criterion, S1 to S7
    python3 tools/behaviour_reading.py read <bundle> --json <file>          # every start's word by size, the rules, the classes
    python3 tools/landscape.py <dex before> <dex after> --json <file>       # did anything change, beyond chance (1096)
    python3 tools/doubling_reading.py <bundle, or a dex from 1063>          # the last doubling of every cell
    python3 tools/repeat_reading.py <dex>                                  # which repeat readings are repeats (1065)
    python3 tools/start_table.py <bundle> --measure all                     # each start of the blind draw, size by size
    python3 tools/dex.py classes <bundle> --top 30 --json <dir>/classes.json   # every law classed (13 s at 835 laws)
    python3 tools/dashboard_soak_reading.py <bundle>                        # the dashboard's soak, from its own record (1039)
    python3 tools/read_bundle.py <bundle>                                   # the first look: build, campaigns, laws
    python3 tools/replay_bundle.py <bundle>                                 # every decision replayed (13 s)

The readers of the older studies (188 to 192, the counters, the costs, the gates' variants): `docs/TOOLS.md`; those gone: `docs/agent/TOOLS_ARCHIVED.md`.
From 951 a bundle's `tables/` also holds the rows (`readings`, `rung_readings`, `zones`, `zone_edges`, `classes`,
`law_class`, `outcomes`; `tables/README.json` names each), read as rows with no nested JSON to undo.

Then `fleet_reading.py`. Where the engine cannot be compiled, `uv sync --frozen --extra dev --no-install-package
gsd-engine-rs` runs every reader. The readers that held every decision read them from a disk index since 842
(`tools/decision_index.py`): about 150 to 300 MB at 2,500 laws, flat with the study's size. A bundle made with the numbered
reports (before they left, `docs/agent/TOOLS_ARCHIVED.md`) is read by these the same; what only its reports hold is read with
its own build's tree.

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
