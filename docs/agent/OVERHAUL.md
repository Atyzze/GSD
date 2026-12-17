# The overhaul, 945 to 953: what it is for, its design and its builds

Written at 945. The operator asked on 2026-12-03 for an analysis of the data and code at 944, the soundness of the
classes and how they could be better, and the data restructured, with one limit: a folder must still read dex 185,
though it may write a new dex, ideally with the calibration table inside so no table is measured again; study 186 then
gives numbers close enough to 185's that the science is shown unchanged and only the structures leaner; a ninth build
hands over (15:53). The analysis and the plan went to them as two documents; at 18:30: "Agree with all
recommendations, make all the builds". This page is the plan as built, read before any build from 946 to 953.

## What a class is for (the answer 945 read)

A class is **a result, named in the shared language, and decisions read it**: the null map of the fourteen terms
needs classes that hold over noise, order and size, named by known geometry, and the park, search and push decide on
them. Reading B (`docs/readings/class_reading_1_judged.md`, criterion committed first) measured it on study 185:

* **The paper predicts most of a law's words.** From its terms and the paper screen alone, nearest neighbours give each
  start's word at 4,096 for 79 to 83% of 2,275 laws (the most common word 57 to 67%), the role for 83%, all eight words
  at once for 60% (42%). A forest outside the tree reached 86 to 88%; the tree has no such dependency. What running
  adds is the rest: about one word in five.
* **Every start adds to the others**: a start's word is told by the other seven and the law for 90 to 94% of laws,
  never 95%, so none of the eight is redundant on today's terms.
* **Probes**: taking d_V out changes 4.5% of the words; d_s 0.4% of words and 10.5% of the anchors; d_w 2.4% of the
  anchors; d_B changes 0.1% of words and no anchor (it stays: the instrument does not move in 945 to 953).
* **Outcomes are anchored**: a reading that reads a dimension is named by the calibration table's lattice it cannot be
  told from (d1 to d4: 106, 110, 237 and 37 of 2,298 settled readings), the 98 left grouped by complete linkage. It is
  order-free and moves 0.39% of law pairs under one standard error of noise; today's grouping (the first example,
  lowest first) moves 24 to 46 laws under random orders and 2.6% of pairs.
* **A law's class is its eight settled words**: each start's word where it holds at 4,096 and 16,384, unsettled where
  it does not (117 classes on dex 185's 315 laws, 86 holding nine tenths). Scheme 916's 37 classes are its projection,
  so 185's classes are read exactly as they were. Adding the outcomes to the class moves eight times the law pairs
  under noise (0.24% against 0.03%; 125 laws move in some draw against 30), so the outcomes are read beside the class,
  not in it (B5 failed as predicted; the rule chose the words).
* **The second size settles too little**: 129 of 295 laws change a word between 4,096 and 16,384, every reading at
  16,384 on one seed. 186 reads two more seeds there where a word changes, as a reading that does not act.

## Can the moves reach a geometry (the answer 945 read)

Reading C (`docs/readings/reach_geometry_1_judged.md`, committed before its seeds ran): **no arm brings P1's chain
from empty to its lattice**. As the fleet runs it (250 sweeps at beta 2) it ends at 0.53 of the torus's energy at
1,024 and 0.30 at 4,096; a hundred times longer at 0.78 and 0.75; cooled from beta 0.5 to 8 over 25,000 sweeps at 0.83,
0.79 and 0.73 at 16,384, falling with N. Its ends hold a node of degree 4 in 99% and up to 0.8 squares a node, but
read d_s 3.7 to 5.1 where the torus reads 2.0 to 2.1, the half-volume radius 7 to 10 against 16 to 64: a glass of
squares, not a lattice. A cooling that ends at beta 2 ends below the same sweeps at beta 2 (R3 fails), and the torus
given melts and forms again with the chain from empty. **So the survey's negatives are bounded by its dynamics**: "no
law grows a dimension" cannot yet be told from "the moves cannot reach one", and the paper says so. Replica exchange
and a graph grown node by node are the next ways to sample, after 953.

## The design

Read up from below: a chain run is read; readings are settled over seeds and sizes; a law's class is its settled
words, with each read start's anchored outcome beside it.

**The rows** (schema 3, new folders; the old tables stay written beside them for the frozen readers):

| row | one row is | key |
|---|---|---|
| `laws` | a law, its canonical spec | its hash |
| `batches` | laws run together under one set of rules, with a role: blind, zone, verify, seeds, edges, depth, push | id |
| `batch_laws` | a law's state in a batch | batch, law |
| `seeds` | a law at one N on one seed number under one execution | law, N, seed, execution |
| `chain_runs` | one start of one seed: moves, accepted moves, final and peak edges, largest degree, work, termination | seed, start |
| `readings` | the probes on a chain run's graph | chain run |
| `rung_readings` | a law at one N on one start over its seeds | law, N, start |
| `starts` | a start of the registry: builder, dimension, degree, local structure, reference cells | its hash |
| `design_starts` | which starts a study, zone or law has on | owner, start |
| `classes`, `law_class`, `outcomes`, `zones`, `zone_edges` | the class reader's results and the zones (950) | |

**The dex of contract 3** (946): a packed folder: `manifest.json` (contract, maker, the science with both
calibration hashes, each table's columns, rows and sha256, one root hash) and gzip NDJSON tables `laws`, `zones`,
`seeds`, `chain_runs`, `readings` (one row per distinct reading, every start at every size the folder read),
`classes`, `calibration_cells`, `calibration_provenance`, `executions`, `hosts`, `sources`, `verifications`.
Standard library only. It reads dex 1 and 2 as today; `tools/dex.py convert` writes contract 3 from either. A folder
whose table is missing installs the dex's table when its cells hash matches the dex's science: no cell measured when
the dex was made on the same host model, the usual 27-cell check on another. Bundles carry one calibration table,
schema and log, named by hash in each campaign's evidence.

**The seed policy** (948): a design names how a seed's chains run: **tied** (185's: one job of eight chains, the chain
from empty's cap ending the rest, one budget, one certificate; the default, its path untouched) or **islands** (one
job a chain run, the same cap rule for every start, its own budget and certificate, the twins' agreement a reading
after both end). The random streams are keyed as today (engine contract, law, N, seed, start), so a chain no coupling
touched gives the same bits either way. 186 runs tied; islands are measured on 185's coupled seeds and offered for 187.

**The registry of starts** (948): a start is registered once, under its own hash, with its builder and reference
cells; any start can be switched on for a study, a zone or a law and filled in later for seeds already run, as an
island with its own stream so no other chain moves. Recommended on from 187: ring, ladder, honeycomb, diamond; four
four-cycles for laws that make a line; the Laves net and the random 3-regular graph registered and off (the trial of
2026-12-03 on 16 laws: the Laves net is the honeycomb's twin in 16 of 16, the random 3-regular graph dark in 12).

**The class reader** (949): words by today's rules (the same by construction), sub-words (kept untouched, reworked,
in pieces; dark connected or not), the class as the eight settled words, the anchored outcomes beside it, one name for
one outcome, the class block recomputed whenever a dex is written, scheme 916 the projection. Known answers committed
before any law is read: every lattice family of the table anchors at its dimension from 4,096, and no random graph,
tree or hyperbolic family anchors at any. `universality.found` reads its outcomes from it and still acts on nothing.

## The map of 944's inventory (`docs/agent/past/INVENTORY.md`)

| at 944 | from 946 to 953 |
|---|---|
| `campaigns`, the focus's part letters, the blind batches | `batches`, each with its role (950); "campaign" said only where a frozen source reads it |
| `candidate_specs` | `laws` (947), the old table written beside it |
| `campaign_candidates`, `candidate_state_history` | `batch_laws` and its history (947, 950) |
| `jobs` of kind simulate | `seeds` (947); a job stays the unit of work, one seed tied or one chain run as an island (948) |
| eight chains inside one envelope blob | `chain_runs` (947), the blob kept for the graph |
| `measurements.metrics_json`, `rung_summaries` | `readings` and `rung_readings` (947); `rung_summaries` kept for the frozen decision engine |
| `four_rung_phenotypes` | retired at 953 once no reader is left (a reading over the base block is `rung_readings`) |
| the control flag's focus keys `dex_groups`, `regions`, `zones`, `register`, `names`, `universality` | `classes`, `law_class`, `outcomes`, `zones`, `zone_edges` (950); the flag keeps the fleet's steering only |
| phenotype, kind, form, type; four-rung phenotype; scores | the class (settled words) and its outcomes on every page (951); the score stays as the decision engine reads it |
| class letters and K-codes, outcome O-codes | one name per outcome, the class named by its words; 185's K-names kept as a projection (949) |
| zone, region | zone, a region of law space where a class holds (950); "GG region" retired |
| study, campaign, part, batch | study and batch (950) |
| a law's identity split by campaign | one `laws` row, its batches joined (947); `law_elsewhere` reads it |
| 944's comparison of job specs (`operations/kept_runs.py`) | a seed looked up by its identity before it is queued (947); the comparison retired at 953 |
| the tied seed (`engine/chains.py`) | the seed policy: tied as now, islands beside (948) |
| `artifacts`, `attempts`, `analysis_queue`, `engine_decisions`, draws, `events`, `control` | kept as they are |

## The builds

Every build ships whole, keeps the tree's rules (no comment in the code, tests that run it, its notes, the full lane)
and moves none of: the estimator and its closure (fingerprint `e639334808716378`), the engines' inner loops, the
probes, the score, the decision engine's rules. Schema changes come only in 947 and 950.

| build | what | acceptance |
|---|---|---|
| 945 | readings B and C, this design, `tools/class_audit.py`, `tools/data_audit.py`, study 185's record, the header's "GSD B945" | the tools give the analysis's counts on 185's bundle and dex; B and C judged against criteria committed first |
| 946 | the dex of contract 3, its calibration table inside; `tools/dex.py convert`; the bundle's copies gone | dex 185 reads as on 944; 185 to contract 3 and back the same in every field; at most 5.5 MB with the table; a fresh folder holding only it starts with the table installed and no cell measured |
| 947 | schema 3: laws, batches, batch_laws, seeds, chain_runs, readings, rung_readings, written beside the old tables | a mini-study's chain-run rows equal its envelopes to the bit, its readings today's numbers, its rung readings dex 185's conditions numbers; every decision replays the same |
| 948 | the seed policy (tied, islands) and the registry of starts; the frozen sources engine/chains.py, scaleflow/one_shot.py and scaleflow/equilibration.py re-anchored for the islands path only | under tied every chain of 40 seeds of dex 185 the same to the bit; under islands every chain no coupling touched the same; the Boltzmann known answers and engine parity read again |
| 949 | the class reader on reading B's class | 315 of 315 laws keep their 916 class; no law moves under 30 random orders; the outcomes move at most 0.5% of law pairs under noise; the known answers pass |
| 950 | classes, zones and the study's state as rows; batches in every page and file | the focus flag at most 100 KB on a mini-study; every page answer and the dex the same as on 949 for the same state |
| 951 | the pages and readers on the rows: class first, each start's curves and controls | the UI smoke cases on real rows; every reader of `docs/agent/NEXT_BUILD.md` on the new bundle |
| 952 | study 186 ready: its design and criterion, `tools/study_compare.py`, decisions replayed apart from their facts | a rehearsal of 20 laws of dex 185 passes the comparison whole |
| 953 | the handover: the pages rewritten for the rows, what 945 to 952 left unreached removed | a consolidation by `tests/unit/test_build_cadence.py`; the read-first set under 30k tokens |

## Study 186: the proof run

186 reads dex 185 again on 185's own seeds and seed policy, so any difference it shows can only be the overhaul's: a
new folder on 952, dex 185 in its `import/`, every law; each law run again to 4,096 on the seeds its record names and
at 16,384 on seed 0 as 185 read it; tied; scheme 916 acting; the new classes shown beside; two more seeds at 16,384
where a word changes, read and not acting; then the zoning as 185's design. What it must reproduce, from
`graph_scale_dynamics/resources/readings/study_185_record.json`: every chain the record holds the same to the bit;
each start's numbers at 4,096 the same to the digits dex 185 stores; every word at 4,096 and 16,384 and the 916 class
of all 315 laws read; the decisions the same as 185's replayed on 952's rules; each zone's centre the same and each
edge within one step. What may differ, and is named: the order zones are taken in, a search given up on its clock,
the second size's wait, the laws 185 decided under 942's price. The design committed at 935 as 186 (seeds 3 to 5)
becomes 187, on the same build.

## The decisions taken (the operator's 18:30, every recommendation)

186 the proof run, tied, the new classes beside and not acting, two settling seeds at 16,384; the dex's tables gzip
NDJSON; 948 moves the three frozen run sources for the islands path only; no calibration cell measured on adoption
from the same host model, the 27-cell check on another; the starts above on from 187, filled in as islands in 186
read and not acting; the reading first (B and C in 945), the data layer next, the reading layer on B's answer, then
outward (the replications, a short paper, letters to their authors) after 953.

## What was made (953)

Each build against the acceptance above; what it left is said where it left it, and gathered here.

| build | made | read against its acceptance | left |
|---|---|---|---|
| 945 | readings B and C, this design, the audits, 185's record, GSD B945 | B and C judged against criteria committed first: a law's terms predict four of its words in five, the class read as its eight settled words; no arm brings P1 from empty to its lattice | |
| 946 | the dex of contract 3 with its calibration table inside, `tools/dex.py convert`, a bundle keeping each evidence file once | dex 185 reads as on 944 and the same in every field to contract 3 and back; 4.0 MB with its table; a fresh folder takes the table with no cell measured | |
| 947 | schema 3: `seed_chains` and the views over what the fleet writes | the slice's chain-run rows equal its envelopes to the bit, its readings and rung readings the bundle's | |
| 948 | the seed policy (tied, islands) and the registry of starts | 60 of 185's coupled seeds tied to the bit; as islands every twin the same and all 360 skipped chains run | |
| 949 | the class reader | 315 of 315 laws keep their 916 class, none moves under 30 orders, 0.39% of law pairs under noise; the known answers' A2 and A3 hold, **A1 fails on 14 of 720 lattice cells** (12 of D4), each left unanchored, none at another dimension | whether an outcome should anchor by dimension alone |
| 950 | the study's state as rows, the zones, edges and classes as views | the flag 86,739 bytes of 185's 1,611,547; every page and the dex read the state whole | "batches" to 951; **the seed looked up by its identity not made** (its key folds in the engine's sources) |
| 951 | the pages on the rows: a law's class first, each start beside its control, the Top page's classes, the rows in the bundle | the smoke cases on the new payloads; a bundle's tables as the views read them | **"batches" on every page not made** (220 places of text, 470 of the smoke harness) |
| 952 | study 186 the proof run, its criterion (superseded twice before it starts, the third read), `tools/study_compare.py`; 935's 186 renumbered 187 | rehearsal 2, every run 185 made itself: 106 of 106 runs to the bit and 30 of 30 rungs once each run of a seed run twice is paired with its own record (a fault of 934's pairing, fixed); rehearsal 1, 20 laws of older studies: 201 of 209 runs, the 8 apart escalated runs whose execution the dex does not record, and 8 rungs within 1.8e-15 of the operator's host; 944 reads every difference alike | the two settling seeds at 16,384, for 187 |
| 953 | the handover, a consolidation | no file of behaviour moved; the read-first set under 30,000 tokens | |

**What the overhaul found beside what it made.** 185's own decisions do not replay whole on 944, the build they were
read on, nor on 952: of 17,127 decision sequences 61 give `stop` where 185 ran on (the price of 942 against
944's), one holds a decision with no inputs to replay, and 10,109 of 17,225 decisions differ in one recorded fact
(`first_chunk.from_sizes`, empty when written, filled on replay). 186 is read against what 185's facts give now. And 934's zone benchmark paired a seed run
twice under two executions (a longer chain's second run) with the other run's chains (`zone_bench.spec_of` keyed a
job by its seed alone; fixed at 952): every difference 952's first rehearsals showed at 4,096 was that, and none was
the engine's or the overhaul's.

