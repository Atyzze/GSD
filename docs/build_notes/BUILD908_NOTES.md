# Build 908: the dex's scores read again where they were recorded, the Dex page and its sync, the ladder trimmed

**Type: a fix build, on the operator's word of 2026-11-28 16:54 to 17:13**, made on 907 from study 179's bundle of
2026-11-28 16:13Z. For study 179: it applies with one restart of the fleet, and its first act is to read the dex's
confirmed laws again at 16,384. No score, kind, gate, decision or probe reading of any law moves (`tools/outputs_of_a_law.py
--against` 907's record: 0 outputs changed); no frozen source, no file under `scaleflow/`, `decisions/`,
`measurements/`, the engines or the schema.

## What the operator asked

"37 of 231 confirmed laws the screenshot says meanwhile our home page doesnt show a single scorer nor a single probe?
thats wrong ... is it because they need higher N to get to their first scoring rung? thats something every
zone/candidate should store/remember so we know how high we need to go to be able to verify its claims" (16:54);
the fleet ladder: the `+N` under graphs gone, the stops' heads shorter, `cut` among the rules, the probe group "probe
timings", each probe's memory under its time, and "why does d_B read 0ms twice?"; then (17:00) "the dex verification
should definitely have a big progress bar at the top of the map page, perhaps even call the page dex", the zones
"visually distinctive ... something evolving/dynamic", and "make sure the dex entries can contain cpu/device type used
to get to the reported timings, which are never treated as science but as a bench mark"; and (17:12) the far road,
written into `docs/ROADMAP.md`, "The far road", and `docs/HISTORY.md`.

## What 179 showed (bundle of 16:13Z, on 907 since about 15:43Z)

A progress reading: the dex check is under way, its predictions not judged. **Every law of the dex scores 0 in 179 by
construction, not by its physics.** The score pairs sizes from 4,096 on, each at least three times the last
(`law_score.pairs`, a frozen source), so its first pair is 4,096 and 16,384; 907's design sets no `verify_to`, so the
dex campaign (C8) reads every law to 4,096, the top of the base block, and stops it there (`ladder_complete`).

| what | 179 at 16:13Z |
| --- | --- |
| the dex check | 141 confirmed, 0 denied, 0 unmatched, 90 owed, of 231; read to N=4,096 |
| C8's laws | 148 decided, 142 through the base block, none bought at 16,384 |
| scoring laws in the study | 0; every C8 law's score a zero with no size (`top_n` null) |
| the dex's claims of the 141 confirmed | 140 first scored at 16,384, 1 with no score under this science |
| the dex's claims of all 231 | 183 at 16,384, 46 at 65,536, 1 at 262,144 (above 179's ladder), 1 none |

"Confirmed" means every chain at 64 to 4,096 reproduced to the bit: the engine and the seeds hold. The score is a
claim about larger graphs, and nothing read it again. The zero's missing size is why the Top list said "no probe
settles on any start" where it should have said "not yet at N=16,384" (`score_board.of` dropped it). "d_B 0ms":
each probe is timed to the microsecond (the estimator rounds to 6 decimals); the ladder's query rounded the medians to
the millisecond, and the box covering of a 64-node graph takes tens of microseconds.

## The criterion, set before the change

* A law of the dex is read again to the smallest size a score above zero was recorded at under the dex's own science,
  in a campaign laddered to that size with the design's own budgets (8 T at 16,384, 24 T at 65,536: the budget the
  score was recorded under), and its score there is compared with the scores recorded there: reproduced, differs,
  short (stopped by a rule below it), above the ladder, or no claim.
* The claims begin once every chain is compared, beside the zone search, in the fleet's Dex step; the zone choice and
  the order of the fleet do not change.
* The dex records each law's claim (the size, the scores there, the deepest) and from which size and start each probe
  first read; each zone the larger of its held size and its centre's claim; both carried through every merge.
* A zero is shown with the size it was read to.
* Timings carry the machine they were taken on; no score, check, verify, merge key or science hash reads it.

## What changed

1. **The claim** (`operations/dex_claims.py`, `claim_of`, `probes_from`; `operations/dex.py`, `merge`, `own_part`):
   every law of a dex gets `claim`: `n` the smallest size a score above zero was recorded at under the dex's science,
   the `scores` there, the `deepest` such size, and `probes_from`, the first size and start each probe read at, from the
   folder's own measurements (cached by row count); each zone gets `verify_to`. On 178's dex: 230 claims.
2. **The scores read again** (`dex_claims.keep`, from the controller's dex pass after the dex check): once every chain
   is compared, each law's claim above the dex campaign's level is read in a campaign of that size
   (`study_design.dex_campaign(..., claims=True)`: kind `seed`, its study design's `dex_claims`, laddered and budgeted
   to the size; `study_seed.seeded_campaign` passes it over), one campaign a size; once the law is decided there and
   its claim's size has its seeds, its score is read (`DecisionStore.law_score`) and judged, its chains at the deeper
   sizes compared with the dex's. The dex check's bound on the Dex step (`dex_verifying_to`) is lifted then, so the
   deeper runs are claimed. A law's base block runs again there: about a fifth of its cost at 16,384, a twentieth at
   65,536, for one decision path and one score board.
3. **The Dex page** (the Map page renamed in the nav and at `/dex`, `/map` kept; `resources/ui/map.js`, `syncPanel`;
   `services/api/focus_route.py`, `sync_of`): "Syncing to the dex" opens it: one bar in three parts (the chains, the
   scores, the zones), each as wide as its work in hours (the zones a fifth, not priced), alive while it runs, full
   when done; a card a part with its verdicts, the hours spent and left; a table of every size with the seeds done,
   running and queued and the time left by the medians of its own runs (a size not yet timed priced from the one
   below, marked); every score's own row; the machine the timings come from.
4. **Zones as shapes** (`map.js`, `zoneGlyph`): each zone of a region drawn as a star, a spoke a parameter of its box,
   breathing from how far it may go down to how far up, slowly turning, its hue from its kind and number, each held
   edge a green tip and each moved one amber.
5. **The machine** (`operations/hosts.py`; `dex.own_part`): the controller notes the host (CPU model, cores, threads,
   memory, system) in the flag `hosts_seen` when it changes; the dex's `hosts` holds each under its id and every
   chain its `host`, by when its run finished (before the first note, the first machine). Never science: the README
   says so, `dex.like` and every check leave it out.
6. **The ladder** (`resources/ui/app.js`, `observability/rung_distribution.py`): no `+N` under graphs; the red group
   "stopped by rule" with `broke`, `no d`, `known`, `cost`, `total` and `cut` (moved from the evolving laws, not in
   total); the probe group "probe timings"; group heads clipped with their whole text as a mouse-over; a probe under a
   millisecond in microseconds; under `sum` the peak memory of probing one seed (median/heaviest, from
   `analysis_queue`), since one process reads all four probes of a seed.
7. **A zero keeps its size** (`score_board.of(..., top_n)`; `landscape_worker`; `study_tables.law_score_of`).

## What it does not do

* **Each probe's own memory**: the probes of a seed run in one process, timed inside the estimator
  (`measurements/estimators.py`, the table's key); a peak per probe needs that file, the operator's word first.
* **Nanoseconds**: the estimator records microseconds, enough for the smallest probe read (tens of microseconds).
* **The zone gate for the blind draw, a campaign per zone, every law tagged** (907's plan for 908): moved to 909.
* **A probe's first size from a dex alone**: a dex written before 908 carries rung means, not each start's readings;
  `probes_from` fills as the folder reads the law.

## For the operator

* Merge #44 to #49, then this; apply 908 to study 179 with one restart of the fleet. Its dex check goes on as it
  was; once every law is compared the scores are read again, 183 laws at 16,384 and 46 at 65,536, about 70
  core-hours by the medians of 179's ladder (4 to 5 hours of 16 workers, sharing with the zone search).
* Choose: the scores read beside the zone search (built, recommended: the zones go on) or before the first zone
  (the zone search waits those hours).

## Acceptance, line by line

| the acceptance | the test |
| --- | --- |
| a claim is the smallest size a score was recorded at under the dex's science; probes from any start; the verdicts | `tests/unit/test_the_dex_says_where_each_claim_is_read_and_on_which_machine.py` |
| the dex carries claims, zones' sizes and hosts through write, read and merge; a host is never part of a run's match | same |
| the host noted once, again on a change; a chain before the first note the first machine | same |
| a zero keeps the size it was read to | same |
| after the chains, a campaign a claim's size, laddered and budgeted as the design, the laws in it, the bound lifted, the scores judged, the sync's parts | `tests/integration/test_the_dex_scores_are_read_again_where_they_were_recorded_postgres.py` |
| the ladder: no `+N`; broke, no d, known, cost, total, cut; probe timings; microseconds; probing memory | `tests/ui/dashboard_smoke.js` |
| the Dex page: the nav, the sync bar, its cards and sizes, the zones' breathing shapes | `tests/ui/dashboard_smoke.js` |
| the full lane green | the Verification below |

## Verification

4319 passed, 41 skipped in 1689.50s (3 lanes at once)
