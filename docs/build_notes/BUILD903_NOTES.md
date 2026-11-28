# Build 903: the push beside the zone search, every law on paper, the lattice control's zone first

**Type: a zone build on the operator's word of 2026-11-28 09:38 to 09:56**, made on 902 from study 178's bundle of
2026-11-28 08:20Z. It needs a restart of the fleet: apply 898 to 903 with one. No score, kind, gate or decision of any
law moves; no frozen source, no file under `scaleflow/`, the engines or the schema.

## What 178 showed

Zone 1 (S178-C15-G2302, G79's family) was chosen at 07:18Z of 2026-11-27 and mapped at 08:19Z of 2026-11-28: 44 of
its 44 laws alike, 12 lines, 3 edges, all 3 held at 16,384; 960 runs, 2.58 core-hours, 24.96 hours. From the bundle's
`tables/decisions.ndjson.gz`:

| when (UTC) | what | campaign |
| --- | --- | --- |
| 11-27 07:20 to 08:34 | the 72 points of the 12 lines read to 4,096, the 3 edges found | E (16) |
| 11-27 08:34 | the six laws either side of the three edges given their 64 rung | N (11) |
| 11-27 08:34 to 11-28 03:41 | the fleet in the N-push on G73 (to 1,048,576), every run of N waiting | P (17) |
| 11-28 03:41 to 08:05 | the Dex laws' 65,536 rung (87 laws) in the zone search's turn | Dex (15) |
| 11-28 08:05 to 08:19 | the six laws to 16,384, the zone mapped | N (11) |

Fifteen minutes of the zone's work waited 23.5 hours, 19 of them while the N-push held the whole fleet (at
1,048,576, three seeds at once on a host of 16 cores).

Of its edges, one is a change of degree: term 1 (`degree_anchor` k=7) up 1.8 to 1.9 times, the mean degree 5.99
inside and 6.76 to 6.98 outside. The other two (term 1 down to 0.18 times, term 3 up to 2.4 times) differ only at the
256 node reading: the half-volume radius 4.0, 5.0 and 6.0 at 1,024, 4,096 and 16,384 on both sides, 3.07 against 3.35
and 3.06 against 3.67 at 256. At 4,096 a curve from 256 has three points, so one small reading decides its form
(`docs/ROADMAP.md`, "Next, in order", item 2). Every law of the zone reads frozen: no dimension read, the moving
chains small worlds (reach as log N).

The dex read in (177's, 192 laws confirmed) holds three term sets with enough close laws for a zone: zone 1's (45, all
frozen), zone 2's (S178-C15-G2320's, 34: 25 melted, 8 still, 1 "made d 3") and S176-C11-G4's (31: 29 melted, 2
still). The six laws of the dex that grow from empty or random (G37, G70, G88, G118, G139, G142, scores 19 to 38) are
each alone in their term set.

## The criterion, set before the change

* With a law on the push list, a worker claims the pushed law's seeds first and then a run of the zone search; the
  zone's run under way is not stopped; the zone's probes are claimed; the slot split still follows the push's own
  runs and probes.
* Every law reads on paper: the six growing laws of 177's dex forced to degree 2; G73 set by degree, 7, its anchor's
  edge at about 1.03 times; P1 shaped. The paper's degree edge on zone 1 lies where the search found it.
* A forced family is never chosen; a shaped law alone goes before a larger family set by degree; P1 is chosen before
  any law of the dex, once, in the focus's own seeds campaign, and its ten lines step within its own terms.

## What changed

1. **The N-push shares the fleet** (`operations/modes.py`, contract `gsd-fleet-mode-2`): the mode carries the push
   campaign first and the zone search's campaigns (or the blind ladder's, with no zone at work) after it, `beside`
   naming which; `worker.claim_simulation_for_owner` claims the push's seeds first and then the rest, the push
   campaign left out there; `lane_yield.mode_yield_reason` keeps the law check to the push's own runs; the zone's
   look-ahead runs beside the push (`modes.zone_beside`). Home and the Top page say what runs beside the push.
2. **The paper screen** (`research/degree_screen.py`, contract `gsd-paper-screen-1`; `docs/ARCHITECTURE.md`, "The
   paper screen"): each law's degree from its degree terms alone, the gap to the next, its triangle and square terms
   weighed against it, a verdict (forced, set by degree, shaped, loose, on a tie, no degree term) and, where its degree
   decides, each degree term's edges solved exactly. On every law page ("on paper", `/api/candidate`'s `paper`).
3. **The zone choice on paper** (`operations/zone_choice.py`, contract `gsd-zone-choice-2`): families ranked by their
   centre's verdict, then by size as before; a forced family filed under `paper` with its edges and never chosen; one
   law alone a zone. `dex_check.known_first` chooses P1 first, put into the focus's seeds campaign;
   `zone_search.step_problem` lets a centre step within its own terms and budget (P1's complexity is 7 against the
   study's 6, its couplings past the blind sampler's bound). The focus says "the centre of a zone, chosen on paper
   first".

## What was measured

The paper screen on study 178's 1,068 laws (the bundle's `tables/laws.ndjson.gz`), at N=4,096:

| verdict | laws | of which |
| --- | --- | --- |
| forced | 337 | 236 empty, 70 at the cap, 21 pairs, 10 rings |
| shaped | 399 | 168 whose degree terms alone want 0, 168 open, 24 pairs, 24 the cap, 15 rings |
| loose | 145 | beta times the gap below 1 |
| set by degree | 121 | |
| on a tie | 66 | |

| law | on paper |
| --- | --- |
| S178-C15-G142 | forced, rings: degree 2 at 2.881 a node against 4.173 for 3; holds while the abs term is above 0.372 times |
| S178-C15-G73 | set by degree, 7 by 0.456 a node; the anchor up to 1.03 times (then 8), down to 0.773 (then 6) |
| S178-C15-G2302 (zone 1) | shaped: degree 6 by 0.00617 a node, its squares 42 times that |
| S178-C15-G2320 (zone 2) | set by degree, 8 by 1.72 a node, its squares 0.008 of it |
| P1 | shaped: degree 4 by 5 a node, its squares 1.4 times that |

On zone 1 the paper's degree edge for term 1 is 1.8 times, then degree 7, where the search read its edge between 1.8
and 1.9 times. Zone 1's centre reads shaped, so the screen draws it no edge: its term 2 line held down to 0.05 times
where the degree terms alone turn to degree 7 at 0.56; its squares, 42 times the gap, hold the degree.

## Acceptance, line by line

| the acceptance | the test |
| --- | --- |
| the push's seeds first, then the zone's run beside it; the zone's run under way goes on; its probes read; unpushed, the zone alone | `tests/integration/test_the_fleet_runs_one_mode_at_a_time_and_the_push_its_own_ladder_postgres.py` |
| the slot split follows the push's tier with the rest beside it | `tests/integration/test_the_push_list_is_the_operator_s_queue_postgres.py` |
| every verdict of the paper; G142 rings, G73 set by degree with its edges solved, P1 shaped; a zero temperature law's couplings scaled read the same | `tests/unit/test_the_paper_screen_reads_a_law_s_degree.py` |
| a shaped law alone before a larger family set by degree; a ring family on paper, never chosen; P1 chosen once; its steps within its own terms | `tests/unit/test_zones_are_ranked_on_paper_and_the_lattice_control_comes_first.py` |
| one law alone is a zone | `tests/unit/test_the_first_zone_is_chosen_to_confirm_fast.py` |
| P1 chosen first from a verified dex, run in S, its ten lines stepped; the dex's zone next | `tests/integration/test_study_178_reads_a_dex_in_as_its_own_campaign_and_verifies_it_first_postgres.py` |
| no output of the sparse anchor law moves | `tools/outputs_of_a_law.py --against` 902's record: 0 changed |
| the full lane green | the Verification below |

## What it does not do

* **178's blind draw**: its design is committed; a draw aimed on paper is for the study after it ("Next, in order",
  item 1).
* **Zone 1's lessons in the search** (curves from 1,024, couplings as ratios at zero temperature, open lines stepped
  further): item 2, once P1's zone has read.
* **A verdict on structure**: the screen reads energies, not the dynamics; zone 1's centre is shaped on paper and its
  lattice starts are frozen at zero temperature.

## For the operator

* Merge 902's pull request, then 903's; apply 898 to 903 to study 178 with one restart of the fleet.
* The next zone chosen is P1's. Zone 2 (S178-C15-G2320) is in focus now; "skip this law" on the Map page ends it and
  chooses P1's at once.

## Verification

4286 passed, 41 skipped in 1190.40s (3 lanes at once)
