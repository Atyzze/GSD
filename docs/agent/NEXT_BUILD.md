# The next build is 929

This file names the next build and says how to make it. `tests/unit/test_next_build_is_named.py` parses its first line,
which must read exactly `# The next build is <N>`, one above `BUILD_NUMBER`.

## Where to begin: study 184's bundle, then the builds in order

**Starting from nothing but the repository or the archive** (the operator, 2026-11-24 23:00): bring it up by
`docs/agent/ENVIRONMENT.md`, section 10. Then `docs/WHERE_WE_ARE.md`, `docs/agent/HANDOFF.md` ("In five minutes"),
`docs/agent/ZONE_MAP.md` and this page, in that order, and `CLAUDE.md`'s rules for a shared repository. 871 to 928
are made (`docs/build_notes/`); 871 to 918 are on `main` (#18 to #55); the pull requests of 919 to 928 (#56 to
#65) are stacked, each on the one before. **While they stand open `main` is build 918**: clone the newest
`build-<N>` branch (`git ls-remote --heads origin 'build-*'`) and branch from it; once they are merged, from `main`.
At 928 a fresh clone's full lane failed one test of 4,551, twice, that passes alone and in the working tree's
gate (`tests/integration/test_a_restart_makes_a_new_admin_link.py`: a fleet not down within its 300 s): if yours
does too, run it alone, and find why before the first release.

**Study 184** (927) is 183's design on four new seeds, 183's last dex read in: the same laws on the same seeds,
so what reads differently is a build's fault. The operator starts it; its first bundle after the Dex page says
the zoning is done is what 929 begins with. Read it before anything is built:

    python3 tools/study_184_reading.py <bundle>      # P1 to P9, each holding, failing or not yet
    python3 tools/schemes_compared.py <bundle>       # the bundle under every scheme, no run
    python3 tools/dex.py register <dex>              # the dex as zones: status, readings by size, classes found
    python3 tools/read_bundle.py <bundle>            # build, campaigns, laws

Say first, in one plain sentence, how 184 stands by its criterion. Then the cause of each prediction that fails:
P6 names a failing step or part with the last line of the tree it went through (`focus.json`: `failing`,
`failed_before`, `parts_failing`, `parts_failed`); P1 failing means a build between 916 and 927 changed a chain,
the first thing to find; P7 and P8 are read from each campaign's `evidence/system.json`. **How a stall is found
in a bundle** (as 183's was): the stamps every finished step writes (`zone_first.at`, `waits.at`) against the
bundle's time; a law inserted by a step that never saved (`tables/laws.ndjson.gz` against `focus.json`); the one
law on the focus's own list (`lists.focus`) and its decision (`tables/decisions.ndjson.gz`); then the step
replayed on the build the host runs (`git archive <its commit>`), the bundle's chains standing in for the
database. A bundle is the operator's data: unpack it outside the tree and read it with `python3 -I`. **What a
bundle still cannot show**: the controller's other ticks (the push's ladder, the scouts, the paper beside the
runs, the dex pass) each catch their own failure and write it to the controller's log alone
(`push_ladder_failed`, `scouts_failed`, `paper_shadow_failed`, `dex_failed`). If 184 stalls after its zoning,
with P6 holding, ask the operator for those lines first.

**The builds, in order** (`docs/ROADMAP.md`, "Next, in order"). Each is one pull request. Say before a build is
released what of its plan it does not make (`docs/LESSONS.md`, 916's seventh).

**929, what study 184's bundle asks for.** Each prediction that fails, found and mended with a test that fails
without the mend; the bands of P3, P7 and P8 set again if 184 shows them wrong, in a new criterion for the study
after it and never in 184's; the dex 184 wrote read by `tools/dex.py register`, and a made-up study in a test
reading such a dex in **as recorded**, no law run again; the controller's other ticks made to say a failure as
the focus's step does since 927, on Home and in the bundle. If every prediction holds: the map of zones is the
study's result, written for the operator in one page of plain words, zone by zone. **Acceptance**: the bundle's
reading in the notes, prediction by prediction; a test for each mend; a dex of 927 read in as recorded in a test.

**930, what is left of a push's reach** (the operator, 2026-12-02 05:08: it "can wait until our zoning loop is
perfected"; 925 made its room, its two reserves and its refusal, `operations/push_reach.py`, on a made-up host
only): a size between rungs when it gains a tenth or more over the rung below, run and probed but kept out of the
frozen score; the first seed that finishes read at once; a zone verified from the ground up to a size worth its
cost (2026-12-01 15:29: "stop at reasonable lower limits since pushing all to 1M is not feasible"). Read first
what the first push that asks for a reserve did on the host. **Acceptance**: a size between rungs run in a test
and absent from the score; a rung read in a test when one of its three seeds is done; a zone verified to the size
its limit allows and no further.

**931, the zoning as a benchmark**: its unit a zone verified again by each engine, no database, a spec and a
conformance test; its first number the time study 184 took to search a recorded zone again. **Acceptance**: one
recorded zone of 184's dex verified by the Python and the Rust engine from the spec alone, the same to the bit.

**932, a zone searched on other seeds**: a campaign runs only its first seeds today; with a first seed it can be
told to start from, a study reads 184's zones on seeds 3 to 5 and says, edge by edge, whether an edge belongs to
the law or to the seeds it was found on (904 made a step's judgment know its seeds' spread,
`docs/agent/ZONE_MAP.md`, item 9; whether an edge moves on other seeds has not been run). **Acceptance**: a design
that names its first seed, a test that two campaigns of one law on different seeds share no chain, a criterion
committed before the study.

**The planted control and the keepers (923, 924, 926)**: the moves reach a known labelled graph from empty inside
the budget to 1,024; the lattice law keeps a torus given whole and mends none given damaged; of 150 parked
keepers on 175 lattices none mends a damage of 1 edge in 256. A harness of that kind: criterion committed, then
its runs; every ending made to happen once, small, first; a band set from the smallest move the mechanism has;
the engine called as a job calls it, with the survey's cap and budget (`docs/LESSONS.md`).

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
