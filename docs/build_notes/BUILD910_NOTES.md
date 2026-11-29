# Build 910: a fingerprint of trends on all eight starts, a search that buys its points whole, study 181

**Type: a study build, on the operator's word of 2026-11-28 21:37**, made on 909 from study 179's bundle of
2026-11-28 20:22Z. Not for study 179 or 180: study 181 starts on it in a new folder. No score, kind, gate, decision or
probe reading of any law moves (`tools/outputs_of_a_law.py --against` 909's record: 0 outputs changed); no frozen
source, no file under `scaleflow/`, `decisions/`, `measurements/`, the engines or the schema.

## What the operator asked

Of 909's fingerprint (each start's end and what the four probes read at 4,096, the random start not compared):
"finger print on the specific trend between the 3 highest N data points instead? and then we can talk about trends
sustain to what N, rising, steady, falling, no-pattern"; "just finger printing on just 4096 feels too simplistic";
"each start is its own identity, so we still have 8 starts.... and leaving random out?" [...] "leaving it out feels
wrong, it empty->random->lattices is the rung/chain of importance"; "it would make sense to rely on stability of at
least 3 confirmed data points all indicating the same trend of convergence at higher N starting from rung x where it
stopped growing/shrinking/moving". Of 909's "Next is 910: the fast zone search": "lets make it fast as well now". And
the aim: "just want to hone in on a scale-able and robust finger printing mechanism + zoning exploration/confirmation
algo loop". The dex's verification as a benchmark of the engines ("letting you select any of the available engines")
is for later, their word.

## What 179 showed (bundle of 20:22Z, on 908)

A progress reading. P1's search began at 16:34:56Z and read its 64 points at 4,096 in 45 minutes (909's notes). Then
it stood in `confirming` for three hours with no edge read:

| what | 179 at 20:22Z |
| --- | --- |
| the search's stage | `confirming` since about 17:20Z; 4 edges (beta both ways, two couplings down), none read at 16,384 |
| its centre, put into the zone campaign to run again from 64 | 64 and 256 run, one seed of three at 1,024 |
| the 8 laws either side of its edges, there too | 12 of their 24 seeds run at 16,384 |
| what a run costs there | a chain at 4,096 a median 7.4 s, at 16,384 29 s: a seed of eight chains about 4 minutes |
| the law in focus's `points` | none: a searched law has no ring |

**Why.** `zone_search._confirm` put the centre and each edge's two laws into the zone campaign (`focus._insert`), each
to run again from 64 by the decision engine. `focus.zone_first` keeps in front only the zone campaign's laws named in
the law in focus's `points`, the ring's neighbours, and puts every other job of that campaign behind (`_behind`, ten
thousand million on its priority). A searched law has no points, so its own confirmation ran as an earlier law's
leftovers, after the dex's laws and the blind draw. Minutes of runs took hours of waiting, and would have in 180 too.

**The fingerprint by this build's rule, on the same bundle** (each start's readings from its report 28; study 181's
P2 was written knowing these): 230 laws in 75 term sets, **113 candidate zones** (51, 28, 11, 8, 7, 4, 4, then 3 and
fewer; 98 of one law), **92 classes**, 9 of them over more than one term set; the ten largest zones hold 122 laws.
909's rule gave 107 and 74; comparing the random start alone moved that to 109 and 79. The three largest term sets:
52 laws in zones of 51 and 1; 34 in 11, 7, 3, 2, 2, 2 and seven of one; 31 in 28, 2 and 1.

Of the 7,360 cells (230 laws, 8 starts, 4 probes) 5,925 read nothing at 256, 1,024 or 4,096 and 149 read below and
not at 4,096. Of the 1,286 that read at 4,096, **433 read at all three sizes** (386 steady, 32 rising, 13 falling, 2
turning) **and 853 at one or two** (690 at 1,024 and 4,096, 163 at 4,096 alone): at 256 nodes most probes refuse
(d_B and d_w on the untouched triangular lattice, d_s and d_V on bcc). So to 4,096 two thirds of what the dex reads
has no trend of three points yet; 1,123 of the 1,286 read at both 1,024 and 4,096, and would have three at 16,384,
the level the search confirms at, if they read there.

## The criterion, set before the change

* A cell of the fingerprint is a probe's trend over the three highest sizes read on one start, named only where all
  three read; every start is compared, the random one too.
* A point of the search is bought whole and read once its runs, its probes and its sizes' summaries have ended; no
  decision is made in the search's campaign.
* An edge is read again at 16,384 on the laws that stepped it, in the search's campaign, nothing below run again.
* The candidate zones choose which law is searched next.
* The search's judge does not change (the curves, `likeness.alike`); the fingerprint's verdict is kept beside it.
* Study 181's design and criterion (`study_181_criterion.json`, P1 to P6) are written on the design's hash.

## What changed

1. **The fingerprint** (`observability/fingerprint.py`, `gsd-fingerprint-2`). For each of a law's eight starts: how
   its chain ended at the top size (`empty`, `cap`, `unmoved`, `moved`), and for each probe its `trend` over the
   three highest sizes (`trend_of`): `steady` where every step is within the probe's margin, `rising`, `falling`,
   `turning` where the steps disagree, each named only on three readings; `appears` where it reads at the top on
   fewer; `lost` where it read below and not at the top; `none`. Beside it the level at the top (`at`), the three
   values, how many read (`points`) and, where steady, the lowest size from which it has not moved (`since`,
   `steady_from`, read over the whole ladder). Two laws are alike when every start both have ends alike and every
   probe keeps one trend and, where it reads, one level within its margin. No start is left out.
   `of_chains(chains, at_n)` reads it to any size: at 16,384 its three sizes are 1,024, 4,096 and 16,384.
2. **The grouping** (`operations/dex_groups.py`, `gsd-dex-groups-2`): a strip's cell is a trend and a level; the
   state keeps the three `sizes`; a fingerprint a dex recorded under another rule is not compared; `zone_of` gives
   each law its candidate zone.
3. **A point bought whole** (`operations/zone_search.py`, `gsd-zone-search-4`): the search's campaign (E) is the
   search's own. `bought` puts a law in and queues every size to 4,096, three seeds each, at once
   (`push_ladder._held`, `_queue`); the controller makes no decision there (`zone_search.owned`). `run_whole` holds a
   reading while a run of it is queued or leased, a probe of it waits or its summaries are being rebuilt;
   `own_reading` then gives its kind, its curves and its fingerprint, or "stopped: no run of N=4,096 was read". 179
   bought each size by a decision of its own: 4.4 minutes a point for 1.5 of runs.
4. **An edge confirmed where it was stepped**: `_confirm` adds 16,384 to the centre and to each edge's two laws in E
   (the campaign's ladder now runs to the plan's `read_n`) and reads them there. Nothing is put into the zone
   campaign, nothing below 16,384 runs again, and the runs are the search's own, in front.
5. **The focus steps every 15 seconds while a search has points out** (`focus.interval_of`), once a minute otherwise.
6. **The candidate zones choose the order** (`zone_choice.groups`, `first`, `dex_check.choose`): inside a term set a
   candidate zone is a group, the largest first within the paper's rank, searched around its law with the most others
   near; a law a mapped zone read alike to its centre is passed over (`zone_search.passed_over`, the zone's
   `members`), beside the laws inside its box.
7. **Two judges side by side**: each step keeps the fingerprint's verdict beside the curves' (`light`), and a zone's
   `benchmark.judges` counts the steps, those where both agree, and each way they part.
8. **The Dex page**: a cell of a law's light is coloured by its level and marked by its trend (plain steady, ↑, ↓,
   ~, + on fewer than three sizes, × lost), the legend naming the three sizes.
9. **Study 181** (`study_181_design.json`, `study_181_criterion.json`, `studies.json`): 180's draw on four new search
   seeds; how to start it: `docs/OPERATIONS.md`, "Starting study 181".

## What it costs, and what it does not do

* **No gate in the search's campaign**: a step that empties the graph or fills it at 64 still runs to 4,096 (a seed
  there is about a minute of one core on 179's steps). Bought for the minutes between sizes.
* **Three seeds at every point still.** One seed to scout and three at an edge is 911.
* **An edge by halving between two unlike laws of a candidate zone**, **several zones at once** and **65,536 for one
  pair a zone**: 911. The search here steps and halves as 179's did, one zone at a time.
* **The search judged by the fingerprint**: not until 181 says how often the two judges agree (`judges`).
* **The dex read to 16,384**, where three points carry a trend for most cells: the check stays at 4,096; the search's
  confirmation reads the fingerprint at 16,384 for the laws it confirms. A question for the operator, below.

## For the operator

* Start study 181 on 910 in a new folder, the newest dex in its `import/` (`docs/OPERATIONS.md`). A bundle of 180
  is welcome for its own criterion (the sync's minutes, the grouping on the host's readings); its search is 179's
  and would stand at `confirming` as 179's did.
* **Where should a zone's fingerprint be read: 4,096 or 16,384?** To 4,096 a third of the readings have three
  points (433 of 1,286); to 16,384 it would be up to 1,123. Reading the whole dex to 16,384 is of the order of 45
  core-hours if its laws cost what P1's do (about an hour and a half of the host, once a study). Recommended:
  keep the check at 4,096, let the search read 16,384 where it confirms, and decide on 181's bundle (its P6
  reports the share).

## Acceptance, line by line

| the acceptance | the test |
| --- | --- |
| a trend over the three highest sizes, named on three readings; where it stopped moving; cap, empty, unmoved, moved | `tests/unit/test_a_law_s_fingerprint_groups_the_dex_before_anything_runs.py` |
| alike: every start's end, every probe's trend and level; the random start compared; candidate zones and classes | same |
| the dex grouped as it is checked, a strip of trends, a fingerprint of another rule not compared, each law's zone | `tests/integration/test_the_dex_is_grouped_by_its_laws_fingerprints_as_it_is_checked_postgres.py` |
| a point bought whole and once; not read while a run, a probe or its summaries wait; never probed said so; 16,384 added with nothing run again; a failed seed does not hold it; no decision made for it | `tests/integration/test_the_search_buys_its_points_whole_and_reads_its_own_runs_postgres.py` |
| a zone searched through: its steps and its edges' confirmation in E, the fingerprint's verdict beside the curves' | `tests/integration/test_the_first_zone_is_searched_by_stepping_and_halving_postgres.py`, `tests/unit/test_the_zone_search_judges_its_centre_where_its_steps_are.py` |
| the candidate zones choose the order, the largest first; laws not grouped stay by term set | `tests/unit/test_study_181_makes_the_zone_loop_fast.py` |
| study 181: 180's draw on new seeds, its criterion on its design's hash; four blind batches, nothing seeded, the focus once a minute until a search has points out | same, `tests/integration/test_study_181_starts_with_four_blind_batches_postgres.py` |
| the Dex page: a cell's trend mark, the legend's sizes | `tests/ui/dashboard_smoke.js` |
| the full lane green | the Verification below |

## Verification

4331 passed, 41 skipped in 1562.51s (3 lanes at once)
