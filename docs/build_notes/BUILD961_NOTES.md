# Build 961: one reading of a law at a size, and two faults that cost a law

**Type: the first build of the cleaning before 187: one rule for which run a number is read from, which moves
results (17 laws of 186's read-in, each named below), and two faults**. Made on 960. No frozen source is touched
(78 frozen, 0 drifted), the schema is the same, and no output of a law moves at the sizes the record holds
(`tools/outputs_of_a_law.py --against` 960's record: 0 changed; a law there runs in one campaign).

**The operator's decisions** (2026-12-05 12:17, "yes, continue", to the six of 12:05): the ladder and ring campaign
and the recompute press dropped; the tools of finished pilots and studies archived; the standing controls' ladder to
1,048,576; one price of a seed's memory for the table and the push; the pages say class and zone; the order 961 (one
reading), 962 (one list of what runs, one definition of a seed's time and memory, one push list, the drops), 963 (the
schema, the docs, the gate), then 187 as the stabilization study (12:01: "stabilization+refactor+clean+consistency/less
code"), judged first on nothing moved.

## One reading of a law at a size

**Before**: a law's conditions, so its words, its class, its zone's judge and its dex entry, were read from one
campaign's runs (`dex_groups.chains_of`), while another campaign of the same study could hold a longer run of the very
same seed. In 186, 11 zones' central laws were read from the read-in's 16-sweep runs while the zone campaign ran
the record's longer chain (959's "first kind"), and the conditions, once kept, were never read again.

**Now** (`dex_groups.ONE_READING`): a law's reading at a size is, for each seed the campaign reads there, that
seed's longest run in the study: its own campaign's or another's of the same study and the very same starts
(`dex_groups.alike`), the longer kept, its own on a tie (`dex_groups.rows_of`, read by `select_best_runs`, the rule a
campaign already used inside itself). A campaign reads its own seeds only, so seed sets kept apart stay apart (187's
dex on 0 to 2, everything else from 3; a seed is the same draw in every campaign, `domain/randomness.derive_seed` of
the law, size and seed alone). Every reader of a law's conditions takes it: the classes, the dex and its probes
(`dex_claims.probes_of_law`), the zone judge and the zone search's kinds and types (`focus._rows`), the study map's
kinds, the law page's class line, the scouts, the push ladder. A longer run is bought only where the study holds
none (`dex_groups.at_own_pairs`): the second size (`longer_first`) and the dex check (`dex_check.chains_here`) count
another campaign's run of the same seed, so the read-in no longer runs again what a zone campaign ran (960's notes
asked). A kept reading carries its basis, the count of runs it was read from (`dex_groups.bases`, `stale`, a light
query `measurement_keys`), and is read again when that count changes. Readings kept before 961 have none and are read
again once. The decider still judges a campaign's own runs: it decides what that campaign runs next; so do a
campaign's stored per-start blocks (`rung_summaries`), which the analyzer writes from its own runs.

**Measured on 186's last bundle, of 11:57Z** (sent as the operator closed it, 13:04; the same rule on its tables:
each seed of the read-in at 4,096 from its longest run among campaigns 1 to 5, 8, 10 and 11, the eight starts; 6, 7,
12 and the controls left out). 19 of the read-in's 334 laws are read from a longer run elsewhere: the 17 its bundle of
08:26Z showed, each from the same runs, and two blind laws that blind batch 4 ran longer since. Every run the rule
picks for them is the longer one for all three seeds: each campaign holds a 16-sweep run and a longer one of each
seed, every chain of a run one length. Words below in the starts' order (empty, random, square,
triangular, cubic, bcc, fcc, tesseract): e empty, d dark, K kept, L a line, A another.

| laws | the longer run | the rule reads | words |
|---|---|---|---|
| S186-Z7-G0, Z10, Z13, Z14, Z15, Z16, Z22 (central) | zone campaign, 64 or 128 sweeps | the record's numbers | back to the record's (Z10 LdAKAKAK to AdAKAKAK; Z15 edAdAAKA to edAdKAKL) |
| S186-Z6-G0, Z8, Z20, Z168 (central) | zone campaign | the record's numbers | already the record's |
| S186-Z171-G0, Z236 (central) | zone campaign, 128 | longer than the record read | move, as read here: Z171's cubic kept to another; Z236's square kept to another, its cubic another to a line |
| 6 of 185's blind laws that dex 185 holds without words (S185-C4-G4078, G5749, G796, G5791, G748; S185-C2-G460), which 186's blind batches 2 and 4 drew again | blind batch, 64 or 128 | longer than the read-in's 16 | two move (G4078's triangular kept to another; G5791's cubic another to dark, its tesseract kept to another), four stay |

The first two rows are 959's first kind, all 11: the rule reads the record's numbers to their stored digits
(`study_compare.rung_gives` on the zone campaign's rows), so P2's first kind is none. The last two rows move away from
the record or from 186's dex because the run the rule reads is longer than either read: a lattice that read kept on 16
sweeps reads another on 128. The words of the last two rows are read here from the bundle's means, a method that gives
the folder's own words for 16 of the 19 laws (Z171 is one of the three it misses), so they are a reading, not the
folder's. **For 187**: under the rule nine zones' centres read other words than dex 186 of 00:16Z, 187's record,
holds for them (Z7, Z10, Z13, Z14, Z15, Z16, Z22, Z171, Z236 by 186's names), and two other laws too; all 19 read
other numbers. So 187's criterion gets a third version, written and committed before 187 starts, that says these laws
apart (964 in `docs/agent/NEXT_BUILD.md`).

**186 as it ended** (its bundle of 11:57Z against the one of 08:26Z): its last 3.5 hours went to the blind draw (2,640
laws to 3,350) and the zones' edges (990 laws to 1,006); no pushed or control law ran deeper (S186-Z10-G0 and three
controls at 1,048,576). Its last dex, of 09:49Z, holds the 339 laws of the dex of 00:16Z with not a word or number
apart, and two blind laws more without words (S186-C1-G2347, S186-C4-G1600): 187's record stays the dex of 00:16Z.

## Two faults that cost a law

- **A start the dimension rule has no band for** (`research/dimension_rule.kind_of`): a dimensional ladder or ring
  chain was looked up in the calibration's lattice table and threw `KeyError`, and 4 laws of 186's campaign 12 were
  stopped for it, zone 10's central law among them. A chain the calibration has no band for now gets no kind.
- **An error that cannot change** (`db/decision_store`, `FIXED_ERRORS`, `FIXED_ERROR_SECONDS`): a law whose reading
  failed the same way was retried every pass for an hour before it was stopped, about 5,500 passes a law. An error the
  code makes (a key, a type, a value) stops its law after five passes and a minute; one from outside it (the disk, the
  database) still gets the hour.

## Left for 962 and 963

Readers that still read one campaign's runs, each found by a search for `.measurements(` and `chains_per_rung(`: the
law page's readings and charts, which join other campaigns by their own rule (`services/api/readings_route.py`,
`law_elsewhere.py`: a size from the campaign with the most seeds; `services/api/main.py`'s law route); the every-chain
report's scores (`reporting/every_chain_report.law_scores`); three research tools (`control_verdict`,
`phenotype_rebuild`, `proof_rehearsal`). 962 moves the pages and the report to this rule with the rest of "one
definition for every number a page shows". The ladder and ring campaign, its counter and the recompute go in 962; the
views that drop rows, in 963.

## Tests

`tests/unit/test_a_law_is_read_from_each_seed_s_longest_run.py`: a seed read from its longest run in the study, a
tie its own, another study's or other starts' runs never, a folder with no study read alone; a kept reading read again
when a longer run of one of its seeds lands, and once when it has no basis; another campaign's runs kept only at a
size and seed the campaign holds; a longer run the study already holds not bought again; the focus, the study map and
the dex's probes reading through the rule; no kind for a start without a band; an error the code makes stopped in a
minute, one from outside given the hour.

## Verification

4711 passed, 41 skipped in 1594.56s (3 lanes at once)
