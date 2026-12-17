# The next build is 1097

This file names the next build and says how to make it. `tests/unit/test_next_build_is_named.py` parses its first line,
which must read exactly `# The next build is <N>`, one above `BUILD_NUMBER`.

## Where to begin: 1097, 194 read whole

**Starting cold**: bring the tree up by `docs/agent/ENVIRONMENT.md`, section 10. Then read, in this order:
`docs/WHERE_WE_ARE.md`, `docs/agent/HANDOFF.md` ("At 1096, first" and "In five minutes"), this page,
`docs/build_notes/BUILD1096_NOTES.md` and `docs/build_notes/BUILD1095_NOTES.md` whole, `docs/paper/SKELETON.md`,
`docs/LESSONS.md` ("From 1081"), and `CLAUDE.md`.

**What is running**: study 194 on the host, started on 1093 on 2026-12-16 at about 19:08 with dex 193 of 09:14Z in its
`import/`, 16 workers; 1095 or 1096 is unpacked over its folder when the operator does it. The dex is expected done on Thursday
evening, the listed laws on Friday (as told on the 16th at 19:45, before 1094's order).

**Its second bundle, of 14:40Z** (2026-12-17), is read for `eb08` and the fault of 1096's part 3 alone.

**1097** reads 194's next bundle, its dex or its list done: `python3 tools/study_194_reading.py <bundle>` (S1 to S7; a progress reading while any
law is still going) and `tools/behaviour_reading.py read`. The dex first: S6 (a law that differs is looked at before
anything else), up to which N its laws matched, and which laws S7 names as ended below 65,536, the start from empty not at
rest among them (below). Then S1 said, its wrong starts named and looked at, and the classes read again on new seeds
counted. Where S1 holds, the build after arms the rule: a start it calls does not run 16,384 or 65,536, but for a share
let through that keeps it checked; where it fails, what its wrong starts have in common is read first, and nothing is
armed.

**Its first bundle, of 2026-12-17 12:00Z, on 1093, read while it runs** (a progress reading, no
bar judged): 328 of 1,060 laws at 65,536, all from the dex; none of the 350 listed laws has run. **S6**: 413 laws compared, none
differs. **S1**: wrong on 3 of 1,282 starts (0.23%, the bar 1%), 74% of the hours at 65,536 spared; on every law of the dex, those
the rule was made on too, 22 of 1,733 (1.27%) in 11 laws, 13 of them in two: `522fe51d`, certified at 1,024 and 4,096 after 1,920
moves a node where 256, 16,384 and 65,536 needed up to 7,680 (its degree 2.05 there, 2.01 after the longer run), so a run cut
short and no behaviour; `61db4dbc`, its degree still rising with N. **S5**'s four certified chains are under their floor by 0.1%
to 3%; its other 413 were refused and never read. Tried and dropped: the growth of reach from 1,024 to 4,096 does not tell which
dark start reads at 65,536. `tools/stopped_by_empty.py` names 19 laws for 195 so far.

**Study 195** (the operator, 2026-12-17 10:44 and 14:47) runs on the rules of 1095 and 1096: its design sets
`engine.any_start_climbs` and `engine.one_length_from: 1024`, with `limits.run_length_floor_from: 256`, and it
begins with the laws 194 stopped because their start from empty was not at rest (`python3 tools/stopped_by_empty.py
<194's bundle> --json <file>`). 194 finishes under the rule it started with. What else 195 asks follows from 194's reading
and is proposed to the operator before it is committed.

**Proposed at 15:47 on 2026-12-17, waiting for the operator's word: a law can retire** (of `eb08`: "its almost as if we're missing a
mechanism to remove a law from the dex? ... probably something to address in study 195 instead perhaps or?"). Nothing takes a law
out: one that is in is run again by every study. `eb082bac` came in with 187 on a score of 1 read before only runs at rest counted;
191 to 193 found no start of it at rest and carried it. The proposal: its record stays, it is not run again once every start at
N=4,096 is empty, full or in pieces under half the graph, listed with its reason, one press brings it back; and no longer run is
bought in the blind rule where the budget, not the length, ended every seed (193: 53 seeds tried, 1 at rest). Measured on 194's bundle of
14:40Z: 50 of 632 laws of the dex read at 4,096 are so; 3 showed anything higher, each a larger piece from random; they took 22 of
the 222 hours above 4,096. 1097 builds it if the answer is yes.

**The landscape before and after a change of the rules** stands since 1096 (`docs/ARCHITECTURE.md`, "Did anything change in the
landscape?"). For a new term or directed graphs what is left: the term itself, off at zero with the same random numbers
drawn in the same order; how the eight starts and the four probes are read on directed graphs (the operator, 13:10: "for later").

**Waits still without a bar or a time** (the operator, 2026-12-16 20:08: "anywhere we have to wait more than our regular 4s
interval, we want a progress bar + an eta"): the folder's start in the terminal with its calibration and the reading of a
dex in `import/`; a study bundle being made (shares, no time); a page that takes longer than four seconds to load.

**After it** (`docs/agent/PLAN_1091.md`): the skeleton's figures in the tree, the clean's second part, the claims as
prose, directed graphs' known answers, each on the operator's word.

**Before a release** (1082 was refused twice): a page of the build may name only tools that exist at it; nothing else
runs on the two cores while the gate runs.

## The plan from 1081

`docs/agent/PLAN_1081.md`, proposed at 1081: 1081 to 1090, the handover at 1090. It replaces the plan proposed at
1080. `docs/agent/PLAN_1074.md`: 1074 to 1080, made.

## The plan from 1074, made

`docs/agent/PLAN_1074.md`, proposed and taken up at 1074. `docs/agent/PLAN_1068.md`: 1068 to 1073, made.

| build | what | done when |
|---|---|---|
| 1074 | the dex's gates committed for 193 before it is read; the report pointer's race; the power line a status | made |
| 1075 | the Dex page's strip, the phases folded under it, named as steps; the Explorer kept | made |
| 1076 | 193's first bundle read, R1 first; the dex's gates committed again and read; `/api/focus` made small on its focus | made (192's close waits for its last bundle) |
| 1077 | the floor by its order: a size waits for its smaller sizes in its campaign, a run reads its floor at its start, R1 says why | made |
| 1078 | the compute of the classes' edges: a cut of a quarter or none; a reading that moves as a coefficient is stepped, watched | made: no edge map saves 40%, 27 of 38 lines move before the word |
| 1079 | progress and times per law, start and seed, projected over N; 194's design from 193's result | made: the law's page with every seed and start; 194 proposed, not committed |
| 1080 | the handover, with a consolidation | made |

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
and not judged (`docs/OPERATIONS.md`, "Reading what the operator sends"). 171's numbers are in 838's notes and 172's
in 839's, 173's predictions in `study_173_criterion.json`; no bundle is in the tree.

    python3 tools/study_192_reading.py <bundle> --dex <its dex> --uploaded dex_191_2026-12-10T22-17-49Z.tar.zst   # 192's criterion, E1 to E7
    python3 tools/study_193_reading.py <bundle> --before <dex 192> --before-bundle <192's bundle>  # 193's, R1 to R7
    python3 tools/early_gate.py <bundle> <its dex> --leave-out <dex 192>       # 193's dex gates, G1 to G3 (1074)
    python3 tools/doubling_reading.py <bundle, or a dex from 1063>          # the last doubling of every cell
    python3 tools/repeat_reading.py <dex>                                  # which repeat readings are repeats (1065)
    python3 tools/compression_prediction.py read <its dex>                  # 1045's behaviours' rules, C1 and C2
    python3 tools/twin_split_reading.py <bundle>                            # how often the twin split alone refuses a seed (1017)
    python3 tools/start_table.py <bundle> --measure all                     # each start of the blind draw, size by size
    python3 tools/dex.py classes <bundle> --top 30 --json <dir>/classes.json   # every law classed (13 s at 835 laws)
    python3 tools/dashboard_soak_reading.py <bundle>                        # the dashboard's soak, from its own record (1039)
    python3 tools/read_bundle.py <bundle>                                   # the first look: build, campaigns, laws
    python3 tools/catalogue_reading.py <bundle> --md <dir>/kinds.md        # every law's kind, the score in force
    python3 tools/replay_bundle.py <bundle>                                 # every decision replayed (13 s)

The readers of the older studies (172 to 190, the counters, the costs, the gates' variants, the growth): `docs/TOOLS.md`.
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
