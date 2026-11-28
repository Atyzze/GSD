# Build 904: a gap the seeds cannot tell apart is no gap, the zone search told plainly, the older fleet ladder

**Type: a zone build on the operator's word of 2026-11-28 12:08**, made on 903 from study 178's bundle of
2026-11-28 11:06Z. It needs a restart of the fleet: apply 904 with one. No score, kind, gate or decision of any law
moves; no frozen source, no file under `scaleflow/`, the engines or the schema. The zone search's likeness changes:
its verdicts are taken back and given again from the runs already made.

## What 178 showed

P1's zone (S178-C12-G67, the lattice control) was chosen at 09:57Z and began at 09:58Z: no laws within 0.1, so its
members passed at 10:02Z, and its ten lines were stepped by 10:45Z, 44 laws in E (16), 41 judged: 2 alike, 39 other.
Every term switched off reads other (the anchor off: mean degree 7.5 at 64 and 12.5 at 256, stopped over budget; either
square term off: rewired). Its edges, from `focus.json`:

| line | its edge | why the first step outside read other |
| --- | --- | --- |
| beta up | 0 to 1.25% | reach: slopes in log N 1.048 and 0.9336 |
| beta down | 1.25% to 2.5% | reach: slopes in log N 1.048 and 0.9665 |
| swap up | 10% to 11.25% | reach: slopes in log N 1.048 and 0.9618 |
| swap down, terms 1 to 3 up and down | 0 to 1.25% | reach: slopes in log N 1.048 and 0.90 to 0.99 |

All 39 calls of other are on one curve, reach: 36 on its slope, 3 a log against a power. The step's size makes no
difference: the slopes of the 42 steps from 1.25% to 15% (beta up 10% and 20% left out) average 0.957 with a spread of
0.027, 0.963 at 1.25%, 0.948 at 2.5%, 0.952 at 5%. The centre was read in its own campaign S (12) on 6 seeds, 1.048;
the same law in N (11) and in the dex's campaign (15) on 3 seeds reads 0.954, from the bundle's
`tables/rungs.ndjson.gz`:

| P1 in | seeds | reach at 256, 1,024, 4,096 | slope in log N |
| --- | --- | --- | --- |
| S (12) | 6 | 5.568, 7.012, 8.474 | 1.048 |
| N (11) and the dex (15) | 3 | 5.492, 7.005, 8.138 | 0.954 |

The 5% band on a slope in log N parts P1 from itself; the steps were judged against the one reading 3.4 spreads above
their mean. The same law read in N and in E can also differ at 4,096 (beta up 1.25%: 8.477 in N, 8.117 in E, its 64
to 1,024 identical). The edges were the seeds'. Beta up alone moves with its step: 0.934, 0.925 and 0.973 to +5%, then
1.097 at +10% and 1.124 at +20%.

The page in the operator's screenshot named the 13 runs reading P1's edges again at 16,384 "an earlier law's zone":
`zone_live.part_of` knew only the ring method's points.

## The criterion, set before the change

* P1 read twice (0.954 and 1.048, its points' standard error 0.15) reads alike; with no seeds' spread, the bands alone
  part it, as before; a 10% step whose slope moves 15% (beta up, 1.097) still reads other.
* The centre is judged where its steps are read, in E on their seeds and sizes, and again in N at 16,384; the members
  against its own campaign.
* A search made under `gsd-zone-search-1` is judged again from its runs on its next step: its steps keep their laws,
  their verdicts kept as `was`; its lines walk again from 10%.
* Each run of the search is named by its part on the Map page; a law the search never made is still an earlier law's.
* **For 905's reading of 178's next bundle**: P1 in E reads alike to P1 in N; at least 8 of the 10 lines read alike
  at 10%; the reach's `half_volume_radius_se` the rows now carry gives a slope uncertainty near the steps' own spread
  (0.027): if it is under a third of it, the rule needs a floor, said in 905.

## What changed

1. **A gap the seeds cannot tell apart is no gap** (`observability/likeness.py`, contract `gsd-likeness-2`;
   `observability/phenotype.py`; `resources/catalogue/phenotype.json`, `seeds_apart` 2): each curve carries its
   uncertainty (`phenotype.uncertainty`, each rung's standard error from the spread between its seeds carried through
   the weighted fit to the slope, exponent or value) and its points; two curves of one form are the same within the
   bands or within twice their joint uncertainty; a power and a log are compared by fitting the second law's points
   in the first's form (`phenotype.fit_in`). The rows carry each mean's standard error (`study_tables.rung_row`,
   `<column>_se`; the bundle's `rungs` table too).
2. **The centre read as its steps are** (`operations/zone_search.py`, contract `gsd-zone-search-2`): the centre put
   into E once (`_centre_with_steps`) and every step and term off judged against that reading; at 16,384 it is read
   in N where its edges are; a new need, "its centre beside its steps"; an earlier search judged again (`again`).
3. **The Map page tells the search plainly** (`resources/ui/map.js`, `operations/zone_live.py`, `operations/focus.py`):
   each run named by its part (`zone_live.search_part`: the centre, a step, a term off, an edge's inside or outside
   point, the central law); a law mapped by its search drops the ring method's table, seeds and sensitivity lines and
   shows the stage in words (`zone_search.stage_words`), the centre and where it was read, a key to the step colours,
   each step's reason on hover (a faded step judged under the earlier rule), "why zone P1" folded, and "how the search
   works" in seven steps. The focus line names the zone: "(the centre of zone P1, the lattice control)".
4. **The older fleet ladder** (`resources/ui/app.js`): no "waiting" or "scoring" column; the graph count on one line,
   the graphs being grown after it as "+24"; the count bought ("of 64") is gone from the cells, as a cell carries no
   mouse-over (787). 898's rule holds: no size counts as grown before it is.

## What it does not do

* **Read P1's search judged again**: the next bundle's (905).
* **A floor on the seeds' spread**: three seeds can leave a spread near 0 by chance; 905 reads whether they do.
* **The ring method's likeness**: rings judge by kind alone, as before.

## For the operator

* Merge 902's, 903's and 904's pull requests, in that order; apply 904 to study 178 with one restart of the fleet. P1's
  search is judged again on its next step, its centre run once in E (3 seeds to 4,096); nothing to skip.

## Acceptance, line by line

| the acceptance | the test |
| --- | --- |
| P1 alike to itself with its seeds' spread, apart by the bands alone; beta up 10% still other; a power and a log in the centre's form; the rows carry the spread | `tests/unit/test_a_gap_the_seeds_cannot_tell_apart_is_no_gap.py` |
| an earlier search judged again from its runs; the centre awaited where its steps are; each run named by its part; the focus line names the zone | `tests/unit/test_the_zone_search_judges_its_centre_where_its_steps_are.py` |
| the centre read in E and in N, the search mapped and pushed as before | `tests/integration/test_the_first_zone_is_searched_by_stepping_and_halving_postgres.py` |
| the Map page's search: the stage, the centre, the key, the walk-through, the faded step, no ring table | `tests/ui/dashboard_smoke.js` |
| the ladder's older columns, the graph count on one line | `tests/ui/dashboard_smoke.js` |
| no output of the sparse anchor law moves | `tools/outputs_of_a_law.py --against` 903's record: 0 changed |
| the full lane green | the Verification below |

## Verification

4297 passed, 41 skipped in 1203.39s (3 lanes at once)
