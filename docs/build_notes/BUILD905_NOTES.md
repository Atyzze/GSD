# Build 905: zones found the way universality classes are

**Type: a zone build on the operator's word of 2026-11-28 13:16 and 13:42**, made on 904 from study 178's bundle of
2026-11-28 11:06Z. It needs a restart of the fleet: apply 905 with one. No score, kind, gate or decision of any law
moves; no frozen source, no file under `scaleflow/`, the engines or the schema. The zone search's likeness and lines
change again; P1's search is judged again from its runs and zone 1's edges are judged again at 16,384.

## The question

A zone is the couplings that keep one large-N structure: its kind and its curves' forms and exponents. That is a
universality class read directly, and mapping one is mapping a phase diagram. Three of that field's habits need no
new run here:

* **What counts at rest.** At finite temperature both engines sample the Boltzmann measure whatever the move mix and
  the locality (add, delete and swap by Metropolis-Hastings; the local toggle checked against the exact measure,
  `tests/scientific/test_law_dynamics.py`). They change how fast the chain moves, not where it goes; a change along
  them says the chain is not at rest at the sizes read, a trap, not an edge. At zero temperature they are real
  parameters. Beta is every coupling scaled together, the direction a temperature moves.
* **Judged at the largest size.** A real edge holds or sharpens as N grows; a small-N effect closes.
* **The seeds' spread.** Fluctuations peak near a transition: a step whose seeds spread far more than the centre's is
  near an edge.

## The criterion, set before the change

* On the bundle's own rows, with no seeds' spread (the bundle carries none): of P1's 44 steps judged against P1 read
  in N on 3 seeds, only those whose reach still parts at 4,096 read other; zone 1's degree edge (term 1 up: mean
  degree 5.99 inside, 6.82 to 6.98 outside) holds and its two edges read at 256 alone do not.
* At rest a line for each coupling and beta; the move mix and locality checked once each way at 50%, never an edge,
  never in the box or the central law. At zero temperature every line as before.
* A law is inside a zone at rest by beta times each coupling, and by their common scale against beta's extent.
* A mapped zone's edges judged again at 16,384 under each new rule, its centre put into the zone campaign once; the
  verdict on every copy of the zone the dex carries.

## What was measured

905's likeness on the bundle's `tables/rungs.ndjson.gz`, read by a script of the session (the rows carry no seeds'
spread yet, so the bands and the largest size alone judge):

| line of P1 | 904 read (centre in S) | 905 reads (centre in N) |
| --- | --- | --- |
| beta up | other from 1.25% | alike to 5%; other at 10% (1.097 against 0.954) and 20%, the gap growing from 256 |
| beta down, swap both ways, terms 1 to 3 both ways | other from 1.25% (swap up from 11.25%) | alike at every step read, 1.25% to 20% |

42 of the 44 steps read alike, 2 other. P1's one edge is beta up between 5% and 10%: the lattice control's tangle
from empty changes with its temperature, and with no single coupling by 10%.

| zone 1's edge | 903's verdict | 905's, at 16,384 against G2302 in the dex's campaign |
| --- | --- | --- |
| term 1 up, 1.8 to 1.9 times | held | holds: mean degree 5.991 against 6.984 at 16,384, the gap growing |
| term 1 down, 0.18 to 0.2 times | held | does not: alike at the largest size |
| term 3 up, 2.3 to 2.4 times | held | does not: alike at the largest size |

The study's own verdicts come from its readings in N, the centre run there once (`ended_again`).

## What changed

1. **A gap judged at the largest size** (`observability/likeness.py`, `gsd-likeness-3`): a curve that parts from the
   centre's counts only where its values still part at the largest size both read (`at_largest`, within the band or
   twice the seeds' uncertainty there); the why says whether the gap grows or narrows from the smallest size. Each
   step keeps its seeds' spread against the centre's (`spread`); the line's reason says it where it is twice.
2. **What counts at rest** (`operations/zone_search.py`, `gsd-zone-search-3`): at rest (`equilibrium`) the move mix
   and locality are checked once at 50% each way (`KINETIC`, `KINETIC_STEP`), not stepped: alike, "how the chain moves
   does not change what it reaches"; other, "not at rest at the sizes read"; neither an edge, the box or the central
   law. A zone at rest keeps its beta and whether it is at rest (`at_rest`, `kinetic`); `within` compares beta times
   each coupling with each coupling's extent and their common scale with beta's. A search under an earlier contract
   is judged again from its runs, its lines rebuilt (`again`).
3. **Zone 1's edges judged again** (`ended_again`, each focus step): a mapped zone's edges read at 16,384 under each
   new likeness, its centre put into the zone campaign; `judged_again` on every copy. A zone keeps its edges' laws.
4. **The Map page**: a kinetic check marked "(how the chain moves)" with its verdict; a step's seeds' spread on hover;
   a zone's edges as held when mapped and judged again, its at-rest check and its central law; the walk-through in
   eight steps.

## What it does not do

* **Per-law zone tags, no law left behind, the end of zoning** (the operator, 13:42): 906.
* **Classes across term sets**: 907.
* **Reweighting and tempering**: engine builds.

## For the operator

* Merge #44 to #47 in order; apply 905 to study 178 with one restart of the fleet. P1's search and zone 1's edges are
  judged again from their runs; P1's centre runs once in E, G2302 once in N.

## Acceptance, line by line

| the acceptance | the test |
| --- | --- |
| a gap closing by the largest size no gap, one that grows one; P1 read twice alike; the seeds' spread against the centre's | `tests/unit/test_a_gap_the_seeds_cannot_tell_apart_is_no_gap.py` |
| at rest beta and the couplings stepped, how the chain moves checked once, never an edge or in the box; inside by beta times each coupling and their scale; a mapped zone's edges judged again on every copy | `tests/unit/test_the_zone_search_judges_its_centre_where_its_steps_are.py` |
| the search at rest: beta's edge, the swap share checked, the zone's beta and box | `tests/integration/test_the_first_zone_is_searched_by_stepping_and_halving_postgres.py` |
| P1's ten lines, the swap share checked | `tests/integration/test_study_178_reads_a_dex_in_as_its_own_campaign_and_verifies_it_first_postgres.py` |
| the kinetic check, the spread, a zone judged again on the Map page | `tests/ui/dashboard_smoke.js` |
| no output of the sparse anchor law moves | `tools/outputs_of_a_law.py --against` 904's record: 0 changed |
| the full lane green | the Verification below |

## Verification

4302 passed, 41 skipped in 1230.37s (3 lanes at once)
