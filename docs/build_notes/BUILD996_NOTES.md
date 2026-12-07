# Build 996: study 188 designed blind, and the handover

**Type: a study designed and the next context's plan** (the operator, 2026-12-07 03:50: "the 4th one being the hand
over for the new clean agent context, ideally, its also the build that lets us start study 188 from scratch/blind (and
then later on we import the dex to test/verify its healing/mergin/verify capabilities)"). Made on 995. No code the
fleet runs changes: a design, its criterion, a reader and the documents. The schema is 966's.

## Study 188's design

`graph_scale_dynamics/resources/readings/study_188_design.json` is 187's design on four new search seeds, drawn with
`secrets.randbits(63)` at 2026-12-07T05:02:34Z and none of them any earlier design's: the same four blind batches of
2,500 on the same grid, the same eight starts, ladder (64 to 4,096, then 16,384 and 65,536, three seeds from seed 3),
budgets, gates, focus and its plan. It differs in what it reads in: **nothing at its start**. The import folder of a
new folder is empty, so the register begins empty and every class and zone 188 writes is its own; the dex's campaign
stays in the design and is made only when a dex is read in, which the next context does once dex 187 can be read in as
unverified prior (`docs/agent/PLAN_997.md`). It runs under every rule made since 187 started: a reading only where
every seed of it is certified (989), the run as long as its checks need and a refused size run on from its own saved
state (991), the late-run count and the twin starts' own spread (992, 993), each run's verdict and time (994), the
probes along the run (995).

## Its criterion, committed before any start

`graph_scale_dynamics/resources/readings/study_188_criterion.json`, written at 05:05:45Z and committed at 05:06:25Z,
before the sandbox's start, the first of 188 anywhere. The question is the operator's: how do 188's numbers differ from
187's, and why. Each bar is set from 187's last bundle and census, its reason in the criterion:

| | prediction | 187 | the bar |
|---|---|---|---|
| P1 | the draw is 187's: the blind laws at zero temperature | 50.7% of 4,170 | 47% to 54% |
| P2 | no zero-temperature size lost, at 64, 256, 1,024, 4,096 | 87.3%, 84.8%, 81.6%, 73.7% | 187's less two points |
| P3 | more equilibrium sizes certified, at 64, 256, 1,024 | 44.4%, 41.4%, 43.9% | 187's plus five points |
| P4 | every chain row carries its seed's end, verdict, rule and time | none (before 994) | all |
| P5 | runs read along their course, at 1,024, 4,096, 16,384 | none (before 995) | at least 30% at each |
| P6 | the most common class keeps a lattice alone; another dimension from empty or random | "keeps bcc", 101 of 352; 1 law | a lattice kept; at most 1% |

Not predicted, and set beside 187's: the laws read at both class sizes, the classes and zones, the seeds' other ends,
the longer chains bought, the chains that hold along their course, the time it takes. 187's dex held 186's laws read in
and 188's holds its own alone, so those counts are read, not judged.

## Its reader, run dry on 187's last bundle

`tools/study_188_reading.py <bundle>` reads P1 to P6 from a bundle's own tables, the certified shares by
`research/certified_census.py`, the code that wrote 187's census, and sets each beside 187's. A bundle that is not
188's is read with nothing judged. On `study_187_2026-12-06T21-35-43Z` (35 seconds): 2,113 of 4,170 blind laws at zero
temperature; the census to the digit of 187's own (as it must be, the same code on the same bundle); 0 of 415,036
chain rows with a verdict and time and 0 runs read along their course (both came after 969); "keeps bcc" first under
916 with 101 of 352 classed laws, 1 law reading another dimension from empty or random. 25 zones and 134 classes are
reported.

## Started once in the sandbox

A folder made fresh on 996 was started with `python3 main.py run --study 188` (two workers, nothing in its import
folder): the battery passed (24 checks in 135 s), the folder recorded itself as study 188, chosen by `--study`, and
made its four blind batches on the design's search seeds and the focus's two campaigns; nothing was read in. In eight
minutes it ran 72 seeds of its first laws at N=64. Every one of their 576 chain rows in the study's tables carries its
seed's end, its verdict, the rule (`gsd-certified-3`) and its UTC time; 53 seeds are certified (46 completed, 7
frozen) and 19 refused (12 at the ceiling, 7 at the mean-degree cap); 17 runs were read along their course, 48 chain
readings priced at 6.7% of the runs' work, none with a probe that read (at 64 the probes refuse, as at a run's end);
no run failed. Its dex, written twice, holds no law yet, since a law enters the dex once it is read at its class sizes,
and its record of writes says so (every count since the first at 0). The folder was stopped cleanly and left out of the
delivery: 188 starts on the operator's host.

## The handover

`docs/agent/PLAN_997.md` is the next context's plan: dex 187 read in as unverified prior (997, with T8), its verify and
heal as a dry run (998, T9), the heal applied and the dex of contract 4 (999), 188 and healed 187 side by side and
merged (1000), one zone rule (1001), the draw mix opened (1002), then 991's drafted list. **Until 997 is made, dex 187
stays out of 188's import folder**: a dex read in today is taken as recorded where its science is the folder's
(`operations/register.mode_for`), and every reading of dex 187 predates 989, its chain rows without a verdict. The
next-build page is written for 997, the handoff's five minutes and `docs/WHERE_WE_ARE.md` for a context that opens the
archive cold, and the first message of a session says what to ask for: the dex and the bundle of 187 by name, and
whether 188 has started.

## The committed readings

`tests/fixtures/committed_readings.json` moves: 188's design and criterion are pinned, and the register of studies
(`studies.json`) is pinned again with 188's entry added after 187's.

## The tests

`tests/unit/test_study_188_is_187_s_design_blind_on_new_seeds.py`: 188 is 187's design but for its search seeds (four,
new) and its texts, its dex's campaign waiting for an import; its criterion pinned to its design's hash, named for
its reader and committed before any start; each prediction holds, fails or waits on what a bundle holds.
`tests/integration/test_study_188_starts_blind_from_an_empty_register_postgres.py`: the start makes four blind batches
on the design's own search seeds and chains from seed 3, no dex's campaign, the focus on 188 with nothing chosen and
nothing recorded to verify.

## On GitHub

991 to 996 were made from 990's archive in a session that did not read the repository until the operator asked
(2026-12-07 09:28: "check our github and push/merge the builds into our main branch"), and their pages kept the
archive's account of GitHub after `main` held 990 (#98). They went up together as `build-996` on `main` at 990, one
commit a build, each the tree of its archive with what `main` gained after 990's archive kept (`import/README.md`, two
lessons, the history of 985 to 990 on GitHub, its account in the notes of 984 and 990), the pages' account of GitHub
mended on top, and were merged as #99 at the operator's word. Every other branch was then found merged: 98 held no
commit `main` lacks, and `build-855`'s one is on `main` as 856, renumbered when a concurrent 855 took the number (its
pull request, #2, was closed). This session's proxy refused to delete them, by the API and by git: they wait for the
operator on GitHub (#100 corrected these pages, which had said they were gone).

## Verification

4998 passed, 41 skipped in 1958.64s (3 lanes at once)
