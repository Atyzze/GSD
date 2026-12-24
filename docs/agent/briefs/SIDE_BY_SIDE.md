# Five builders and one who merges

The operator, 2026-12-24 18:07: "perhaps we want to let 8 different agents all work on their own part for it? so for that, they each need to get their own instruction set that doesnt collide with the others theirs"; 18:08: "how many concurrent build agents would be ideal". So five: the work falls into five parts that share no file, and every part that goes in needs a whole gate after it (about 45 minutes on two cores), one after the other.
At 18:40 the session that merges began all five; at 19:05, since they shared its two cores: "lets put you into merge mode and then give me 4 handover documents, 1 for each agent that i'll start each in a new conversation". So study 202 stays with the session that merges, and the other four each have a conversation and a machine of their own.

| who | brief | its branch |
|---|---|---|
| the engine | `docs/agent/briefs/ENGINE.md` | `sheet-engine` |
| fewer changes | `docs/agent/briefs/FEWER_CHANGES.md` | `fewer-changes` |
| the pictures | `docs/agent/briefs/PICTURES.md` | `pictures` |
| the operator's work | `docs/agent/briefs/OPERATORS_WORK.md` | `operators-work` |
| study 202, by who merges | `docs/agent/briefs/STUDY_202.md` | `study-202` |
| who merges | this page, "Who merges" | `build-<N>` |

## Started again by hand, if one is lost

    In github.com/Atyzze/GSD, from `main`, read CLAUDE.md and docs/agent/briefs/SIDE_BY_SIDE.md, then go on with docs/agent/briefs/<ITS BRIEF>.md from where its branch and draft pull request stand.

## What holds for all five

1. **Bring the tree up** by `docs/agent/ENVIRONMENT.md`, section 10, from `main`, which holds 1147 and this page since 2026-12-24 20:25. Read `CLAUDE.md`, then your brief. Nothing else need be read first.
2. **Change only the files your brief lists**, and new files of your own. Where another file must change, say in your pull request which line and why; who merges does it.
3. **Never touch** `BUILD_NUMBER`, `CLAUDE.md`, `docs/agent/HANDOFF.md`, `docs/agent/NEXT_BUILD.md`, `docs/WHERE_WE_ARE.md`, `docs/ROADMAP.md`, `docs/build_notes/`, `tests/fixtures/`, a frozen source (`graph_scale_dynamics/domain/science_identity.py`), or a study that runs.
4. **Open a draft pull request at your first commit**, against `main`, its title beginning with your branch's name. Its description says what works, what does not yet, what a page must say of it (two or three sentences for `docs/ARCHITECTURE.md`), and every number with what it rests on.
5. **Before you say it is ready**: merge `origin/main`; run the contract tests, your own, and every test that names a file you changed. The whole gate is run by who merges.
6. **How code is written here**: no comment and no docstring; tests that run the code; each test shown to fail without your change; the operator is "they".
7. **Say what you do not know.** A run that has not settled is not one that never will.

## Who merges

One session makes the builds (`CLAUDE.md`, "Several workers, one repository"). A part marked ready for review is its sign to begin. It reads each pull request before it takes it, one part a build, writes the shared pages and `tests/fixtures/`, runs the whole gate, starts the released archive once, opens the build's pull request and merges it (the operator, 2026-12-24 20:10: "Will you merge all pull requests for me as well please?"). No builder merges. It answers a builder's question where the operator's words
already do, and brings the rest to the operator. Its files: everything no brief lists.
