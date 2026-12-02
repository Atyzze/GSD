# Build 928: the handover: the session of 919 to 927 in the pages, the next four builds with their acceptance

**Type: a handover build, on the operator's word of 2026-12-02 05:10** ("let 928 be the handover built prepping the
new environment which context data will be filled with study 184 its report bundle"). Made on 927. No code
changes: no file a law's outputs are computed from, no page a fleet serves, no test's subject. Study 183, stalled
on 916, and study 184, not yet started, are not touched and need nothing of this build.

## Why a build of pages

One context made 919 to 927 in a day and a night and will not make 929. What it knew that the pages did not say in one
place: that study 183 is over and why, that the next thing to arrive is study 184's bundle and how it is read,
what 923 to 927 found, what is still not known, what was answered to the operator, and that `main` is nine builds
behind the newest branch while the pull requests stand open. A context that starts cold reads four pages first;
this build makes those four say it, and tries the first thing such a context does: bring the environment up from
the repository alone.

## What changed

**1. `docs/agent/HANDOFF.md`, "In five minutes"**, written again (8.3 KB where it was 11.1): what is asked; what
runs and what the next context begins with (study 184's bundle, its two commands); how a study goes now, with
927's step, the law a folder cannot run and the zoning's end in it; the register and the pages in five lines;
what 923 to 927 found, each in a sentence; what is **not found**, so not assumed (whether an edge belongs to the
law or to its seeds, whether one seed classes a law as three would, why no two central laws share a class, what
927's mends do on a host, whether 184's bands are right); what was **answered to the operator**; what to build;
what went wrong. "Start here" says which branch to clone while the pull requests stand open.

**2. `docs/agent/NEXT_BUILD.md`: the next four builds, each with its acceptance.** 929 what study 184's bundle
asks for (each failing prediction mended with a test that fails without the mend, a dex of 927 read in as
recorded in a test); 930 what is left of a push's reach; 931 the zoning as a benchmark, its first number the time
184 took to search a recorded zone again; 932 a zone searched on other seeds, which needs a campaign that can be
told its first seed. "Where to begin" says how a stall is found in a bundle, as 183's was.

**3. `docs/ROADMAP.md`**: the plan renumbered behind those four. **4. `docs/WHERE_WE_ARE.md`**: what comes next,
the decision in front of the operator. **5. `docs/OPERATIONS.md`**: "Starting study 184", what to put where and
what to expect, which 927 did not carry. **6. `docs/agent/WORKING_WITH_THE_OPERATOR.md`**: what the session
added (a stall reported as it is proven; a claim taken back at once with its number; a plan reordered mid-build
with nothing thrown away; a handover theirs to call). **7. `docs/HISTORY.md`**: the handover under their words of
05:10.

**8. The environment, tried from the repository alone** (`docs/agent/ENVIRONMENT.md`, section 10). A fresh clone
of `build-927` (the newest branch; `main` is 918) was brought up by `tools/prepare_environment.sh` with nothing
else, beside the working tree, with a venv, prefix, scratch, `bin` and CA of its own (`GSD_VENV`, `GSD_PREFIX`,
`GSD_SCRATCH`, `GSD_BIN`, `GSD_CA`): every step done, the quick check 329 passed and 41 xfailed in 259 s. **Its
full lane is not green**: run twice, 4,509 passed, 41 skipped and 1 failed both times (1,560 s and 1,605 s):
`tests/integration/test_a_restart_makes_a_new_admin_link.py`, a fleet that did not go down within the test's 300
s. Alone on the same clone the test passes in 62 s, and in the working tree's gate its three stops take 124 s
together. The clone's lanes ran every long test about a quarter slower than the working tree's. The sandbox
restarted once under the first attempt (the RAM scratch emptied, every process ended): the script run again
brought the clone back in nine minutes.

## What it does not do

- **It reads nothing of study 184.** The study is not started.
- **It builds none of what it lists.** 929 to 932 are the next context's.
- **It finds none of the things not found.** They are named where the next context will meet them.
- **It does not find why that one test times out in the clone's lane**, and does not mend it: no test's subject
  changes in a build of pages. It is the first thing 929's context checks on its own clone.
- **The clone was brought up in the sandbox that made 927**, not in a new session: the packages, the Rust
  toolchain and uv's cache were already there. A session with none of them runs step 1 and a cold step 5 as well.

## For the operator

Nothing to apply: a folder on 927 gains nothing from 928. Merge it so the next context starts from these pages.
Study 184 starts on 927 (`docs/OPERATIONS.md`, "Starting study 184"); the first bundle after its Dex page says the
zoning is done is what the next build begins with.

## Acceptance, line by line

| what | where it is held |
|---|---|
| the read-first pages name the build, the next build and what runs | `tests/unit/test_where_we_are_is_current.py`, `tests/unit/test_next_build_is_named.py` |
| they stay small enough to read first | `tests/unit/test_the_read_first_set_is_small.py` |
| every tool has its section, no page names a thing the code lacks | `tests/unit/test_the_pages_say_what_the_code_does.py`, `tests/contract/` |
| a fresh clone comes up from the repository alone | this page, "What changed", 8: it does, and its lane fails one test of 4,551 |
| no code changed | the science freeze and the build's file list in the gate |
| the full lane green | the Verification below |

## Verification

4510 passed, 41 skipped in 1478.58s (3 lanes at once)
