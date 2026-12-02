# Build 935: a zone searched on other seeds, and study 186

**Type: a mechanism and study build, on the plan of 2026-12-02 10:08 (the old 932).** Made on 934. A design may name
the first seed its chains run from; study 186 is designed and committed on it. No frozen source, score, gate,
reading or decision moves; a design that names no first seed runs as before, seed for seed.

## What was asked, and what was not done

* **Asked**: with a first seed a study can be told to start from, a study reads 184's zones on seeds 3 to 5 and
  says, edge by edge, whether an edge belongs to the law or to the seeds it was found on. **Acceptance**: a design
  that names its first seed, a test that two campaigns of one law on different seeds share no chain, a criterion
  committed before the study.
* **Found while making it**: 184's first bundle against the dex it read in (both on seeds 0 to 2) finds 4 of 20
  edges again: edges recorded under the scheme before 916 and searched again under 916. The scheme moves an edge
  as a seed would, so seeds are told apart within one design and one build: study 186 (seeds 3 to 5) against
  study 185 (seeds 0 to 2), both read against 184's last dex.
* **Not made here**: a study that searches each zone on both seed sets in one folder.

## What changed

* **A first seed** (`ladder.first_seed`): `study_design.campaign_spec` writes it into every campaign a design makes
  but the dex's, whose readings verify the record on the record's own seeds (`first_seed_of`);
  `decision_store.enqueue_seeds` numbers a rung's seeds from it (`job_creation.first_seed`, `seeds_of`). The
  decision engine counts seeds and never numbers them.
* **The dex verified on the record's seeds**: where the edges' campaign runs on other seeds, the sample of one
  reading a zone is bought in a campaign of its own (`zone_search.verify_campaign`, the focus's `V`), and a centre
  read on other seeds is not compared with the record's print (`zone_search.on_the_record_s_seeds`).
* **Each edge the law's or the seeds'** (`operations/seed_edges.py`, `tools/seed_edges.py`): an edge found again in
  the same bracket or a step from it is the law's; further, or not found again, the seeds'.
* **Study 186** (`study_186_design.json`, `study_186_criterion.json`, `tools/study_186_reading.py`): 185's design on
  four new search seeds and chains from seed 3; P1 to P9 as 185's, P10 the seed sets apart, P11 at least half the
  edges the law's. 185 on the same build is its control.

## Study 184's last bundle (14:13Z) and dex (14:11Z)

By its criterion 7 of 9 hold: P1 fails on its premise (the dex taken as recorded, 929's notes), P3 with 23 zones
offered (24 to 40 predicted); the zoning was done 7.5 hours after the second size began (14 predicted), no step
failed, the fleet computed 89% of its time and 1.3% went to interrupted attempts. The dex: 118 zones, 315 laws, 44
classes of 25 outcomes, six outcomes holding 95% of the settled readings; "a graph no probe reads" alone 63%. By
role, of 249 laws grouped: 193 keep a lattice given, 37 change one into another dimension, 10 turn lattices into a
line, 8 make a line from empty or random, 1 nothing; no start from empty or random reads a dimension above 1. 30 of
the 44 classes hold one zone: a class is a combination of outcomes, so classes multiply. 278 of the 315 laws run at
zero temperature, where a lattice kept is a local minimum of the energy. The tesseract start is unsettled in 58 of
the 103 laws with an unsettled start.

## What moves

* Nothing for a design without a first seed. A study on 186 runs every campaign but the dex's on seeds 3 to 5 and
  makes one more campaign, `V`, for the dex's sample.
* `tests/fixtures/committed_readings.json` gains two lines, the hashes of `study_186_design.json` and
  `study_186_criterion.json`, so neither is edited after the study starts.

## Acceptance, line by line

| what | where it is held |
|---|---|
| two campaigns of one law on seeds 0 to 2 and 3 to 5 share no chain; a third on 0 to 2 reads the first to the bit | `tests/integration/test_two_campaigns_of_one_law_on_different_seeds_share_no_chain_postgres.py` |
| 186 verifies the dex on the record's seeds in `V` and searches from seed 3; 185 verifies in its edges' campaign as before | the same file |
| 186's design is 185's with a first seed of 3 and new search seeds; every campaign but the dex's carries it; its criterion holds its hash and 185's P1 to P9 | `tests/unit/test_study_186_searches_184_s_zones_again_on_seeds_3_to_5.py` |
| an edge within a step is the law's, further or gone the seeds'; P10 and P11 judged as the criterion says | the same file |
| the full lane green | the Verification below |

## Verification

4549 passed, 41 skipped in 1380.43s (3 lanes at once)
