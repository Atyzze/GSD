# Build 909: the dex grouped by each law's fingerprint before anything is searched, a short sync, study 180

**Type: a study build, on the operator's word of 2026-11-28 18:49 to 20:07**, made on 908 from study 179's bundle of
2026-11-28 17:41Z. Not for study 179: study 180 starts on it in a new folder (20:07: "every new build can start a new
study"). No score, kind, gate, decision or probe reading of any law moves (`tools/outputs_of_a_law.py --against` 908's
record: 0 outputs changed); no frozen source, no file under `scaleflow/`, `decisions/`, `measurements/`, the engines
or the schema.

## What the operator asked

"the way it's ordering the work doesn't really feel logical" (18:49, of 908's reading of the scores again); then, the
turn (19:48): "shift all coming builds towards fixing zones first! scoring and 1M pushes can go after"; "those 230 how
many of them fit in 1 region? perhaps its time to instead of re-validating all their high-N scores, consolidate it
into as few regions as possible first"; "candidates should simply be tiny lights for either an existing zone or a new
zone, and its up to us to analyze its light/spectra"; "syncing to the dex shouldnt take this long, and
exploring/creating zones should be visually distinct from confirming existing new zones, I guess the dex page is is
missing a 'now researching' overview"; "why are there 'chains' and 'scores' in the part table?"; (20:04) "fast map
first, so first consolidate as much/best as possible [...] roughly the 4 probes their shape or absence of data is
what needs to look similar-enough for the chart to be considered the same"; (20:07) "backwards compatibility is not
needed".

## What 179 showed (bundle of 17:41Z; 908 applied about 17:21Z)

A progress reading. The check to 4,096 ended at 16:33Z, 50 minutes after it began: 230 confirmed, 1 with no chain to
compare, 0 denied. Then 908's pass, in the order it was built to take:

| what | 179 at 17:41Z |
| --- | --- |
| the laws put in to read a score again | 229 at once (183 to 16,384, 46 to 65,536), in the order of their ids |
| what ran in 20 minutes | 34 laws, every run at 64 to 4,096 again; none at 16,384, 26 laws bought there |
| why | a base block's runs rank before any deeper size's, over all laws: every law's base block first |
| the two laws scoring 38 | places 36 and 45 of 46 in their campaign, neither started |
| the zone meanwhile | P1's 64 points at 4,096 in 45 minutes; its 4 edges at 16,384 unread 88 minutes on (18:48Z) |
| a point of the search | 4.4 minutes on the clock, 1.5 of runs: each size bought by a decision of its own |

**The dex at 4,096, grouped outside the build first** (by the end state and mean degree of each shared start, 5%):
231 laws, 208 at zero temperature, 76 term sets, three holding 117 laws (52, 34, 31) and 64 holding one; 89 candidate
zones by end state alone, 116 with the degree. **Then by this build's rule, on the same bundle** (each start's
readings from its report 28, read after study 180's criterion was written): 230 laws, **107 candidate zones** (52, 28,
12, 11, 8, 4, 4, then 3 and fewer; 94 of one law), **74 classes**, 12 of them over more than one term set; the ten
largest zones hold 128 laws. Of 28 cells a law (7 shared starts, 4 probes) 181 laws read 4 or fewer; d_s and d_V read
on 28% of all cells, d_B and d_w on 12% and 11%. The 52 laws of 178's Z1 family are one candidate zone, and all its
light is the triangular lattice it never moves (d 2.0); the degree its cubic start ends at, 6.00 on 16 laws and 6.86
on 14, is not seen by the four probes, which read nothing there.

## The criterion, set before the change

* The sync is the check to 4,096 and nothing after it: no campaign reads a score again, no law is pushed for it.
* A law's fingerprint is, for each start at 4,096, how the chain ended and what each of the four probes read or that
  it read nothing; two laws are alike when every shared start ends alike, every probe reads on both or on neither, and
  readings lie within the score's own margin for the step from 4,096 (d_s 6%, d_V 15%, d_B 8%, d_w 5%).
* Alike laws of one term set are a candidate zone; alike laws over all term sets a class; no run is made to group.
* Study 180's design and criterion (`study_180_criterion.json`, P1 to P6) are written on the design's hash before the
  build's own rule is read on any bundle.
* The zone search and its order do not change in this build.

## What changed

1. **The fingerprint** (`observability/fingerprint.py`, `gsd-fingerprint-1`): `of_chains` reads it from a law's
   chains at 4,096 (state `empty`, `cap`, `unmoved`, `moved`; the mean degree; the four probes; the readings at 1,024
   under `below`); `alike` with the reason two laws part; `consolidated` gathers candidate zones and classes;
   `differs` compares a recorded fingerprint with ours cell by cell. The end state is kept beside the probes: a probe
   that reads nothing does so on an empty graph, on one at the cap and on one it refused, which are not one behaviour.
   The random start is kept and not compared: its degree is drawn per law.
2. **The dex consolidated** (`operations/dex_groups.py`, `gsd-dex-groups-1`; the controller's dex pass): as the check
   confirms a law it is given its fingerprint from the dex campaign's own measurements (the flag `dex_prints`) and the
   dex is grouped again (the focus's `dex_groups`: each zone's laws, codes, terms, class, best score, its light); a law
   stopped below 4,096 is listed `unread`; a dex that carries fingerprints is compared with ours (`differs`).
   `dex.own_part` writes each law's fingerprint into the dex (`counts.fingerprints`).
3. **The sync trimmed**: 908's pass (`dex_claims.keep`, its campaigns, verdicts and sync) is removed; the record of
   where a claim can be read (`claim`, `probes_from`, `verify_to`) stays in the dex.
4. **The Dex page** (`resources/ui/map.js`, `index.html`): "Syncing to the dex" is two parts, run again and compared,
   then grouped, with no part column, and folds to one line when done ("synced [...] in 50 min"); "Working now" moves
   up under it, in two kinds with a count each, confirming what the dex brought (blue: its laws run again, a zone it
   recorded or the lattice control searched) and scouting (green: a new zone, the blind draw); "The dex, consolidated"
   lists every candidate zone with its light (eight starts by four probes, a cell coloured by the dimension read,
   dark with a letter where the probe read nothing, a lattice never moved outlined), its laws, class, terms and
   whether it is searched, being searched or waiting, the laws alone folded under it.
5. **Study 180** (`study_180_design.json`, `study_180_criterion.json`, `studies.json`): 179's draw on four new search
   seeds; how to start it: `docs/OPERATIONS.md`, "Starting study 180".

## What it does not do

* **The fast zone search** (910): a point bought whole and read at 4,096 on one seed, edges by halving between two
  unlike laws, many zones at once, 16,384 and 65,536 only either side of an edge. The search here is 179's.
* **The candidate zones choosing the search's order** (910): they are shown and counted, not yet used.
* **A second score**: set aside by the operator (19:48); the dex already names the science its score was read by.
* **Dropping a law that reads otherwise from the export**: it is listed with where; nothing is dropped yet.

## For the operator

* Stop 179 and start study 180 on 909 in a new folder, the newest dex in its `import/` (`docs/OPERATIONS.md`).
* Two things the grouping says about the rule the operator chose, for them to weigh: most laws have little light at 4,096 (181
  of 230 read 4 cells or fewer of 28), and for the largest zone all of it is a lattice the law never touched; and the
  four probes do not see the step in the degree a start ends at (6.00 and 6.86 inside one candidate zone of 52).

## Acceptance, line by line

| the acceptance | the test |
| --- | --- |
| a fingerprint from a law's chains at 4,096; a reading is one most seeds gave; cap, empty, unmoved, moved | `tests/unit/test_a_law_s_fingerprint_groups_the_dex_before_anything_runs.py` |
| alike: every shared start's end and every probe within its margin; the random start kept and not compared; no reading for two reasons is not alike | same |
| candidate zones inside a term set, classes over all, the largest first; a recorded reading that differs says where | same |
| the fingerprint read from eight chains grown and read as the fleet does | same |
| laws grouped as the check confirms them; a denied law not grouped, one stopped below 4,096 listed; where a zone stands; the sync's two parts; the fingerprints in the next dex; one dex campaign and none for scores | `tests/integration/test_the_dex_is_grouped_by_its_laws_fingerprints_as_it_is_checked_postgres.py` |
| study 180: 179's draw on new seeds, its criterion on its design's hash; it starts four blind batches with nothing seeded | `tests/unit/test_study_180_consolidates_the_dex_before_anything_is_searched.py`, `tests/integration/test_study_180_starts_with_four_blind_batches_postgres.py` |
| the Dex page: the short sync with no part column, the work in two kinds, the candidate zones and their light | `tests/ui/dashboard_smoke.js` |
| the full lane green | the Verification below |

## Verification

4326 passed, 41 skipped in 1580.47s (3 lanes at once)
