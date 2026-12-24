# The next build is 1150

This file names the next build and says how to make it. `tests/unit/test_next_build_is_named.py` parses its first line,
which must read exactly `# The next build is <N>`, one above `BUILD_NUMBER`.

## Where to begin

**Starting cold**: bring the tree up by `docs/agent/ENVIRONMENT.md`, section 10. Then read, in this order: `docs/agent/HANDOFF.md` (where things stand, what
the data says, what is settled), this page, `docs/WHERE_WE_ARE.md`, `docs/LESSONS.md` ("From 1081"), `CLAUDE.md`. That is enough to answer the
operator. 1123's notes say what a job is now, 1125's what study 196 is; nothing under `docs/agent/past/` need be read first.

**What the operator will send**: pictures of pages with what is wrong in them, and 201's and 200's logs (a folder's archive of every row; "study bundle" before 1140). 196 was read and closed at 1140 (`docs/agent/past/STUDY_196_READING.md`). 195's folder stays on 1122 (1123's schema refuses it).

## 1150 and on: the laws that fold sheets, first faster, then mapped whole

**The eight builds, who makes which, and what each must show**: `docs/ROADMAP.md`, "The next eight, 1148 to 1155". **The builders' instructions**: `docs/agent/briefs/SIDE_BY_SIDE.md`. 1148 is made: study 202, `a283415b` alone; 1149: the sheet engine, switched on. Ready and not yet in: 176 (the operator's work first), 180 (the videos' box). A part whose pull request is marked ready goes in next, whichever it is. What follows is why.

The operator, 2026-12-24 17:09: "for 1148 and beyond we should focus on figuring out how/if we can speed up this process somehow by considering different/additional engine structures or whatever is needed [...] thats a massive massive lead to follow and exhaust completely before returning to blind searches or back to the dexes, this law and its variations/phase-boundaries deserves to be fully mapped
first, and for that, it seems like we should dedicate a few days researching how to speed up those specific kind of hamiltonians, can we use math somehow to reduce equivalence using less moves/sweeps needed?" So no dex and no blind draw until this is done. Two laws to work on: `a283415b` (sheets of squares) and theirs, `ad81c988` (sheets of triangles: `docs/agent/HANDOVER_1147.md`, "4b. The law of triangles").

**The dex maps a law by itself, no study designed for it** (the operator, 2026-12-24 22:22): "the dex class mechanism itself should do that by default already, find the boundaries of all involved parameters until something changes/breaks from the original observation, and not just the terms, also the move mix, locality and temperature [...] and then based on all that
information find the best/fastest law that gives the same observations". `research/limit_sweep.py` (1138) steps out and halves so, but at N=1,024 for 1,000 sweeps, one law a worker, and knows no closed sheet. Words for the ends come with it (21:31): torus, Klein bottle, another closed sheet, sheets apart, told by the links; two dimensions confirmed where the links say closed
and the probes read two.

**First, faster.** Refused moves cost nothing since 1146, so what is left is the changes a run makes on its way: 563,000 for `a283415b` at N=256 (one seed). In the order they look worth trying, none tried yet:

- **Say which equivalence is kept.** The same ends as often (any moves that keep the balance of the law's own energy and temperature do that, proven once and checked on small graphs counted whole, as `tools/boltzmann_known_answers.py` does) is not the same way there. A faster way may be used for where a law ends, never to say how long it takes to get there.
- **A move that turns a link in its sheet**: one link out and one in, in one move. Today it takes two, and the graph must pass through a hole between them, which costs energy; where a sheet is closed but folded wrongly, everything waits for that.
- **Copies at several temperatures that trade places** (tempering): the warm ones cross, the cold one is the law as drawn, its ends as often as before. At N=64 beta 3.5 with half the moves swaps was some 7 times faster in the middle and 45 times for the slowest tenth.
- **A run that shuttles among a few graphs**: work out where it leaves them and when, in one step, from their chances. That is exact in law, the way there included.

**Then the map**, study 203 (202 is its first point, many seeds of one law):

- **Many seeds** of both laws: from all eight starts at N=64 and 256, and what a few cores can carry at 1,024. `a283415b` in 1146's trial: 3 to 33 s a run at N=64, 13 to 15 minutes at 256 (one seed), some six days at 1,024 (told from the growth, not run).
- **Every part moved, one at a time, until it stops making a sheet** (15:45: "sweep all its ingredients to find its boundaries"): the weights, the degree it is anchored to, temperature, share of swaps, locality; then a term taken out, and one put in. What a sandbox found so far: `docs/agent/HANDOVER_1147.md`, "3. The sweep".
  1138's sweep (`research/limit_sweep.py`, `limits.limit_sweeps_share`) moves one parameter at a time at zero temperature and N=1,024; this wants a finite temperature and N=64 and 256, so it is made general, not made twice.
- **What each run ended as, said by `research/closed_sheets.py`**: the probes refuse everything under 256 nodes and long thin sheets above it. It reads the last graph in the worker that holds it, since none is stored.
- **First its criterion**: which share of seeds makes a sheet and by when, for each law as drawn; what counts as an edge; what is read of `closed_sheets`, from its known answers.

Until then the Custom page gives 32 seeds a press (1147), and a folder whose `import/` holds no dex checks none.

## Beside it: the log and the dex as a stream

The operator, 2026-12-24 16:17: "auto generate/store/append it instead of doing it all retroactively, proactively maintain that record over time instead?"; 16:20: "same for the dex ... not needing to 'generate' reports ever, it is a continous self managed stream". 1147 lets the folder make its log by itself, as it does its dex; both are written whole each time. To settle first: which rows are final when a run ends and which
come later (its probes' readings, a decision, a class), so that a file is only ever added to; what a reader sees of a file half a line long after a stop; and that the readers of `tools/` read a day's files as they read an archive. The rows exist (`operations/rows.py`, `reporting/study_tables.py`).

## What 1147 left, by what it is worth

**`docs/agent/HANDOVER_1147.md` has all of it**: what was measured, how a run ends today, what went wrong, the scripts.

- **End a run that goes round**, at zero temperature: `research/level_shapes.py` proves it over, thirty to sixty times earlier than today's rule on the one law tried. It needs a study of its own.
- **Class `a283415b` by itself**: read a class at the largest size where all starts have settled, and let the sheet reader stand beside the probes.
- **Runs at a very low finite temperature that had not settled after an hour and a half**, which does not say they never will: `20a19e01` (beta 72) and `e7a28ea0` (beta 13) at N=64, 14 runs, eleven of them past 100 minutes. What do they do all that time? If they go round among a few shapes as `8c17~d9612e26~d484` does at zero, `level_shapes` can say so there, though not prove an end.
- **A cheaper change in the quiet phase** yet, and then sizes above 1,024.

**201's first log** (2026-12-24 16:28) is read in 1147's notes. **Read first, if a later one or one of 200 has come**: `tools/study_201_reading.py`, `tools/study_200_reading.py`, then which chains ran longest and what they did all that time ("Long runs", System page); which laws of the dex changed their class; how `a283415b` ends at N=256 (from empty one seed of one was a closed sheet) and at 1,024, from every start.

**What 1144 and 1145 leave open.** A chain that ran under the old rule and was called at rest too early is found only by running it again, as 200 does with the dex; nothing marks such a reading in an older folder. In a dex campaign of 199 the decision
engine still buys a cut seed one long run by itself (`longer_chain`) and parks the law where that run is cut too; under `limits.one_run` no run is cut, so it does not arise. A law's larger sizes wait for its smaller ones (`SMALLER_SIZES_ENDED`), so a law with one start that takes days
stands at that size: look in the first log of 200 at how many laws wait so, and for how long. Philox has made short runs only, each the reference's to the bit: a study that asks for it wants the 14 known laws of the Boltzmann check on it first. 198's W3 asked for a lock at every
size where the 13 laws were made to lock at N=4,096 (`lattice_locks.AT_N`): the next criterion asks for it where `frozen_paper.untouched` says it holds.

## A bundle's reading, or how far a start gets

The ten builds of 2026-12-22 are made. 198's log of 2026-12-24 01:44 was read at 1145 (its notes); a later one, or 199's, is read first (below), and `tools/seeds_agree.py` with it: on 196's the seeds of a start agreed in all but 0.4% of the starts at N=4,096, so no rule was asked for; a start that splits is worth showing on
its law's page, which nothing does yet.

**What closes a sheet** (the operator's question of 2026-12-24 03:11: "almost like a torus looked at from straight above"): the videos of `a283415b` at N=64 were told apart by hand at 1145. Its graphs of least energy are all closed square sheets, by their links, squares and
Euler number: the square start's torus, one closed on a slant (fcc, seed 4), a tube 5 steps round and 22 long (triangular, seed 3) and a Klein bottle (bcc, seed 3). A law's page could say it beside each start: which closed surface, how far round, how long.
**The dashboard's passphrase login** (2026-12-23 19:30: a press answered "refused: not found"): on 1146 all six addresses the pages press take the passphrase, so it could not be shown again; a refusal now names the address it was asked at. Ask for that line if it comes back.

**The stored words.** "full" becomes what the pages already say, and "kept" is split into locked and the share left, both with the class numbers they carry. That moves class numbers, so it goes with the first new study after 198 and
not over a folder that runs.

## What every log is read for

In this order, and first how the study stands against its criterion:

1. **Its bars**: `tools/study_<n>_reading.py <log>`.
2. **What was told of its runs**: `tools/told_ahead.py <log>`: any run of a start called unable to move that moved (there must be none), and how far off the times were, by size.
3. **Where the time goes**: `tools/fleet_reading.py`, which runs were longest, and the videos asked for with how often each gave way (`evidence/operations.json`).
4. **What the draw finds**: its classes against the dex's, and whether a law scores from nothing.

**Then step 1 of the operator's order**, with these already known not to work or not to be worth it: a rule that ends a run on its own looks alone (528 wrong of 6,368 on 195); any rule tried at a finite
temperature; capping a run at two to four times its told length (it spares 1 to 3 of 422 core hours). What is open: an ETA that states its range and keeps it; a forecast by class once a class has laws
enough; the length of a start that goes on moving, which is where the hours are (229 of 280 certified core hours at 65,536 in 195).

**One switch waits on their word**, in a design's `limits`: `runs_end_as_told` (1130; 196's Q2 rules it out there). `proved_starts_run_short` (1128) is on in 197.

## The studies committed, newest first

| study | its design (`study_<n>_design.json`) | its criterion and its reader (`tools/study_<n>_reading.py <log>`, held by the freeze) |
|---|---|---|
| 202 (1148) | 201 with one law from `import/`, no draw, 64 seeds in eight batches to N=256 and three to 1,024, `limits.run_report` and `limits.lowest_by` | B1 to B5: a closed sheet of squares, one a seed, by the sweep named |
| 201 (1146) | 200 with `limits.quiet_phase`, no hand-fed laws, a search seed of its own | Q1 to Q4: as Y1 to Y4, Q3 only of runs that never went quiet |
| 200 (1145) | 199 with `limits.one_run`, `ladder.passes` 3, a search seed of its own, a dex read in | Y1 to Y4; Y2 is `a283415b` at N=64, the closed square lattice from all eight starts |
| 199 (1144) | 198 with `limits.settles_by`, without `limit_sweeps_share` and `moving_starts_run_to` | X1 to X4 |
| 198 (1139) | 197 with `limits.limit_sweeps_share` a half and `limits.runs_on_engine` vector | W1 to W7; stopped, read at 1145 |
| 197 (1135) | 196 with `engine.every_start_to` 4,096, `ladder.longest` 1,048,576, `limits.unmoved_starts_run_to` 4,096, `proved_starts_run_short` | V1 to V8; never started, V1 and V3 to V5 are asked of the later ones |
| 196 (1125) | campaign 0, 193's draw with no limit of laws on 195's rules of length, no dex | Q1 to Q8; closed (`docs/agent/past/STUDY_196_READING.md`) |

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
final merge button myself"; from 2026-12-24 20:10 the session that makes the build merges it, after its gate; `CLAUDE.md`, "Several workers, one repository"): the released commit on a branch of your
own, one commit `Build <N>`, its description the notes' opening, what moved and what the operator decides. Fetch
`main` first and rebase onto it: other workers deliver to the same repository and the operator edits on GitHub too
(the README's opening, 2026-11-24), so anything of theirs since the last build is taken into the tree before the gate
runs. From this sandbox the pull request is opened by the REST call, `gh pr create` being refused
(`docs/agent/ENVIRONMENT.md`, section 10, step 14). If `main` has moved past your number before the merge, renumber and run the gate again. Nothing is pushed to
`main` and nothing is force-pushed; the merge is the release.

The tests that read a build's number (`tests/unit/test_next_build_is_named.py`, `test_build_identity.py`,
`test_where_we_are_is_current.py`, `test_claim_ledger.py`, `test_build_cadence.py`) accept the documents naming either
the tree's build or the one being made, so a local lane is green between releases and a page left a build behind
still fails.

## What not to do

`docs/LESSONS.md` is the list, with the cases behind each. The three that cost most often: do not ask the operator to
run a query or a command of your own (what the database holds belongs in the bundle); do not ship a fix for a fault
you have not measured; and do not change scoring or decision semantics in a build about something else.
