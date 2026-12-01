# Build 919: the pages read the register

**Type: a feature build of pages, on the operator's words of 2026-12-01 15:29, 16:27 and 17:40** ("keep making the
next builds in 1 go for as far as you can until you need/have more data from the current study 183"). Made on 918,
merged as pull request #55. No frozen source is touched and no reading, score, kind, gate or decision of any law
moves: what changes is what the pages show and one scan's state. Study 183 runs on 916 and is not touched.

## What changed

**1. One timeline on the Dex page** (asked 17:40: "why is our zoning progress bar so much smaller than our initial
sync to dex? perhaps we can consolidate them into 1 progress bar area"). The sync panel draws the check, the second
size and the zoning as one bar, each phase as wide as its time, and one table under it: done of what, time so far,
what is left, about when it ends (`dex_groups.timeline`, `map.js` `syncTimeline`). The share at the top is time so
far of time so far and left, so a zoning of sixteen hours no longer reads 100% after a check of two. The small bar
beside "candidate zones searched" is gone where the timeline shows it.

**2. The check's time left is priced from the record** (`dex_check.seconds_of`, `note_seconds`;
`dex_groups._by_size`, `wall_ratio`). The record holds every chain's seconds. A seed left to run is priced at its
own law's seconds at that size in the record, times the ratio of this folder's wall time to the record's at that
size once five laws have run there; a law the record holds no time of is priced as before. Replayed on study 183's
check before any seed ran: 11.7 hours of workers' time told, 12 spent (its Dex page at 16:27).

**3. A term named by its number carries its chip** (asked 16:27: "so we know ... WHICH term is being meant here").
"term 2 c0" in the Dex page's work list and in the law page's zone table is followed by the term's chip as the
law's title card draws it; a term switched off is drawn as its chip with its k; a class's term sets are drawn as
chips beside their count, two shown and the rest folded (`map.js` `partHtml`, `termSetsCell`; `candidate.html`;
the rows of `zone_live.reading` and `law_place.reading` carry the law's `terms`).

**4. The fleet ladder's work is one column** (asked 15:29). Budget and most used are one column of five numbers
in one unit: the lightest 5% of seeds, the median, the heaviest 5%, the most, and the limit. The scan keeps a
sample of every seed's work at every size beside the most (`observability/kappa_seconds.py`, contract
`gsd-kappa-seconds-2`; a folder's earlier state is read again from its first measurement, 2,000 every thirty
seconds a campaign).

**5. The Top page reads the register** (asked 15:29). A fourth section lists the zones of the dex this folder
last wrote, deepest reading first: the law shown (the central law where there is one), its class and the class
found for it, its terms with their couplings, the largest size in the record and the largest run here, whether a
run here verified it and how, which of its laws read otherwise and where, its box and the edges held, and a push.
Above it: the science hash, the analysis and the calibration table's hash every reading was made under
(`register.top`, kept as a flag when the dex is written; `/api/focus/top`).

## What it does not do

- **The probes' time is not in the check's time left**: the record holds a chain's seconds, not its probes'.
- **The Top page shows the register as of the last dex written**, at most ten minutes behind a change, the 40
  zones read deepest; a zone's own page is the atlas of 926.
- **A term's chip is drawn where a page names a term by number or lists term sets**; the plots' legends are 920.
- **Nothing on a host has run it**; study 183's folder is 916.

## For the operator

- Nothing to do for study 183. A folder on 919 shows all of this from its first minute; the ladder's work column
  fills over the first quarter of an hour.
- 920 is next: the push followed on the law page, then its four tabs.

## Acceptance, line by line

| what | where it is held |
|---|---|
| the Top page lists a zone read to 1,048,576 in the record and to 16,384 here, one verified, one read otherwise | `tests/ui/dashboard_smoke.js`; `tests/unit/test_the_register_holds_zones_only_each_with_every_reading_by_its_size.py`; on a database in `tests/integration/test_a_register_of_this_host_and_science_is_read_in_with_no_law_run_again_postgres.py` |
| the ladder's column shows five numbers and keeps the table's shape | `tests/ui/dashboard_smoke.js`; `tests/unit/test_the_ladder_s_work_is_a_spread_of_the_seeds_work.py`; `tests/integration/test_kappa_seconds_postgres.py` |
| an ETA within a factor of two on a check replayed from its times | `tests/unit/test_the_check_s_time_left_is_priced_from_the_record_and_the_phases_share_one_timeline.py` |
| one timeline for the check, the second size and the zoning | the same, and `tests/ui/dashboard_smoke.js` |
| a term's chip where a page names a term by its number | `tests/ui/dashboard_smoke.js`, `tests/ui/candidate_smoke.js` |
| no reading of any law moved | the gate's science freeze |
| the full lane green | the Verification below |

## Verification

4455 passed, 41 skipped in 1159.37s (3 lanes at once)
