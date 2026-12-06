# Build 970: the verify starts with the study; a size's budget on the ladder; a finished row folds green; the handover

**Type: three points of the operator on 187's second start, and the handover of this session** (2026-12-05 23:26,
with 187's bundle of 22:15Z and two screenshots: "why that delay? please fix", "the budget on the N64 is suddenly
price in T? 96T???", "dont change the color/background to orange ... switch it to green instead ... and dont change
the color of the progress bar itself", "a new build 970 that is the handover build for this convo/context, so a new
agent knows where we're at and whats running"; 23:29, the Dex page's two lists, for 971). Made on 969. No frozen
source is touched (78 frozen, 0 drifted), the schema is 966's, no output of a law moves (`tools/outputs_of_a_law.py
--against` 960's record: 0 changed), and `tests/fixtures/committed_readings.json` does not move.

## What is running

**Study 187 runs on 969** on the operator's host (`/data/projects/GSD/187/main`), since 2026-12-05 22:07:17Z, with
`dex_186_2026-12-05T09-49-33Z` read in: its second start, the first having stood still on 968. Its bundle of 22:15Z
reads as it should (`tools/study_187_reading.py`: the step never failed, nothing judged yet); at 22:27Z the Dex page
showed 16 workers on the verify campaign, the first zone verified to the bit. 970 changes nothing 187 computes.

## The operator's points

1. **The delay at the start.** On the host 187 began at 22:07:17Z and its verify campaign was given its 122 laws at
   22:12:00Z: 4 min 43 s in which the dex's own campaign ran its three laws on three workers, then one longer chain
   (three runs of 128 sweeps at 4,096), then up to a minute for the check's next pass. The verify never depended on
   those laws; the check simply asked for it last. **Now** the sample of one law of each zone is released at the
   check's first pass (`dex_check.sample_first`), and the verify campaign is read in the dex's tier, law by law,
   the dex's own campaign offered first (`work_groups.tier_of`, `in_turn`; `worker.offers`): its few laws and the
   verify campaign's run at once, and a law of the verify ends while the others still run, so "N of 125 laws"
   moves from the start. The check's sentence names both ("122 still to read, beside 3 laws the record holds no
   whole reading of"). A law run here that later joins a zone already asked for gives that zone two readings: none
   on 187's dex. **Rehearsed twice** (187 started here, two workers, the operator's dex; the second time on the
   final tree): the 122 laws, the host's count, were asked for 33 seconds after the dex was read in; the workers
   took the dex's own campaign's runs first, then the verify's, one law's sizes in order.
2. **"96 T" at N=64 on the fleet ladder.** The row is every campaign's merged, and its limit was the largest of
   theirs: the standing controls give every size at least four hours of work, 96 T, so a known answer is never cut
   short, and their runs at 64 were queued. The study's own limit there is 400 G, and the cell took its unit from
   the largest number. **Now** a size's limit is the one most of its graphs ran under (`study_scope.
   _most_ran_under`): 400 G, and the cell reads in G as the rows beside it. The header's line says so.
3. **A row of "Now researching" that ended.** Every ending but "measured" and "handed to the probes" was drawn as
   an alarm, amber ground and amber bar: so was a seed that simply ended while its size had runs queued. **Now** a
   row that ended without failing folds away green, its bar the colour it had; only a failed run is amber
   (`system.css`, `liveGraphBar`, `liveProbeBar`).
4. **The Dex page's two lists** (23:29). The upper is one row a law, the lower one row a run; with one run a law
   under way they are the same eleven rows. It is the first item of 971, the pass for what is said or made twice
   (`docs/agent/NEXT_BUILD.md`), with what this session already knows of the kind: a focus campaign's part known in
   six places, which is what stopped 187 on 968.

Beside them: P10's reader says "not yet", not "holds", while only the campaigns that verify the record have run.

## The handover

A session that starts here reads `docs/WHERE_WE_ARE.md`, `docs/agent/HANDOFF.md` ("In five minutes"),
`docs/agent/NEXT_BUILD.md` and `docs/agent/STUDY_187_READING.md`, then asks the operator how 187 stands and for
four files: 187's newest bundle, the dex its folder writes, `dex_186_2026-12-05T09-49-33Z` and
`study_186_2026-12-05T11-57-10Z`. The plan: 971 the pass for what is said or made twice (the inventory first, sent
to the operator); 972 187 judged whole, sooner if its bundle comes sooner; 973 what a dex records of a zone; 974
the run without a dex. What this session learned is in `docs/LESSONS.md`, "From the session of 959 to 970". The pages
read first are near their 120 kB: move a fact to its home before adding one.

## Standing with the operator

- **187 runs; nothing is asked of them now.** A bundle and the dex once the zoning says done.
- **970 into the running folder or not** is theirs: it changes pages and the order of a start, nothing 187 reads.
- **Told at 968 and 969**: P11 against the edges 186 found; P3's band 26 to 43; P10 for the campaigns there are.
- **Asked at 968, for after 187**: should a dex record a zone's latest search (973)?

## Tests

`tests/unit/test_the_work_groups_share_the_fleet.py`: the verify campaign is read with the dex's laws, the dex's own
campaign first; every part a focus campaign is made with has a mode and a tier.
`tests/unit/test_a_size_s_budget_is_the_one_most_graphs_ran_under.py`. `tests/ui/dashboard_smoke.js`: a row that
ended keeps its bar's colour and folds green. `tests/unit/test_study_187_searches_186_s_zones_again_on_seeds_3_to_5.
py`: P10 is not judged on the verifying campaigns alone. `tests/integration/test_a_register_of_this_host_and_
science_is_read_in_with_no_law_run_again_postgres.py`: one reading a zone is asked for at the first pass, beside the
law run here.

## Verification

4725 passed, 41 skipped in 1397.36s (3 lanes at once)
