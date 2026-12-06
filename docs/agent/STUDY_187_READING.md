# Reading and judging study 187

Written at 969 for a session that opens the archive cold. It is everything 187's reading needs that is not in the
criterion itself: the files, the command, what the dry run read, what to expect that is not a fault, what to do when
a prediction fails, and how the judged reading is committed. The plan it belongs to is `docs/agent/NEXT_BUILD.md`.

## What 187 is

185's design (`graph_scale_dynamics/resources/readings/study_187_design.json`, 935's, renumbered at 952) run in a new
folder on 969 or later, with a dex of 186 read in. On the operator's host the dex is taken as recorded (the same
science, the same host model), so most of its laws are not run again: the dex's campaign runs the few laws the dex
holds no chains for, and the verify campaign (part V, "the dex's zones read again on the record's own seeds") runs
one law of each zone, about 125 laws of 341, all on the record's seeds 0 to 2. Every other campaign of the study
runs its chains on seeds 3 to 5, the blind draw on four new search seeds; the standing controls, in every folder,
run their known answers on seeds 0 to 2. **187's first start, on 968, could not run** (the verify campaign was no
campaign of the zone search's mode: 969's notes); it was stopped after four laws. **187 runs since 2026-12-05
22:07:17Z on 969**, in `/data/projects/GSD/187/main` on the operator's host, with `dex_186_2026-12-05T09-49-33Z` read
in. Its bundle of 22:15Z was read at 970 as a first progress reading: nothing judged, the step never failed, the
verify campaign (10) on every worker. It asks two things, in this order:

1. **Did the cleaning of 961 to 967 move anything?** S1 to S3, on the runs 187 shares with 186.
2. **Is an edge of a zone the law's or the seeds' it was found on?** P11, against the edges 186 found itself on
   seeds 0 to 2.

Its criterion is `graph_scale_dynamics/resources/readings/study_187_criterion_4.json`, committed at 969 before 187's
second start and pinned by its hash (`tests/fixtures/committed_readings.json`). It is the third criterion (968) with
P10 worded for the campaigns a 187 has; every other prediction is the third's word for word. It is never edited,
and once 187 runs no other criterion is written for it: a prediction that turns out badly worded is judged as
written and the notes say what it should have read.

## The files, and who has them

The tree holds none of them. Ask the operator for each by name; asking for a file is fine, asking them to run a
command is not (`docs/agent/WORKING_WITH_THE_OPERATOR.md`).

| file | what it is | how to know it is the right one |
|---|---|---|
| `study_187_<utc>.tar.zst` | a bundle of 187 | `study.json`: `study_id` 187, `build_number` 969 or later; `focus.json`, `dex_check.bundles` names the dex it read in |
| `dex_187_<utc>.tar.zst` | the dex 187's folder writes, taken with the bundle | its `manifest.json`, `made_utc` within minutes of the bundle's |
| `dex_186_2026-12-05T09-49-33Z.tar.zst` | the record, the dex 187 read in (`focus.json` names it) | 341 laws. The pages before 969 name `dex_186_2026-12-05T00-16-12Z` (339 laws, 130 zones; sha256 `6e9fbf750bb564b8...`); the later one holds every law of the earlier with not a word or number apart, and two blind laws more. The reading takes the one the folder read in |
| `study_186_2026-12-05T11-57-10Z.tar.zst` | the control, 186's last bundle | 84,068,409 bytes, sha256 `f6c1887ffb709321...`; 29 zones in `focus.json`, 27 with edges, 113 edges at 4,096 |

Uploads arrive under `/mnt/user-data/uploads/`, each name prefixed with an id and `.tar.zst` sometimes written
`_tar.zst`. Unpack each into a new empty folder of its own, outside the tree (`zstd -dc <file> | tar -xf - -C
<folder>`); the reader takes the unpacked folder or the archive. Only if a failure must be traced further back: dex
185 of 2026-12-04 07:55Z (what 186 read in) and 185's bundle of 2026-12-03 14:43Z.

## The command

    python3 tools/study_187_reading.py <187's bundle> --recorded <the dex of 186 it read in> --dex <187's dex> \
        --control <186's last bundle> [--json <out>] [--judged <out>]

About a minute and well inside the sandbox's memory (each dex is loaded once, about 12 seconds). Without `--dex` and
`--recorded` S1 to S3 say which file is missing and are not judged; without `--control`, P11. `tools/read_bundle.py
<bundle>` is the first look at any bundle: its build, its campaigns, how far each is.

**Which bundle is judged** (the criterion's `passes`): the first bundle and dex sent after the zoning says it is
done (P5's line reads "the zoning is done"), or the first sent 16 hours or more after the second size's start,
whichever comes first. Every earlier bundle is a progress reading: each prediction holding, failing or not yet, and
nothing judged. A bundle sent long after the judged one is read too, but P7 falls on it as the fleet idles (89% on
186's bundle of 00:47Z, 79% on its last, eleven hours later) and that is not a failure.

## What the dry run read (968)

186's last bundle read as if it were 187's, dex 185 of 07:55Z as its record, 186's dex of 09:49Z as the dex it wrote,
185's bundle as its control. The same code path 187's reading takes, so these are what a clean result looks like.

| | read | |
|---|---|---|
| S1 | 38,156 of 38,156 chains run again under the same execution the same to the bit; 20,411 more the same under an execution recorded otherwise; 2,124 under another execution and 8,696 alone, neither compared | holds |
| S2 | 1,720 of 1,720 rung readings the same to 12 digits; 2,802 read on other chains, not compared | holds |
| S3 | 293 of 293 laws read on the record's own numbers have its words; 22 laws on other numbers, not judged | holds |
| P3 | 33 zones offered (26 to 43 predicted) | holds |
| P10 | 9 campaigns besides the dex's on seeds below 3 | fails, as it must: 186 ran on seeds 0 to 2 |
| P11 | 73 of 73 edges 185 found, found again by 186 in the very bracket; beside it 39 of 71 of the dex's edges | holds |

P1, P2, P4 to P6, P8 and P9 held; P7 read 79% on that late bundle.

## What to expect in 187 that is not a fault

- **S1 compares only what both hold.** Chains on seeds 3 to 5 are 187's alone and are counted as "run here alone";
  only the chains of the two campaigns that verify the record, on seeds 0 to 2, can be compared: about 125 laws'.
  A large "alone" count is the design.
- **S3 judges only the laws 187 reads itself.** A law taken as recorded keeps the dex's own conditions and is
  counted as "held as the dex records them, not read here": about 215 of 341 on the operator's host. Of the laws
  read here, those of the one reading's 19 (961; named in the criterion, the table of them in 967's notes) can read
  other numbers than the dex's, and so can a law whose record holds a longer chain than the first run (955 runs it
  in the dex's campaign; the verify campaign runs the first length only). How many is not predicted. Each is named
  with its code, and `their starts apart` gives the cause of each start (`research/study_compare.numbers`). What
  S3 judges is the rest: the same numbers must give the same words. Report the counted laws by cause; they are a
  reading, not a failure.
- **S2 takes any reading the dex holds of the same chains.** A dex can list a reading of a campaign's longer runs
  under its shorter runs' chains (8 of 3,197 between 186's own two dexes), so the reader compares with each and the
  line says how many matched another than the first. One reading in 3,197 stayed apart there: S185-C4-G5791 at
  4,096, a `per_start` block written before its campaign's longer run of the same seeds ended. If S2 fails on such a
  row (a law with two run lengths per seed in one campaign, `per_start` alone apart), ask for the next dex and read
  it again before saying S2 fails; the criterion's `what_follows` says so.
- **P11 says "not read yet"** for every zone 187 has not searched; it is judged from twenty edges. A zone that reads
  another class here than 186 read for it is said apart and judges no edge: its edges bound another class. A class
  can come apart without any edge moving: the centre's words at 4,096 are the record's, but the second size is read
  in the edges campaign, on seed 3 here where 186 read it on seed 0. Say how many zones read another class; that
  count is a reading of the seeds too.
- **Beside P11, the dex's edges read near 55% on the same seeds** (39 of 71 in 186, 43 of 77 in 185). A dex keeps a
  zone's first mapping, from studies 178 to 184 for 45 of the 50 zones dex 186 records edges for. That line judges
  nothing; do not read a number near 50% there as the seeds'.
- **Campaign numbers are not 186's** (967 makes no depth campaign, and 187 makes a verify campaign): on the
  operator's first start the dex's campaign was 7, the standing controls 8, the edges 9, the verify campaign 10.
  Nothing reads a number: P10 takes the dex's campaign and the verify campaign from `focus.json` and the standing
  controls by their name from `study.json`.
- **P10 names three kinds of campaign.** The two that verify the record run on seeds 0 to 2 and must; every other
  campaign of the study must run from seed 3; the standing controls run on seeds 0 to 2 in every folder and are
  named, not judged. It says "not yet" while only the verifying campaigns have run (the bundle of 22:15Z).
- **The verify on 969 ends law by law only at its end.** On 969 the verify campaign's runs are taken smallest size
  first across all its laws, so "N of 125 laws" stays low until the 4,096 runs end (970 takes them law by law, for
  the next study). It began 4 min 43 s after the start, behind three laws of the dex's campaign: P7 counts that.
- **The second size is read on seed 3**, in the edges campaign, where 186 read it on seed 0: the zones offered
  (P3) and a zone's class can differ from 186's for that reason alone.
- **P3's band is 26 to 43** (186 offered 33); P1, P2 and P4 to P9 are 185's, read by `tools/study_185_reading.py`.

## Read at 984: the bundle of 2026-12-06 12:31Z

The operator sent `study_187_2026-12-06T12-31-49Z` (build 969, 14.41 hours in) with `dex_187_2026-12-06T12-36-49Z`,
then `study_186_2026-12-05T11-57-10Z` (84,068,409 bytes, sha256 `f6c1887ffb709321...`) and, as the record,
`dex_186_2026-12-05T00-16-12Z` (sha256 `6e9fbf750bb564b8...`): the earlier dex of 186, 339 laws, not the one of 09:49Z
that `focus.json` names. The zoning said done at 07:02:12Z, so this bundle is the one the criterion judges. The reader
gave the same lines from 970's tree and from 983's. **Nothing is committed**: `--judged` names its four files, and the
record must be the dex the folder read in. With it the lines below are read again and written (987).

**The cleaning moved nothing, on what the earlier dex holds**: every chain 187 ran again is 186's to the bit, and
every law read on the same numbers has the same words. **Of the edges 186 found itself, 85 of 94 are found again on
the new seeds.**

| | read | |
|---|---|---|
| S1 | 11,394 of 11,394 chains run again under the same execution the same to the bit; 576 more the same under an execution recorded otherwise; 7,960 run here alone | holds |
| S2 | 456 of 456 rung readings the same to 12 digits (2 as another reading than the first the dex lists); 380 read on other chains | holds |
| S3 | 118 of 118 laws read here on the dex's own numbers have its eight words; not judged, 10 laws on other numbers: S186-Z7-G0 of the one reading's 19, and 9 others (S187-Z1-G0, S187-Z189-G0, S187-Z11-G0, S187-Z25-G0, S187-Z3-G0, S187-Z268-G0, S187-Z24-G0, S187-Z17-G0 and one more) | holds |
| P1 | 120 of 122 zones had one reading run here and compared, all 120 to the bit, none otherwise | fails |
| P2 | 126 of 126 laws not parked at 4,096 read at 16,384 | holds |
| P3 | 27 zones offered (26 to 43); 222 laws parked | holds |
| P4 | 66 of 102 edges read at 16,384 hold where they were found, 65% | holds |
| P5 | the zoning done 8.4 hours after the second size's start; no search gave a wait up or was given up | holds |
| P6 | the focus's step failed 0 times | holds |
| P7 | 210.7 core-hours in 14.41 hours on 16 workers, 91% | holds |
| P8 | 0.5% of the core-hours interrupted | holds |
| P9 | 16,551 graphs drawn blind after the zones, 8,312 blind laws looked at, 2 laws pushed at once | holds |
| P10 | 7 campaigns of the study on seeds from 3; campaigns 7 and 10 on seeds 0 to 2; the standing controls (8) named | holds |
| P11 | of 94 edges 186 found at 4,096, 85 are the law's (90%), 8 moved further, 1 was not found again; 3 found only on the new seeds, 19 not read yet. Beside it, of 88 edges the dex records, 56 (64%) | holds |

**Why P1 fails.** The verify campaign chose its 122 laws at 22:12Z, one for each zone as the zones stood. The grouping
of 07:02Z, after the second size, again has 122 zones but not the same: zones 7 and 25 (S176-C11-G142 and
S176-C6-G943, one law each, both taken as recorded) hold no law run here, and four verified laws (S183-Z1-G0,
S183-Z13-G0, S183-C5-G61, S183-C5-G181) lie in no zone. Judged as written it fails; it should have read "every zone as
the zones stand when the laws are chosen", and 188's criterion says so.

**Beside the predictions.** The folder's own check of the record: 215 laws taken as recorded, 124 run again and
confirmed (11,928 chains agree, none differs), 2 unmatched (S176-C15-G7 cannot run here; S186-Z241-G0 ran 96 chains
with nothing in the record compared). 23 central laws in 23 classes; 15 lucky hits, each pushed one size deeper. The
dex 187 wrote holds 363 laws (the 341 read in and 22 new, each a member) in 157 zones: 49 mapped, 68 parked, 36 of one
reading, 4 not mapped.

## When a prediction fails

Read a failure before it is believed, in the criterion's order.

1. **S1 fails**: a chain under the same execution differs. No build from 961 to 967 should allow it (78 frozen
   sources, 0 drifted at each; `tools/outputs_of_a_law.py` 0 changed at each). It is the first thing to find, before
   any other prediction is read: the line names the law, N, seed, start and which of the seven numbers differ.
   `python3 tools/proof_rehearsal.py <dex 186> --law <id>` runs a named law again here from the dex alone, each
   chain against its record to the bit (`docs/TOOLS.md`; seeds 0 to 2 to 1,024 and seed 0 at 4,096, `--longer` for
   its longest recorded run): whether this sandbox gives the record's chain or 187's says which side moved.
2. **S2 fails with S1 holding**: the probes or the rung summaries moved, unless it is the lagging row above.
3. **S3 fails with S2 holding**: the reader of a law's words moved (`observability/conditions.py`,
   `operations/dex_groups.py`); the line names the laws whose words are apart.
4. **P11 fails with S1 to S3 holding**: the edges are the seeds'. 186 found every edge of 185's again on the same
   seeds, so nothing else is left to move them, and a zone is drawn from six seeds or more. With S1 to S3 failing
   too, the build is not yet told apart from the seeds: say that, not either.
5. **P10 fails**: a chain of the study ran on the record's seeds outside the two campaigns that verify it, the
   first thing to find after S1.
6. **P1 to P9**: as 185's criterion (`graph_scale_dynamics/resources/readings/study_185_criterion.json`).

## What to tell the operator

One plain sentence first on each question, then the table. For example: "The cleaning moved nothing: every chain
187 ran again is 186's to the bit, and every law read on the same numbers has the same words." and "Of the edges 186
found, N of M are found again on the new seeds." Then each prediction in a row, the laws S3 did not judge by cause,
and what follows. Laws by their code (S187-C7-G12), never by a hash; no dashes in the text; nothing they must run.

## Committing the judged reading (970)

1. `--judged graph_scale_dynamics/resources/readings/study_187_judged.json` on the judged bundle writes it
   (contract `gsd-study-187-judged-1`: the four files' names, the verdict, every prediction as read). It refuses
   without all four files.
2. Add its line to `tests/fixtures/committed_readings.json` (the file's sha256) and name the manifest in the build's
   notes, or the release refuses.
3. A test that holds it together, as `tests/unit/test_study_186_s_judged_reading_holds_together.py` holds 186's.
4. The notes carry the two plain sentences, the table, the laws not judged by cause, and what follows. A finding
   enters `docs/WHERE_WE_ARE.md`, "What we know", only with `docs/readings/findings.json` and
   `docs/RESEARCH_METHOD.md` (`tests/unit/test_the_findings_manifest.py`), and only on the operator's word.
5. Then the question 968 left with the operator, with P11 in hand: should a dex record a zone's latest search
   (971)?

## If the study stands still

187 is the first study whose edges campaign runs on other seeds than the record's, and paths only it takes had
never run before 969. Its first start stood still because one campaign's runs could not be taken. The signs: the
Dex page says nothing is running while a phase is not done; the System page's diagnosis reads
`WORK_SUPPLY_STARVED`; a bundle's `focus.json` has `zone_now.order.queued` only under a tier that is held. Ask for
a bundle and the System page's JSON, and read which campaign holds queued runs (`tables/laws.ndjson.gz` by state)
and whether the fleet's mode lists it (`operations/modes.py`, `scheduling/work_groups.py`). Then start it here:
969's notes give the rehearsal (`main.py run --study 187` under the tree, a schema of its own, the operator's dex
in its `import/`), which shows in minutes what the host shows.
