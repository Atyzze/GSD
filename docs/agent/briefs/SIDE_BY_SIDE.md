# Five builders and one who merges

The operator, 2026-12-24 18:07: "perhaps we want to let 8 different agents all work on their own part for it? so for that, they each need to get their own instruction set that doesnt collide with the others theirs"; 18:08: "how many concurrent build agents would be ideal". And 18:40, to the session that merges: "how about you become the manager of the other 5 agents that you instantiate for me?" So five, started and checked by it: the work falls into five parts
that share no file, and every part that goes in needs a whole gate after it (about 45 minutes on two cores), one after the other.

| who | brief | its branch |
|---|---|---|
| the engine | `docs/agent/briefs/ENGINE.md` | `sheet-engine` |
| fewer changes | `docs/agent/briefs/FEWER_CHANGES.md` | `fewer-changes` |
| the pictures | `docs/agent/briefs/PICTURES.md` | `pictures` |
| the operator's work | `docs/agent/briefs/OPERATORS_WORK.md` | `operators-work` |
| study 202 | `docs/agent/briefs/STUDY_202.md` | `study-202` |
| who merges, and manages the five | this page, "Who merges" | `build-<N>` |

## Started again by hand, if one is lost

    In github.com/Atyzze/GSD, from branch build-1148, read CLAUDE.md and docs/agent/briefs/SIDE_BY_SIDE.md, then go on with docs/agent/briefs/<ITS BRIEF>.md from where its branch and draft pull request stand.

## What holds for all five

1. **Bring the tree up** by `docs/agent/ENVIRONMENT.md`, section 10, from branch `build-1148`, which holds 1147 (from `main` once both are merged). Read `CLAUDE.md`, then your brief. Nothing else need be read first.
2. **Change only the files your brief lists**, and new files of your own. Where another file must change, say in your pull request which line and why; who merges does it.
3. **Never touch** `BUILD_NUMBER`, `CLAUDE.md`, `docs/agent/HANDOFF.md`, `docs/agent/NEXT_BUILD.md`, `docs/WHERE_WE_ARE.md`, `docs/ROADMAP.md`, `docs/build_notes/`, `tests/fixtures/`, a frozen source (`graph_scale_dynamics/domain/science_identity.py`), or a study that runs.
4. **Open a draft pull request at your first commit**, against `build-1148`, its title beginning with your branch's name. Its description says what works, what does not yet, what a page must say of it (two or three sentences for `docs/ARCHITECTURE.md`), and every number with what it rests on.
5. **Before you say it is ready**: merge `origin/build-1148`; run the contract tests, your own, and every test that names a file you changed. The whole gate is run by who merges.
6. **How code is written here**: no comment and no docstring; tests that run the code; each test shown to fail without your change; the operator is "they".
7. **Say what you do not know.** A run that has not settled is not one that never will.

## Who merges

One session makes the builds (`CLAUDE.md`, "Several workers, one repository"), and it started the five. It reads each pull request before it takes it, one part a build, writes the shared pages and `tests/fixtures/`, runs the whole gate, starts the released archive once, and opens the pull request the operator merges. It answers a builder's question where the operator's words
already do, and brings the rest to the operator. Its files: everything no brief lists.
