# Four builders and one who merges

The operator, 2026-12-24 18:07: "perhaps we want to let 8 different agents all work on their own part for it? so for that, they each need to get their own instruction set that doesnt collide with the others theirs"; 18:08: "how many concurrent build agents would be ideal". Four beside one who merges: the work falls into four parts
that share no file, and every part that goes in needs a whole gate after it (about 45 minutes on two cores), one after the other.

| who | brief | its branch |
|---|---|---|
| the engine | `docs/agent/briefs/ENGINE.md` | `sheet-engine` |
| fewer changes | `docs/agent/briefs/FEWER_CHANGES.md` | `fewer-changes` |
| the pictures | `docs/agent/briefs/PICTURES.md` | `pictures` |
| the operator's work | `docs/agent/briefs/OPERATORS_WORK.md` | `operators-work` |
| who merges | this page, "Who merges" | `build-<N>` |

## What the operator pastes into each of the four

    In github.com/Atyzze/GSD read CLAUDE.md and docs/agent/briefs/SIDE_BY_SIDE.md, then do docs/agent/briefs/ENGINE.md.
    In github.com/Atyzze/GSD read CLAUDE.md and docs/agent/briefs/SIDE_BY_SIDE.md, then do docs/agent/briefs/FEWER_CHANGES.md.
    In github.com/Atyzze/GSD read CLAUDE.md and docs/agent/briefs/SIDE_BY_SIDE.md, then do docs/agent/briefs/PICTURES.md.
    In github.com/Atyzze/GSD read CLAUDE.md and docs/agent/briefs/SIDE_BY_SIDE.md, then do docs/agent/briefs/OPERATORS_WORK.md.

## What holds for all four

1. **Bring the tree up** by `docs/agent/ENVIRONMENT.md`, section 10, in a sandbox of your own, from `main`. Read `CLAUDE.md`, then your brief. Nothing else need be read first.
2. **Change only the files your brief lists**, and new files of your own. Where another file must change, say in your pull request which line and why; who merges does it.
3. **Never touch** `BUILD_NUMBER`, `CLAUDE.md`, `docs/agent/HANDOFF.md`, `docs/agent/NEXT_BUILD.md`, `docs/WHERE_WE_ARE.md`, `docs/ROADMAP.md`, `docs/build_notes/`, `tests/fixtures/`, a frozen source (`graph_scale_dynamics/domain/science_identity.py`), or a study that runs.
4. **Open a draft pull request at your first commit**, against `main`, its title beginning with your branch's name. Its description says what works, what does not yet, what a page must say of it (two or three sentences for `docs/ARCHITECTURE.md`), and every number with what it rests on.
5. **Before you say it is ready**: merge `origin/main`; run the contract tests, your own, and every test that names a file you changed. The whole gate is run by who merges.
6. **How code is written here**: no comment and no docstring; tests that run the code; each test shown to fail without your change; the operator is "they".
7. **Say what you do not know.** A run that has not settled is not one that never will.

## Who merges

One session makes the builds (`CLAUDE.md`, "Several workers, one repository"). It takes a part when it is ready, one part a build, writes the shared pages, runs the whole gate and opens the pull request the operator merges. Between two parts it makes study 202 and the reader of its log, tells the program the lowest energy of `ad81c988`
(`research/degree_screen.py`), and lets `research/closed_sheets.py` say the Betti numbers. Its files: everything no brief lists.
