# Build 959: 186 judged whole, no science moved, each difference a reading of other chains or seeds

**Type: a study's judged reading, with three of its readers mended and the scouts' known answers left out**, the
first build of 958's plan (`docs/agent/NEXT_BUILD.md` of 958, "959: 186 judged whole"). Made on 958. No frozen
source is touched (`tools/science_freeze.py`: 78 frozen, 0 drifted), no decision rule moves, the schema is the same,
and no output of a law moves (`tools/outputs_of_a_law.py --against` 958's record: 0 changed). It moves
`tests/fixtures/committed_readings.json` by one line, the judged reading
`graph_scale_dynamics/resources/readings/study_186_judged.json`.

**The overhaul moved no science.** Wherever study 186 ran again a chain that 185's record holds, under the same
execution, it is the same to the bit, and every number, word and zone that differs is a reading of other chains or
of fewer seeds: where 186 or this build runs those, it reads the record's numbers to every stored digit.

## What was read

186's bundle of 2026-12-05 00:47Z (made on 957) and its dex of 00:16Z, both taken before either press of the Dex
page (neither holds a ladder or ring chain, and nothing on the push list came from the recompute); 185's bundle
`study_185_2026-12-03T14-43-59Z`; dex 185 of 2026-12-04 07:55Z, the one 186 read in (its `dex.json` sha256
e167a717...; 186's focus register and its dex's sources name it), and dex 185 of the 3rd at 14:46Z, the one the
criterion's `numbers_from` names (8b568d4a...), read too. The operator sent dex 184 as well; nothing here reads it.

## 186 on its criterion, as written

| | the dex 186 read in (07:55Z of the 4th) | the dex the criterion names (14:46Z of the 3rd) |
|---|---|---|
| P1 | holds: 37,332 of 37,332 chains under the same execution to the bit | holds: 35,740 of 35,740 |
| P2 | fails: 2,371 of 2,520 starts' numbers at 4,096; 1,689 of 1,689 rungs on the very same chains | fails: the same 149 starts; 1,639 of 1,639 rungs |
| P3 | fails: 307 of 315 laws' words at 4,096; 295 of 295 at 16,384; 295 of 295 classes | the same |
| P4 | holds: 6,006 of 6,018 the same, 10 still deciding, 2 under 942's price, 0 apart | the same |
| P5 | fails on one zone: 18 of 19 centres, 73 of 73 edges within a step | the same |

So 186 does not pass as written: P2, P3 and P5 fail. The criterion's `what_follows` asks each failure named law by
law and chain by chain, with the first build of 945 to 952 that moves it; none does, and each has its cause below.
P1 also counts 14,736 chains the same to the bit under an execution recorded otherwise and 536 run here alone; none
is apart.

## Each failure, by the reading behind it

**P2's 149 starts, 22 laws** (`research/study_compare.provenance`: each number is matched to the reading of the new
bundle's rows that gives it, `tables/rung_readings` for a campaign, `tables/readings` and `tables/chains` for a
seed):

1. **63 starts of 11 laws: the old number read here too, on the chains it was read from.** Each is the central law of
   one of 186's zones (S186-Z6-G0, Z7, Z8, Z10, Z13, Z14, Z15, Z16, Z20, Z22, Z168). Dex 186 holds its read-in's
   reading (campaign 8, the design's 16-sweep chain on seeds 0 to 2); dex 185 holds the record's longer chain (128
   sweeps; 64 for Z13 and Z168), which 186's zone campaign (5) ran again to the bit and reads to every stored digit
   of dex 185. Two readings of one size stand in 186's folder and its dex keeps the shorter: what 960's item 2 asked
   to look for, found.
2. **71 starts of 9 laws: the old number read on fewer of the very same seeds.** Dex 185 carries them as recorded
   (dex 184 holds the same numbers for all nine), read by older folders on two of the three seeds (S182-C5-G607
   seeds 0 and 2, S177-C12-G565 1 and 2, S181-C5-88457254 0 and 2, S182-C5-G646 1 and 2, S176-C11-G79 0 and 1,
   S176-C9-G1951 1 and 2, S182-C5-G214 0 and 1) or on one (S181-C5-429aae60 seed 1, S181-C5-G211 seed 2); the
   likeliest reason is a law read before every seed's probes had ended, which 918 stopped. 186 ran those very chains
   to the bit and reads all three seeds; on the seeds the old number holds it reads the old number to every stored
   digit. 958's causes "one seed's" and "another study's run" were these; S181-C5-G211 was put under "shorter
   chains" by 958's first-cause rule.
3. **15 starts of 2 laws: the old number read on chains not run here.** S183-C5-G67 and S186-Z17-G0 (S183-C5-G184),
   the record's 128-sweep chains at 4,096 on seeds 0 to 2. 186 never ran them: S183-C5-G67 was read in on 953's
   design alone (since 955 a read-in runs the record's longer chain first), and for S186-Z17-G0 its decision parked
   the longer chain over budget at 4,096 (943's price; the criterion lets 185's laws decided under 942's price
   differ). **Both were run again on this build** (`tools/proof_rehearsal.py --law <id> --longer`, on the mended
   rebuild below). S183-C5-G67: 12 of 12 runs to the bit, and at 4,096 the record's 128-sweep chain on seeds 0 to 2
   to the bit, its starts' numbers dex 185's to every stored digit and its words the record's (DDDDDKDK).
   S186-Z17-G0: 9 of 12 runs to the bit, and at 4,096 its record refused on all three seeds, "past its budget in
   work before a whole chunk it could be read from": 183 ran that chain on 916, its first chunk 1.06 to 1.13 times
   its budget, and since 943 a budget is a ceiling from the first chunk (a change of the science on the operator's
   word of 2026-12-03, before the overhaul). Run with its budget raised by a quarter, past its overrun, its chains on
   seeds 0 to 2 are the record's to the bit: 943's ceiling is all that moves it.

**P3's 8 laws**: 7 of the first kind (S186-Z7-G0, Z10, Z13, Z14, Z15, Z16, Z22) and S186-Z17-G0 of the third:
each one's words in dex 186 are read on the read-in's 16-sweep chain, the record's on its longer one.

**P5's one zone.** 18 of the 19 zones 186 mapped whose class and term set 185 mapped have 185's centre, and all 73
of their edges lie within a step of 185's. The 19th, S186-C8-G2596 (keeps fcc, the rest another dimension;
degree_fourth_sum and square_count), is a second zone of a class and term set whose first, S186-C8-G2791, is
185's to the centre: 185 tried the zone around G2596's centre too and left it unconfirmed ("1 of its 2 laws within
0.1 read alike at N=4,096; 67% must"). Its two near laws are the same in both studies; one is S186-Z15-G0, whose
words are EDADKAKL on the record's longer chain and EDADAAKA, the centre's, on 186's read-in: the first kind again.
Eight zones 186 mapped are of a class and term set 185 holds no zone of, which the criterion does not predict.

**P4**, read as the criterion words it ("every decision 186 makes on a law 185 decided"): 10 sequences were still
deciding when the bundle was taken, each law's first decision at 4,096 (run its longer chain) 185's and its longer
chain still running (S186-C1-G2431, G2464, G3280, G3295; S186-C2-G1963; S186-C3-G1054; S186-C4-G1567, G1954,
G2014, G2530). 958's reader counted a sequence not yet finished as apart.

## What 959 mended in the readers

1. **A longer chain is rebuilt as its folder ran it** (`operations/zone_bench.longer_chain_of`, read by
   `zone_bench.rebuilt`): a chain whose sweeps multiplier is above the design's first at its size was a longer
   chain, its ceiling four times the design's (`decision_store.LONGER_CHAIN_CAP_FACTOR`) and its budget the design's
   `longer_chain_budget_scale` times the size's. Rebuilt with the design's ceiling (64) and budget, the record's
   128-sweep chain of S183-C5-G67 ran 7,864,320 moves where the record ran 31,457,280: a rebuild apart, not a run.
   Now 264 of 264 rebuilt executions of 182's and 183's longer chains at 4,096 are, key for key, the executions
   186's folder recorded running them. 958's "13 of the 14 runnable" counted runs under the old rebuild.
2. **The comparison** (`research/study_compare.py`, `gsd-study-compare-6`): each start apart named by the reading
   behind each number (above); P3's laws apart by the same; a decision sequence that is the first of 185's and ends
   on `run_next` is still deciding, not apart; a zone read against the old study's zone of its centre, else of its
   very class and term set, with a second zone of a class and term set said with the old study's try at its centre.
   958 matched a zone by its term set within another's, which paired four of the eight zones 185 holds none of with
   zones of other term sets and read one edge against dex 185's zone 7, whose edges are an older study's.
3. **The rehearsal runs the record's longest chain** (`tools/proof_rehearsal.py --longer`): at 4,096 every seed of
   the law's longest recorded run, its starts' numbers read by the conditions reader and held against the dex's,
   its words against the record's (`proof_rehearsal.top_read`).
4. **The scouts read no campaign of known answers** (`operations/scouts.known_answers`): the standing controls'
   campaign was read as drawn blind, so three controls went onto 186's push list as lucky hits (below).

## The lucky hits, and the operator's push

**None of the 12 lucky hits of 21:40 keeps a d above 1 from empty or random at 16,384**, nor the five pushed on to
65,536: each was one seed's reading at 4,096 (S186-Z9-G22's random start read d_V 3.00 on one of three seeds, its
chain from empty an empty graph) and reads nothing at the larger size, or single probes on graphs in pieces (the
largest component at most 28% of the nodes, d_s at most 1.07). Of the five hits after 21:40, C9-G4, C9-G1 and C9-G7
are the standing controls P2, P1 and the cubic law, whose twin starts at its own answer (`control_init_by_law`), so
the start the scouts read as random reads the lattice (d 2.0, 2.0 and 3.0): known answers read as drawn blind and
put on the push list; this build leaves them out. The controls themselves read as in 185 (P2, N1, N2 and C1 pass;
P1 fails as it did there, d_V 2.36 at 65,536 against 2 within 0.1). S186-C4-G2791 and S186-C1-G28 (00:15Z and
00:45Z) have read 4,096 only: from empty d_s 1.25 and 1.19, half the graph in pieces.

**S186-C5-G16 was not pushed; S186-Z10-G0 was**, to 1,048,576 (21:06Z). By 00:47Z it ran 16,384 to 262,144 on three
seeds: the bcc lattice it keeps reads all four probes at each size (d_s 3.09, 2.99, 2.98; d_V 3.00; d_B 2.89,
2.91, 2.92; d_w 2.01, 1.98, 2.02), as 958 expected of a 3D lattice kept, and the tesseract it keeps reads all four
from 65,536 (d_s 4.06 and 3.96, d_B 3.63 and 3.71, d_w 1.89 and 1.91). Both are lattices kept, none grown: its chain
from empty is in pieces (6% to 16% in one component) and its random start reads nothing at mean degree 19. The
bundle's score board had not read campaign 10, so its band is not said here.

## Found for the builds after

- **Two readings of one size** (960, item 2): for the 11 laws of the first kind 186's dex keeps the read-in's
  shorter chain beside the zone campaign's longer one. 960 makes a law's conditions take the longer.
- **The per-seed table carries no dimension of the chain from empty**: the view `readings` reads `{d_s,value}`, and
  a measurement keeps its own as `{d_s,d_s}` (`d_V_window`, `d_B`, `d_w`), so 0 of 28,732 rows of the empty start in
  186's bundle have one. **The per-start rung table lacks rungs**: 2,072 of campaign 11's 4,393 and 12 of campaign
  10's 67 have no row of `rung_readings`. Both are views of the schema, so 963's (a new folder).

## For the operator

- **Nothing to apply to 186's folder**: 959 reads it. Its scouts change matters for 187's folder; in 186's the three
  controls stay on the push list as hits, behind the operator's push and 24 class pushes.
- **The two presses of the Dex page can go ahead now** (the ladder and ring, then the recompute); 960 reads them from
  a dex and a bundle taken after both. Keep dex_186_2026-12-05T00-16-12Z: it is 187's record.

## Tests

`tests/unit/test_study_186_is_judged_whole.py`: a longer chain rebuilt with its folder's ceiling and budget; a
sequence still deciding; a zone read against its centre's, then its very class and term set's, a second zone said;
each start apart named by its reading, the fewer seeds named; the rehearsal's longest chain on every seed, read
and held; the scouts reading no campaign of known answers; and the judged reading whole
(`tests/unit/test_study_186_s_judged_reading_holds_together.py`). The first gate failed twice: a roadmap line named
958's plan section, renamed here, and `test_a_cell_goes_first_to_the_kernels_killer_and_ends_with_its_suite` read the
orphan's pid file between its creation and its write, three lanes at once; `tests/support/calibration_fakes.py` now
writes it whole and moves it into place.

## Verification

4694 passed, 41 skipped in 1508.42s (3 lanes at once)
