# Build 969: study 187 can run; its P10 worded for the campaigns it has; the handover

**Type: a fault that stopped study 187 at its start, mended and rehearsed; a criterion's fourth version; the
handover** (the operator, 2026-12-05 21:37: "can we get a handover build instead? so that a new agent can pick up
from a clean context"; 21:45, with 187's first bundle and two screenshots: "this build is supposed to be a cleanup
but ... its less solid than the previous build .... it doesnt even start the proper work and idles at 0 workers").
Made on 968. No frozen source is touched (78 frozen, 0 drifted), the schema is 966's, and no output of a law moves
(`tools/outputs_of_a_law.py --against` 960's record: 0 changed). `tests/fixtures/committed_readings.json` moved: one
criterion added, `study_187_criterion_4.json`.

## What stopped 187

187 is the first study whose zone search runs on other seeds (3 to 5) than the record's (0 to 2). Only such a study
makes the verify campaign (part V, `zone_search.verify_campaign`, written at 935): one law of each zone run again on
the record's own seeds before the first zone is chosen. 185 and 186 ran on the record's seeds, where that reading is
done in the edges campaign, so the verify campaign had never been made on a host. Three places decide what the fleet
may run, and none knew part V:

- `operations/modes.py`: while the dex is being checked the fleet is in the zone search and runs only its campaigns
  (parts N, S, E and the dex's own). The verify campaign was counted with the blind draw, which is held.
- `scheduling/work_groups.py`: its runs were given the blind draw's tier, in Python and in the claim's SQL.
- `operations/zone_search.owned`: it was not a campaign the focus owns, so the controller would have run a decision
  pass on laws the focus buys whole.

So on 968 the 122 laws were put (1,464 runs queued), no worker was allowed to take one, and the check waited on
exactly those runs: 16 workers idle, the System page reading `WORK_SUPPLY_STARVED`. Nothing of 961 to 967 made it;
968 was the first build 187 was started on, and it had not been started once in the sandbox before it was handed
over. The reader's dry run on 186 could not show it: 186 never made the campaign.

**Mended**: part V is a campaign of the zone mode and tier and is owned by the focus, as the edges campaign is
(`zone_search.OWNED`); its runs show as the dex's on the Dex page (`zone_live.roles_of`).

## The rehearsal

187 was started for real in the sandbox on the mended tree (`main.py run --study 187`, two workers, a folder under
the tree and a schema of its own, the operator's dex of 09:49Z in its `import/`). It took the same path as the host:
four laws of the dex's campaign checked (two confirmed to the bit, two unmatched, the same four), then at 17 minutes
"verify_again: 122" and campaigns 9 (edges) and 10 (verify) made. The fleet's mode then listed 5, 6, 7, 9 and 10,
and workers took the verify campaign's runs: 123 at N=64 in the first minutes. Two of its laws, brought to the
front of its queue (in the rehearsal's database only, the other laws' queued runs dropped so that two cores could
finish them), ran whole to 4,096 and were verified against the record **to the bit, 96 of 96 chains each**
(S176-C12-G1, S176-C11-G1), through the steps the host takes (`dex_check.read_again`, `chains_here`,
`register.note`): the dex check then counted 4 confirmed and 120 owed. **Not rehearsed**: the rest of the verify,
the second size and the zone search on seeds 3 to 5; two cores would need hours for what the host does in minutes.
Those are paths 187 takes first too, so its first bundle is read for where it stands before anything else.

How to do it again is in `docs/agent/ENVIRONMENT.md`, section 9.

## The fourth criterion

`graph_scale_dynamics/resources/readings/study_187_criterion_4.json`, superseding the third, which stays as
committed. **Only P10 changes**; every other prediction is the third's word for word and no band moves. The stalled
bundle showed the campaigns a 187 has: two verify the record on seeds 0 to 2 (the dex's own and the verify
campaign), and the standing controls run known answers on seeds 0 to 2 in every folder since 542. P10 as written
("every chain this folder runs outside the dex's own campaign runs on a seed from 3") would have failed on any 187.
It now reads: every chain of a campaign of the study runs from seed 3, but in the two that verify the record; the
standing controls are named with their seeds and not judged (`study_187_reading.p10`, `verifying_campaigns`,
`controls_campaigns`). It is committed before 187's second start; the first ran four laws of the dex check and no
reading of any prediction. That bundle also showed 27 zones offered before the second size; P3's band is left as it
was.

**187 takes the dex as recorded** on the operator's host: about 215 of 341 laws are not run again, 125 are. So S1
to S3 are read on those 125 laws' runs; a law held as recorded is counted and not judged
(`docs/agent/STUDY_187_READING.md`). The operator's first start read in the dex of 09:49Z, not the one of 00:16Z the
pages named; it holds every law of the earlier one with not a word or number apart, and the reading takes the dex
the folder read in.

## The handover

`docs/agent/STUDY_187_READING.md`: the files and how to know each, the command, what 968's dry run read, what is
not a fault, what to do when a prediction fails or the study stands still, how the judged reading is committed.
`tools/study_187_reading.py --judged <out>` writes the judged reading and refuses without all four files. The plan
for 970 to 972 is `docs/agent/NEXT_BUILD.md`; the lessons of 959 to 969, `docs/LESSONS.md`. A correction to 968's
pages: that a dex keeps a zone's first mapping was found at 958 (186's P5); 968 found that 187's P11 still read
those edges.

## Standing with the operator

- **187 starts again**: a new folder on 969, a dex of 186 in its `import/`; the folder of the first start is left.
- **Told at 968**: P11 reads against the edges 186 found itself; P3's band is 26 to 43. **Told at 969**: P10.
- **Asked at 968, for after 187**: should a dex record a zone's latest search (971)?

## Tests

`tests/integration/test_two_campaigns_of_one_law_on_different_seeds_share_no_chain_postgres.py`: 187's verify
campaign is owned by the focus, is a campaign of the zone mode while the dex is checked, and a worker takes its run
(fails on 968). `tests/unit/test_study_187_is_judged_first_on_nothing_having_moved.py`: the fourth criterion changes
P10 alone; a judged reading names its four files. `tests/unit/test_study_187_searches_186_s_zones_again_on_seeds_3_
to_5.py`: P10 counts the two campaigns that verify the record and names the standing controls apart.

## Verification

4723 passed, 41 skipped in 1415.44s (3 lanes at once)
