# GSD roadmap

What is open, in order; how builds are paced; and the constraints every build keeps. What the data settled is
`docs/RESEARCH_METHOD.md`; the operator's standing decisions are `docs/HISTORY.md`, "The operator's standing decisions".

## The thread

**A complete list of what these laws do, and what says it early**: "to optimally classify/index/identify all the observed behavior and to see if we can find
anything reliable to help predict higher N behavior faster/earlier ... or instead simply arrive at a complete description/list of all observed behavior" (the
operator, 2026-12-16 10:36). Three steps:

1. **The dex made right**: every law of it read at every size from every start, on runs long enough (194, read at 1099; then 195, on 1106), and only the laws
   a probe reads kept in it (1104).
2. **The same landscape with something new in it, compared by itself** (2026-12-17 11:16: "We can see whether or not anything changed in the landscape at all"): a
   directed graph with a complex number on every edge; the curvature term, kept out of the draw since 2026-11-15, they asked about again on 2026-12-15.
3. **The paper from the dex**: its claims, their readers and what each lacks are `docs/paper/SKELETON.md` (1089).

November's plan for the paper (three studies A, B and C, A a blind draw of 100,000 laws) was not taken back, and has no date: the dex goes first since 2026-12-12, and 193's
10,000 laws are the newest full draw. It stands whole, with its rules for A, in `docs/agent/past/ROADMAP_BEFORE_1098.md`, "The thread".

## Questions for the operator

Only what nobody but the operator can say, in plain words; a question leaves when it is answered, the answer going to `docs/HISTORY.md`, "The operator's
standing decisions". **Before a question is asked** it is looked up there, in `docs/agent/HANDOFF.md`, "Settled", and in the last design that met it (1097 asked
one settled since 170). Those asked before 1098, with their defaults, which stand: `docs/agent/past/ROADMAP_BEFORE_1098.md`.

* **Is a small test of the trap from empty wanted?** (asked 2026-12-16 09:11, no answer yet.) The square lattice is the lowest energy of law P1 and no run from
  empty reaches it. Running the same law at several temperatures that trade places (tempering) is the standard remedy; a script on P1 alone, a few hours
  here, would say whether what the studies call "nothing grows" is the laws or the way they are run. Advised: yes, while the host is busy with 194.
* **When do directed graphs come?** "thats for later" (2026-12-17 13:10). What has to be there first is below, "After 195".
* **Shall the repository be brought up to date?** `main` on GitHub stands at 1075 (2026-12-13); 1076 to 1098 are in the archives alone. One pull request would bring it up; default:
  none is opened until they say so.
* **A new, longer passphrase** in one file above the studies' folders, the old one having been typed where logs keep it. Default: the old one stays.
* **Does the score credit a start a law only kept?** It does (855 of 866 of 189's finds). Default: as it is; a score changes on their word alone. Nothing of 194 or 195 rests on it.
* **Does the score's dimension take the walk dimension in its median?** It does (`law_score._d_at`), where the words take the space probes alone (the outside review of
  2026-12-18). Default: as it is; a score changes on their word alone.

## Planned builds, in order

1099 to 1106 were made in one run on the operator's word (2026-12-19 01:15: "keep building until 1106 where we can start study 195 with it"), the roadmap of
01:09 agreed at 01:10; study 195 runs on 1106. What follows:
No gate and no skip rule on the dex in any of them (2026-12-19 00:57).

1. **After 195, directed graphs with a complex number on every edge** (the operator, 2026-12-17 11:16): known answers for the probes on directed
   graphs first, the spectral dimension among them (13:10: "all the more reason to eventually include it anyway somehow"); then the eight starts; then the
   term itself, off at zero with the same random numbers drawn in the same order, so that the landscape before and after is compared by itself (1096).
2. **The landscape's statistics** before they judge a change: a p-value of zero from an expectation of zero, and a verdict of nothing where no chance pairs were
   drawn (the outside review of 2026-12-18).
3. **Waits still without a bar or a time** (the operator, 2026-12-16 20:08): the folder's start in the terminal with its calibration and the reading of a
   dex in `import/`; a study bundle being made; a page that takes longer than four seconds to load.
4. **The paper**: the skeleton's figures drawn in the tree (`docs/paper/SKELETON.md`), then its claims as prose, once 194 is read.
5. **The host's hours around a run** (measured at 1087, `docs/roadmap/cleaning/the_cleaning_road.md`): at N=64 and 256 a job spends more of its time around its chains than
   in them, 5% of all core hours. It changes what a fleet runs, so never under a running study.

What every build from 885 made: its own notes; as one list, `docs/agent/past/ROADMAP_MADE.md` (885 to 960) and `docs/agent/past/ROADMAP_BEFORE_1098.md` (961 to 1097).

### What still carries the past

The cleanup the operator asked for (2026-11-18 16:43: "ALL old data we want GONE"; 2026-11-20 03:09: "all references
to studies/data older than 169 out") ended at 829. What carries the past now is this history, the build notes, the
archive pointers (`docs/agent/NEXT_BUILD.md`, "Known blockers") and these rows, each for a build that may touch code:

| Area | What it keeps alive | Where | What to do |
| --- | --- | --- | --- |
| The ring method (886 to 889) | rings at radii, boundary lines halved, the settings on the Dex page's "focus's settings" | `operations/focus.py` (`neighbours`, `_add`, the stages after `NEIGHBOURHOOD`), `study_map.py` | Reached when a law is taken by its score, not by the zone rule: a folder with no dex, or a law the blind draw found once the zones run out; since 913 it takes no law the dex's zones hold (parked, searched or passed over). Keep until the zone rule takes every law; then remove with its settings |
| The focus's three campaigns | N holds a zone's central law only (910), S the lattice control only (911), D nothing since the depth worker's own law was retired (893) | `focus.campaigns_for`, `depth_next` | Made at every study's start. When the ring method goes, the search's campaign and the N-push's are enough |
| A claim's size and a timing's machine (908) | written into every dex, read by nothing since 909 | `operations/dex_claims.py`, `operations/hosts.py` | Kept as the dex's record: read again when scores are reproduced and when a seed is priced across machines ("Next, in order", items 4 and 5) |
| Three judges of a step | the condition of the eight starts decides (913, `conditions.alike`); the curves (`likeness.alike`, `curves`) and the fingerprint (`light`) are kept beside | `operations/zone_search.py` | The two beside go once study 182's P4 and P5 hold; the curves stay the judge where no condition is read |
| Lines on how the chain moves | switched off in the plan (913, `search.kinetic_lines`); the path, the 50% checks at rest and the knockouts of locality and swap are kept | `zone_search.lines_for`, `_dynamics_off`, `KINETIC` | Removed once a study at rest has run without them and nothing asked for them back |
| Calibration remnants | `noise_floors_analysis-4.0.0.json` (used for every table since 4.0.0, and through the control-family match a deep decision's lane) | `research/noise_floors.py`, `graph_scale_dynamics/resources/readings/` | The frozen floors stay until the floors are each law's own errors (asked with 805: the installed table's own d_V floor is 4e-16). Kept, read at 802: `calibration/baselines/276-certified.json`, the cost check's reference (`tools/baseline.py`), and `probe_windows.json`, current (measured again at 805, unmoved). |

**Searches that find the rest:** `gesd` (none left in the code or the readings since 829), `RETIRED`, `LEGACY`, `ACCEPTED_`,
`OLD_`, constants named `*_FROM = 6..` or `7..`, `before 7` and `since 7` in code and tests, `study_16`, `studies 16`,
`159`, and the build numbers inside test names and fixture names. **Not ours, so it stays**: the code that measures known
answers, which is run again rather than deleted.

Whichever build a bundle of the operator's reaches reads it first. **A pilot's bundle** is read against its design's
criterion with the readers `docs/OPERATIONS.md`, "The pilots", names; its reading opens that build's notes and goes
nowhere else, and the folder is then theirs to delete.

### The pilots beside the builds

Studies 169 to 172 are the pilots; none before 169 is kept (the operator, 2026-11-18 16:45: no pilot on probes
about to change; 2026-11-20 14:20: "this is our baseline"). **The rules** (2026-11-13 19:58): a
pilot's folder stays on the build that started it and is deleted once read; what it is read for is committed before it
runs and no law of it is a finding; no build waits for a pilot or is made for one beyond a design file, and a
difference nobody declared is fixed first in the next build; a run answers something a coming build needs. Their part
a build: a new folder, one command, one bundle. Since 806 no clock ends a seed, so a study run twice gives the same
bundle on any machine. Each build's notes say in their first line whether it may be started for a pilot.


## The tree of ideas

Every idea or feature not yet in the code has a file of its own in `docs/roadmap/` (since 1050; how the tree works:
`docs/roadmap/README.md`): the measurement register, healing, the readings along a run and the graph archive in
`docs/roadmap/measurements/`, the instrument, the dashboard, the fleet, the science, the cleaning road and the far road
each in its folder. This page keeps what a build being released owns: the thread, the operator's questions, the
planned builds, the standing constraints and the cadence.

## Standing constraints

Not to be re-litigated; a build that breaks one says why in its notes. The operator's own are `docs/HISTORY.md`,
"The operator's standing decisions"; these are the engineering rules every build keeps.

**Code and release**

* **A tree is self-contained**: what a new study starts from is in the archive
  (`tests/unit/test_a_tree_reads_nothing_outside_itself.py`).
* **A folder's scratch outlives a restart, and a superseded folder's does not.**
* **Nothing is kept in RAM without a ceiling and a place to overflow** (the scratch is half the host's RAM, moved to
  disk past 60%). A write that can fail belongs inside the `try` that gives the work back.
* **The Rust engine is the default, in the lane too.** `GSD_ENGINE=python` skips its cases only when set on purpose.
* **Only `tools/package_release.py` produces an archive.** If the gate will not run, fix what stops it.
* **No Python file over 100 KB and no function over ~400 lines.** The offenders are an allowlist that forbids silent
  growth: a build that grows one raises its bound and says why.
* **Every archive that leaves this machine bumps the build number**, its notes ending in `## Verification` with the
  token `GATE_RESULT`, which the release tool replaces with the full-lane line.
* **A projection between a producer and a report carries new fields by default** and names what it drops.
* **A concept that can grow is imported, never retyped**; a set of names is derived from its enum.
* **Every periodic interval is whole ticks of `domain/cadence.py`** (`tests/contract/test_one_tick.py`).

**Contracts and campaigns**

* **A recorded contract does not change without a reader for the old one** while a live database holds it.
* **A change a live campaign cannot satisfy is a bug in the build.** Silence never selects the dangerous configuration.
* **`schema.sql` has no in-place upgrade**: an edit strands every live database; prefer an existing table.
* **Depth is earned, and the operator sets how strictly.** Held laws are released only into an empty simulation queue.
* **Limits are population definitions, not tuning knobs.**

**Measurement and selection**

* **Three seeds a rung is a floor.**
* **Frozen and fingerprinted sources change deliberately**, re-anchored with evidence that no measured output moved.
* **The score is triage**: only rungs above the connectivity floor, and a usable top rung inside the tolerance.
* **A stop rule is not adopted until its loss is measured on the audit sample**, judged on what its predicate reads.

**Evidence, reports and tests**

* **A field is read from where it is written**; a report field is only as real as the SELECT that fills it.
* **A report that examined nothing must not look like one that found nothing.**
* **A measurement is not shipped until something has read it end to end on real data.**
* **Every dashboard render function ships with a smoke case that runs it with real rows**; a repository method with
  a case against a live database.
* **A guard protects the thing, not the thing next to it**, and a refusal names a recovery that exists.
* **A collector** runs from the project root with no required arguments, never writes to the database, records its
  failures inside its zip, samples on the four-second tick and prints the zip's path last.
* **Two environments only**: the research host and the agent sandbox (`docs/agent/TARGET_ENVIRONMENT.md`).

## Build cadence

Feature and fix builds change what the fleet does or shows. Consolidation builds change no behaviour: they fold the
notes of every build but the ten before them into a few lines of `docs/HISTORY.md`'s eras and keep their own notes
and those ten in `docs/build_notes/` (the operator, 2026-11-19 22:05; each build's notes stay in its own archive);
rewrite every standing document to say what is true now; check the documents against each other and the code; and
prune this roadmap. A feature or fix found on the way is recorded here.

Consolidation builds: when one is felt to be needed, on no schedule (the operator, 2026-11-24 10:22): when the notes
pile up or the standing documents drift, never in the middle of a fix a live folder waits for; the operator can call
one or skip one. A consolidation changes no behaviour and says so in its notes' Type line. At 1098 the notes of 823 to 1098 are all still in the tree
(276 files, 1.6 MB): folding them is the next one's work.

`tests/unit/test_build_cadence.py` reads the line above, holds that no line plans the next one, and holds a
consolidation to changing no behaviour.
