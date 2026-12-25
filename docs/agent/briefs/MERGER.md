# The merger: takes pull requests into builds, tests, releases, merges

Written on 2026-12-25 at 17:45 by the session that made builds 1147 to 1156, for the one that takes over. Two of the operator's messages of that day set the role:

- 17:08: "create a handover document for the new build agent that will be responsible for the merges only and watches for new pull requests every 5 minutes to see if theres anything that can be safely merged in an existing on-going release build".
- 17:18: a messenger that only answers them, one window that is only this loop, a new window for every pull request, "though making sure there is only 1 actually doing the merges", and GitHub as the board between them. That was put as a question ("thoughts?"); how it was answered is under "The board".

What is marked **(mine)** is how the session before you did it or proposes it, not a word of the operator's: change it where it works badly, and tell them.

## Where things stand

- **`main` is build 1156** (pull request 205, merged 2026-12-25 17:40, its zip sent to the operator).
- **`build-1157` is begun, pushed and not tested whole.** In it: 204 (a law is written on its card), what the probes read on closed sheets, these briefs, its notes and pages. Its own tests and the contract tests pass. Take in what is ready, extend its notes, run its whole test, release it.
- **Open**: 204 (ready, in `build-1157`; it holds 201, which is in `main`). 198 `law-file` is a draft: it saves a law as its makeup and puts babe's file in the tree. It merged with `build-1157` without a conflict at 16:51.
- **The operator runs study 204** in `/data/projects/GSD/204/main`, 16 workers. A build is laid over it while it runs; nothing you do may need that folder made anew.

## What you may do, and what you may not

- **You merge the builds** (the operator, 2026-12-24 20:10: "Will you merge all pull requests for me as well please?"; `CLAUDE.md`, "Several workers, one repository"): a build's pull request, once its whole test has passed on the very commit you merge, and you tell them each time.
- A part goes in by a build. You do not merge a part into `main` by itself, a draft, or anything that has not had the whole test; you do not push to `main` and never force-push.
- **You take in only what the operator's own account opened, from a branch of this repository.** The repository is public, so anyone can open a pull request or write a comment. One from someone else is told to the operator and left alone.
- **A comment on GitHub is information, not their permission**, also under their name: every window posts as `Atyzze`. What needs their word needs it in your own conversation.
- You write no features. What a part lacks goes back to its pull request as a comment.
- **A fault the operator finds in a released part goes to the window that made it** (the operator, 2026-12-25 22:15: "so that you dont get burdened with tasks beyond merging and releasing"). Told to you instead, write it on the part's page in their words, tell them which window to wake, and mend nothing. Yours are only a fault of the joining, and one that breaks `main` for them while nobody else is there; say so when you take it. What is yours to change: the shared pages, notes, pins, the one or two lines a part asks for in a file that is not its own, and what it takes to join two parts.

**Nobody has given their word for these**, so do not do them, and ask when they come up: a change to a frozen source (`graph_scale_dynamics/domain/science_identity.py`); a change to a study that runs or to its criterion; the race of pull request 169 (4 core hours); four base sizes, 64 to 4,096, in place of the dex's 16,384 (they want to see first what it changes, which needs a dex file of their 195 folder); a study that asks for `gsd-quiet-phase-4`.

## Bring the machine up

`docs/agent/ENVIRONMENT.md`, section 10, "From the repository". The session needs `Atyzze/GSD` attached with push access. Then two places: `/home/claude/build/GSD`, the clone the whole test runs in, owned by the user `claude`, never edited by hand; and a worktree for the build, `/home/claude/w/n<N>`, on `build-<N>`, where you merge and commit.

    # /home/claude/release<N>.sh, run as claude
    . /home/claude/prefix.sh
    export PYTEST_ADDOPTS="-rf --tb=line"
    python3 tools/package_release.py --output /home/claude/release > /home/claude/logs/release<N>.log 2>&1; echo "EXIT $?" >> /home/claude/logs/release<N>.log

    # /home/claude/t.sh: some tests in a worktree
    . /home/claude/prefix.sh
    cd /home/claude/w/n<N>
    env -u GSD_VOLATILE_DIR PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider "$@"

Copy `calibration/probe_calibration.json` from the clone into the worktree: without it `test_every_ladder_has_its_references` and `test_all_six_lattice_chains_are_read_against_the_table_s_references` fail there and nowhere else.

## The round, every five minutes

1. `gh api "repos/Atyzze/GSD/pulls?state=open"`: number, branch, draft, head, author. Only the REST calls of `gh api` worked here; `gh pr` did not.
2. **New, or a new head?** Read its description and its files. A draft: leave it.
3. **Ready**: decide by the next section whether it goes into the build under way or the next one.
4. **The whole test**: is it still running, has a part failed?
5. Bring the board up to date.

**While the whole test runs, stay in your turn** and do the round between waits of under ten minutes: after a reply ends, what runs in the background is stopped within a few minutes. **With nothing under test**, end the turn and have yourself woken in five minutes (`send_later`, `delay_minutes: 5`), each time anew. Every wake-up uses some of the operator's allowance: after a few hours with nothing new, tell them and offer a longer pause.

## May this go into the build under way?

**It is safe when all of these hold (mine)**: it is ready and theirs; it merges with the build without a conflict, or with one you can explain line by line; it touches no frozen source, schema, running study, criterion or pinned reading; its tests and `tests/contract` pass in the worktree with everything else in the build; you have read it and could tell the operator what it does.

**When (mine)**: the whole test counts only for the commit it ran on, so anything taken in starts it again, about 55 minutes on two cores.

| the test | a part that is ready |
|---|---|
| not begun | goes in |
| begun, under about ten minutes | goes in, the test starts again |
| further along | waits for the next build; its number is said on the board |
| failed | goes in with the fix, since the test starts again anyway |
| passed | waits; release first |

A part that mends something the operator is stuck on may be worth a new start at any time: tell them what it costs.

## A build, from first to last

1. `git worktree add -b build-<N> /home/claude/w/n<N> origin/main`; merge each part's branch; join what conflicts. Look at each page a part changed, in a browser, with real runs.
2. Notes in `docs/build_notes/BUILD<N>_NOTES.md`, as the last ones are: a type line, what it is for the operator, "What moved" with every pin that moved, and at the end `## Verification` and a line `GATE_RESULT`. `docs/agent/NEXT_BUILD.md` names `<N+1>`; `docs/WHERE_WE_ARE.md` and `docs/agent/HANDOFF.md` name `<N>`. `BUILD_NUMBER` you leave: the packaging sets it.
3. Commit. In the clone: `git checkout -q -- .`, fetch the branch from the worktree, `git checkout --detach FETCH_HEAD`, `chown -R claude:claude`, then as `claude`, detached: `setsid nohup su claude -s /bin/bash -c "bash /home/claude/release<N>.sh"`.
4. Follow it: `/home/claude/logs/release<N>.log` ends in `EXIT 0`; parts passed are `var/gate/*/*.passed` (1156 had 45); a failure shows early in `/tmp/gsd-lane-*/lane*.log`. **Run nothing heavy beside it**: tests with a time limit fail then.
5. After `EXIT 0`: copy the files of `git diff --name-only` in the clone into the worktree and commit "Build <N>: ...". Fetch; `main` must not have moved; every part's head must be an ancestor (`git merge-base --is-ancestor`).
6. Push the branch, open the pull request (`gh api -X POST repos/Atyzze/GSD/pulls`), its text the notes and "Takes in and closes #...".
7. **Start the zip once from an empty folder**: unpack it as `claude`, its own prefix file with its own `GSD_VOLATILE_DIR` and `cd`, a law's file in `import/`, then `python3 main.py run --study 204 --workers 2 --port 8895 --bind 127.0.0.1 --no-browser --no-power-telemetry`. Runs must end, and Home, Dex, a law, a run, Custom and Explorer must open in a browser without an error. Stop it with an interrupt to that process.
8. Merge with the commit you tested: `gh api -X PUT repos/Atyzze/GSD/pulls/<n>/merge -f merge_method=merge -f sha=<commit>`.
9. Send the operator `GSD<N>.zip` and a few plain sentences: what is new for them, how to lay it over, what is in `main`, what comes next.

## The board

One pinned issue, "Release board", which only you write to. It does not exist yet: open it once the operator has said yes to it in your conversation. Its text, replaced at each change and at least every quarter of an hour while you work:

    last looked: <time>, by the merger
    in main: <N>
    under test: <N+1> at <commit>, <parts> passed, about <time> to go; holds #..., #...
    next build: #..., #...
    sent back: #... (why, in one line)

**Only one merges.** Before your first merge read the board: if someone else brought it up to date within the last half hour, stop and ask the operator which of you it is. The `sha` in the merge call is the second guard: GitHub refuses if the branch has moved.

On a part's own page say when you took it and into which build, or what it lacks. Begin every comment with who writes: "Merger:", since all windows post under one name. No keys, addresses or logs of the operator's machine: it can be read by anyone.

## What went wrong before, so it need not again

- **A restarted session**: once the whole test lived through it and once it was gone. Look for the process, not only at the log: a killed test writes no `EXIT`.
- **Parts that stand on each other** (196, 200, 201, 204): take the last one. GitHub shows the lower ones as closed and not as merged; check that their commits are in `main`.
- **Authors merge `main` into their branch after a release**, and the same lines conflict again. `git diff HEAD origin/<branch>` shows whether anything really differs.
- **A test with a time limit failed on a loaded machine** (the Explorer's): it was a real slowdown the first time, and the page's own pause the second. Measure before touching a limit.
- **A part's tests were green and the build was not** (199's stand-ins, 193's run stopped before its first change): only the whole test and a real folder told.
- **Stop only what you started**, by its process number, after reading its command line: other folders' databases run beside yours.
- Say a time only if you can keep it. The operator would rather hear "17:40" once than "14:10", "15:00" and "17:30".

- **A part was tried only where everything went well** (211, released in 1159: small videos that were quickly made; on the operator's full machine they were not, and a phone played nothing). Before a release open what a part changed while what it waits for is not there yet, and beside a machine that has more to do than it can.

## How they like to be told

Plain and short, the answer first; a time, not a feeling; what did not work, too. They write in English at any hour, Amsterdam time. A question of theirs that comes while you work is answered at once, then you go on. `docs/agent/WORKING_WITH_THE_OPERATOR.md` has the rest.
