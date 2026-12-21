# The next build is 1122

This file names the next build and says how to make it. `tests/unit/test_next_build_is_named.py` parses its first line,
which must read exactly `# The next build is <N>`, one above `BUILD_NUMBER`.

## Where to begin

**Starting cold**: bring the tree up by `docs/agent/ENVIRONMENT.md`, section 10. Then read, in this order: `docs/agent/HANDOFF.md` (where things stand, what
the data says, what is settled), this page, `docs/WHERE_WE_ARE.md`, `docs/LESSONS.md` ("From 1081"), `CLAUDE.md`. That is enough to answer the
operator. The notes of 1093 to 1097 say how the parts study 194 and 195 stand on were made; nothing under `docs/agent/past/` need be read first.

**What the operator will send**: study 195's bundles as it runs, and the dexes its folder writes; sometimes their older code (the first models and the
Relational Reality line are in `docs/origins/`). Read a bundle by `tools/study_195_reading.py` first
("Reading a study's bundle" below): a progress reading until every member is read at 65,536 or has ended, then T1 to T8 judged on the criterion
committed at 1107, and nothing else. Who left the dex and what moved: the compare page, or `tools/landscape.py` on dex 194 and the dex sent.

## 1122: on the operator's word; the series of the film is made (1116 to 1119), mended (1120) and its law page set right (1121)

**1121 set the law page right** (their word of 2026-12-21 13:13, with the page on 1120): the empty start's column was gone from the size table
because the operator had unticked it in the plots and the style rule that hides an unticked start hid its column too (`.starts-off-<start>`, from
987); it now leaves the plots alone. Each start's cell counts its seeds in words ("3 seeds", not "(3)"); the seeds column counts every seed kept
at the size once, those of chosen starts with those of every start (`start_costs.rungs`, `gsd-start-costs-4`). A film is a download, no longer
played on the page: kept in the folder's `video/` as `<law id>_N<n>_<start>_seed<seed>.mp4` (`films.video_name`, `films.keep_every_film` for
those made before), and once one is made at a cell its button is ⤓, which first asks whether to download it or make a new one of another seed
(`films.offers`, `gsd-films-2`: `made`, `making`, `seeds`).

**1120 mended what did not start** (their word of 2026-12-21 11:30: "first lets make sure the existing functionality works as expected"): with the
fleet's mode on a campaign that held nothing, the split of the slots counted no work, so two films and three pressed seeds waited with every slot
resting; the split now counts the pressed seeds beside the mode and the films (`repo.work_beside_the_mode`). **195 has ended**, but its reader
calls one law still going (679b013f2996, parked at 64 for making no work, its decision a hold); with that law counted as ended every bar holds on
its bundle of 2026-12-21 11:26 (1120's notes). The readers are held by the science freeze, so the change waits for their word (`docs/ROADMAP.md`,
"Questions for the operator"); on it, the next build applies it to `tools/study_194_reading.py` and `tools/study_195_reading.py`
(`has_ended`: the decision's action stop or done, or a terminal state), writes the freeze, and commits the reading
(`graph_scale_dynamics/resources/readings/study_195_reading.json`, as 194's at 1099) with the landscape against dex 194.

**1116 mended the free slots first** (their word of 2026-12-20 21:45, "agree with all recommendations, start building please"): the dex's open
size leads its claims and never bars an idle worker (`worker.offers`, `work_groups.above_the_open_size`; its notes). The same word settled the two
questions of this series: **one film is made at a time**, beside the study's own work, and **each build goes out as its archive and a pull request**.
**1117 made the film queued work** (`operations/films.py`, `docs/ARCHITECTURE.md`, "Films as queued work"): `films.ask(repo, law=, n=, start=, seed=)`
refuses or queues it in `auxiliary_attempts` (`work_kind` `film`) with its price; a simulation slot makes it (`executor._film_once`); `films.films_of`
lists a law's films with their state, progress, digests and file name; `films.shown` is the row as a page shows it. **1118 put the button on the
law page** (`films.offers` in its payload, `{do: 'film'}` through `focus.act`, `GET /api/focus/film` serving a made film from the blob store, the
films listed under the size table and played there; from 1121 a download, kept in `video/`). **1119 put the films on the home page**: "Now researching" shows each film being made as
its own group with a bar and its time left, and the newest films (`films.now` in the overview's `films`). The series the operator asked for at
14:41 is made; what comes next is theirs to choose (below, and `docs/ROADMAP.md`, "Questions for the operator").

**1115 made the film a tool of the tree** (`research/film.py`, `tools/film.py`, the operator, 2026-12-20 16:40: "since the video we've
approved was made here, lets make the build 1115 here still to reproduce/match that and also turn that into the handover"): a chain's
seed run again from its start, built as the fleet builds it, to its record's moves, refused where its end is not its record's; the
third cut's rules (one pace; each stage laid out until it settles; a cut with a short fade where less than half the edges are kept,
said on the frame; the law page's name, composition, rows and paper screen). `docs/TOOLS.md`, "tools/film.py";
`docs/ARCHITECTURE.md`, "The film of a run"; why and what the operator asked of it: `docs/roadmap/pictures/the_film_of_a_run.md`.
What the operator asked for next (14:41): "an additional button next to the additional seed for this start button, we want to be able
to generate this video for that specific law/rung/config/start and then it queues that work and shows it on the home page, and the
home page should imo definitely have its 'now researching' include this worker ... being able to generate this video for every
law/start/rung (we know full well that beyond certain system sizes it will take an unreasonble amount but we still want to push it as
far as the hardware currently allows)".

1. **1117: the film as queued work** (made). Read there: `jobs.kind` allows only `simulate` and `analyze`, and the central laws'
   replays are `simulate` jobs whose runs the bundle and the dex must leave out by campaign; `auxiliary_attempts`, the tree's record of
   auxiliary work, holds a film with no job, chain or reading, so a study's tables stay as they were. The record is the folder's own
   chain row; the price is the seed's own memory and chains' seconds and the layout's measured 89 bytes a pair of nodes (its time grows
   as N cubed, timed from the folder's own films); a film over the host's room is refused with the room it needs and the largest N that fits.
2. **1118: the button** (made): beside each start's "+", its refusal in its mouse-over; every film of the law listed under the table,
   a made one played there and kept across redraws.
3. **1119: the home page** (made): each film being made its own group in "Now researching", its bar and its time left at its own pace
   (`films.left_of`: the phase's own seconds a stage, then the later phases priced from the folder's own largest film), the newest films
   after it, each linking to its law's page.

**Next, each on their word** (none is begun without it): 195's final reading committed with the landscape against dex 194 (group A, item 1,
first whatever else is chosen); one film of all eight starts side by side; films at the largest N the host allows (a compiled layout past about 16,384 nodes;
today's layout holds N by N arrays, 0.13 GB each at 4,096, 2.1 GB at 16,384, 34 GB at 65,536); a film asked when the fleet has no other
work (an executor runs only while a campaign is active or probes are owed); the known answers of sparse spaces (group C, advised next after
the pictures). Every film is checked against 195's criterion: a film runs no job and writes no chain, reading or attempt.

**When a bundle of 195 comes**, it is read first ("Reading a study's bundle" below). On 1116 or later, `tools/fleet_reading.py`, "Slots
standing free while seeds waited", should show no stretch but the restarts, and no moment in which every claimable seed lay above the size the
dex was open to while slots stood free; if one shows, its cause is named to the operator and mended in a build of its own. 195's final bundle
gets its final reading (T1 to T8 judged, nothing set apart) before any other film build goes on.

## Study 195, committed at 1106 and again at 1107

| part | where |
|---|---|
| design | `study_195_design.json`: the 754 members of `dex_194_2026-12-18T23-20-51Z`, their record's seeds, all eight starts, to 65,536; the blind campaign at a law budget of 0, paused; every gate at a share of 1; `engine.any_start_climbs`, `engine.one_length_from: 1024`, `engine.no_longer_past_budget`, `limits.run_length_floor_from: 256` |
| law list | `study_195_laws.json`: the 754 members and the 306 archived laws, each with its reason |
| criterion | `study_195_criterion.json`: T1 no member differs from its record; T2 no archived law runs; T3 the floor from 256, none missed; T4 no seventh word; T5 at least 619 members read at 65,536 from some start and 402 from all eight; T6 at least 616 read again by a space probe at 4,096 or above; T7 every chain carries its start counts and its moves by kind, and they add up; T8 every stored mean is its seeds' |
| what a chain records | `decided.collect` of the design: after each chunk and at the end, to 65,536, how many of its own start's edges the graph holds, where the lost and the new ones lie, the largest piece's leaves and degrees, the accepted moves by kind; each reading names its run (`observability/course.py`, 1107's notes) |
| reader | `tools/study_195_reading.py`, held by the freeze |

Tried here at 1106 (its notes): the dex read in, 306 laws held, 754 owed, the blind campaign paused and empty, the first members matching their record.
Tried twice more at 1107 (its notes): every chain with its counts, no identity broken, every reading naming its run, every stored mean its seeds'.

**After 195**, and what else is planned: `docs/ROADMAP.md`, "Planned builds, in order".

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

    python3 tools/study_195_reading.py <bundle> --json <file>              # 195's criterion, T1 to T8
    python3 tools/start_brackets.py <bundle> --json <file>                 # every lattice start frozen, flickering or rebuilt (1108)
    python3 tools/study_194_reading.py <bundle> --json <file>              # 194's criterion, S1 to S7
    python3 tools/behaviour_reading.py read <bundle> --json <file>          # every start's word by size, the rules, the classes
    python3 tools/landscape.py <dex before> <dex after> --json <file>       # did anything change, beyond chance (1096)
    python3 tools/stopped_by_empty.py <bundle> --json <file>                # 194's laws stopped with other starts at rest
    python3 tools/study_193_reading.py <bundle> --before <dex 192> --before-bundle <192's bundle>  # 193's, R1 to R7 (its split of the floor serves S5)
    python3 tools/doubling_reading.py <bundle, or a dex from 1063>          # the last doubling of every cell
    python3 tools/repeat_reading.py <dex>                                  # which repeat readings are repeats (1065)
    python3 tools/twin_split_reading.py <bundle>                            # how often the twin split alone refuses a seed (1017)
    python3 tools/start_table.py <bundle> --measure all                     # each start of the blind draw, size by size
    python3 tools/dex.py classes <bundle> --top 30 --json <dir>/classes.json   # every law classed (13 s at 835 laws)
    python3 tools/dashboard_soak_reading.py <bundle>                        # the dashboard's soak, from its own record (1039)
    python3 tools/read_bundle.py <bundle>                                   # the first look: build, campaigns, laws
    python3 tools/catalogue_reading.py <bundle> --md <dir>/kinds.md        # every law's kind, the score in force
    python3 tools/replay_bundle.py <bundle>                                 # every decision replayed (13 s)

The readers of the older studies (172 and 188 to 192, the counters, the costs, the gates' variants, the growth): `docs/TOOLS.md`.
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
