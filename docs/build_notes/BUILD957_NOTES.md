# Build 957: 186 on track so far, the one recompute as a press, 187 read against 186

**Type: what the wait for 186 allowed** (asked 2026-12-04 18:27, with 185's bundle and 186's of 17:24Z). Made on
956. No frozen source is touched, no decision rule moves, the schema is the same, and no output of a law moves
(`tools/outputs_of_a_law.py --against` 956's record: 0 changed). `tests/fixtures/committed_readings.json` moved: 187's
second criterion added.

## 186 so far

186's bundle of 17:24Z (on 954, 14 zones mapped) against 185's bundle; P1 to P3 from the dex of 10:00Z, no newer dex
sent (`tools/study_compare.py`, contract `gsd-study-compare-4`).

- **P4 holds**: 294 of 295 decision sequences are 185's on these rules; the one apart is a law 185 decided under 942's
  price, which the criterion lets differ (on 2 December its longer chain at 4,096 ran past its budget and was read;
  since 943 a budget is a ceiling from the first chunk, so 186 parks it over budget). A refusal 185 kept nothing to
  replay is read as recorded: the curvature control's law, refused as an invalid spec in both.
- **P5 holds**: 14 of 14 zones mapped are 185's zones of their class and terms with the same centre, and 58 of 58
  edges are in 185's very brackets, read from the zones each bundle's focus mapped (no dex 185 needed).
- P1 and P2's rungs hold, P3's 8 laws read on shorter chains than the record, as at 955. Only P2's per-start numbers
  still want dex 185.

## What changed

1. **The one recompute as a press** (`operations/recompute.py`, the Dex page). Read from the dex this folder wrote:
   each law with readings above the sizes this folder read each of its starts at, priced at the record's own chain
   time of one reading a size. A press puts those laws on the push list after any already there, each until the
   deepest size the dex holds it, so the push's own memory, room and kept runs apply. On dex 186 of 10:00Z: 505
   readings of 296 laws, about 105 chain-hours as recorded. A second press adds nothing.
2. **The comparison** (`research/study_compare.py`): a decision 185 kept no inputs for is read as recorded; a
   decision whose 185 seed ran past its budget is one decided under 942's price, said apart from the rest; without dex
   185, P5 is read from the zones each bundle's focus mapped.
3. **The second size runs the record's longer chain** (`dex_groups.longer_first`): before a law's reading at 16,384 is
   taken, where the record holds its chains there at a longer length on a seed run here, that seed is run once more at
   it (`dex_check.buy_longer`, by "the second size") and its wait starts again; 26 of dex 185's laws hold one.
4. **No grouping event every minute** (`dex_groups.group`): a law judged and still probed was counted unread against
   a list that left it out, so the grouping was written again each pass with the same counts (186, 10:25Z to 10:35Z
   and 12:26Z to 13:51Z); now it is compared with what is kept, and the number waiting is said.
5. **187 is read against 186** (`study_187_criterion_2.json`, superseding the first, which stays as committed): its
   record the dex 186 writes, 186 its control, the design as committed (its sha256 the same), no band moved; the
   ladder and the ring run beside its read-in on a press, so its zones stay 186's classes.

## Tests

`tests/integration/test_the_read_in_runs_the_longer_chain_its_record_ran_postgres.py` (the recompute end to end),
`tests/unit/test_the_second_size_runs_the_longer_chain_its_record_ran.py`, the waiting law in
`tests/integration/test_a_law_is_read_only_when_the_probes_of_every_seed_have_ended_postgres.py` (it fails on 956),
`tests/unit/test_study_186_is_read_against_185_whole.py`, `tests/unit/test_study_187_searches_186_s_zones_again_on_seeds_3_to_5.py`,
and the Dex page's smoke check.

## For the operator

- **957 can replace 956 in 186's folder**: nothing 186 still decides moves (its second size is read, 334 of 334).
- **Once 186 is done**: press the ladder and ring, then the recompute, on the Dex page; send 186's last bundle and
  dex, and dex 185 if it is at hand.

## Verification

4681 passed, 41 skipped in 1496.41s (3 lanes at once)
