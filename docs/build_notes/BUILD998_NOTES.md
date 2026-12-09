# Build 998: the stall of 188 fixed, one name a law, and study 189

**Type: a fix to what the fleet runs, the names on every page, and study 189 designed** (the operator, 2026-12-07
11:29: "this changes our priorities as this is a critical bug, why isnt it allocating work? what stalled the fleet?
starting a new study 189 from scratch with a new build that specificially addresses this issue first"; 11:30, of the
names: "It can/should probably be addressed in the same build"; 11:49: "we will be testing the blind mapping again
first"). Made on 997. Four frozen sources move (`decisions/evidence.py`, `engine.py`, `decider.py`, `gates.py`), re-anchored
and named below; the rules revision moves from 782 to 998. No engine, no schema; the schema is 966's.

## What stalled 188

From 188's last bundle (`study_188_2026-12-07T10-26-05Z`, build 996, sent at 11:29) and its dex of 10:03:56Z. At
10:02:34Z the focus took S188-C4-G1090 and the fleet went into the zone search, which until 998 barred every other
campaign: the blind batches' last runs ended at 10:02:10Z to 10:02:36Z and their 337 queued runs (74, 76, 94 and 93
in campaigns 1 to 4) waited from then on, none leased. The zone's neighbours (campaign 5) ran to 10:15:10Z; 51 of 52
were judged. The last, e201d210cc3c, ended its 16,384 rung with 2 of 3 seeds certified and one refused, not at rest
(STRUCTURAL_TREND at the ceiling). **The fault**: the engine builds the rungs it decides on from the evidence's cells,
and above the base block (64 to 4,096) the cell was made without the rung's refusal; its readings withheld, the 16,384
rung had no mean degree and so was no rung at all (`rungs.rung_from_entry`). At 10:15:27Z the engine saw 4,096 as the
top and decided again "run 16,384" (`dimension_shows`); those seeds had all ended, so it made no work, was decided once
more at once with no work again, and nothing in flight ever asked for a third decision. The focus waits until every
neighbour is judged (`focus.needs`, "every ring: 51 of 52"), and the mode held the fleet for the zone while a law was
in focus (`modes.zone_work`), whether or not the zone had anything to run: from 10:15:27Z no worker ran. The focus
page said "no zone has work: the blind draw has every worker" meanwhile, its judge (`focus.waits_of`, entries with a
search) not the mode's. The same fault had left five more laws so, each "run 16,384" with no work, in the blind
batches: 7f5ad8b7f253 (campaign 1, since 09:58:07Z), 317e7f7f6e3c (2, 09:10:22Z), 1c2148b675c2 and 7d03b62ed750 (3,
09:04:03Z and 09:57:25Z), 7b945bb746de (4, 09:59:59Z). 180 and 183 had met the bar before by other paths.

## What 998 changes in what the fleet runs

1. **A refused rung reaches the engine at every size** (`evidence._refusal`, one function for the base block's cells
   and the sizes above it): the engine holds the ladder at a refused 16,384 and buys its longer chain from the seeds'
   saved states, or stops, as it did at 4,096 and below (991). Shown on 188's own numbers
   (`tests/unit/test_study_188_s_refused_rung_above_the_base_reaches_the_engine.py`): before the fix the engine saw
   64 to 4,096 and decided `run_next` 4,096 to 16,384, 188's decision; after it, `longer_chain` at 16,384.
2. **A buy that made no work is never the last word.** The decider's guard (`decider._no_work`) already decided a buy
   that made no work again at once, and on the same buy again only said it in an event (`buy_made_no_work`) and left
   the law live. Since 998 that second buy parks the law with everything it measured kept (`parked_for_no_work`, the
   rule `made_no_work` among the parking rules and an operational gate of its own, a hold with nothing to let
   through, drawn on the gates map), so a law cannot be left live with nothing to run, and a zone waiting on it reads
   it as decided. A law whose seeds ran and whose probes ended with nothing read buys its size again and is parked so
   too (`test_engine_campaign_decider.py`), where 997 left it live. With the refusal of point 1 the guard should part none; it is there for a path
   of the engine not yet seen. The rules revision moves to 998 (a rule decides otherwise at a refused size above
   4,096, and one parks): a decision recorded before replays under 782.
3. **The zone leads and the blind ladder fills what it leaves free** (`operations/modes.py`, `gsd-fleet-mode-3`). In
   the zone search, and in the N-push with the zone beside it, the mode's campaigns are the zone's (`first`,
   `modes.first_campaigns`) and every blind one after them. Nothing new decides the order: the work groups' offers
   (`worker.offers`, `work_groups.ordered`) already rank the zone tier first, the Dex laws next, the blind draw, then
   earlier laws' leftovers; only the mode's filter had left the blind campaigns out. The analyzer claims the zone's
   probes before the rest. A run under way is not stopped for a zone's, but one of the blind draw: where a run of the
   zone has waited three seconds with no worker free, the newest running blind run gives its slot, its seed saved
   (`scheduling/pressed.makes_room`, the operator's press of 944 made general rather than a second rule beside it: a
   press takes from any run but the push's first law, a zone's run from the blind draw alone; `room_reason` says which,
   `YIELD_REASON` or `MODE_YIELD_REASON`). The blind ladder outside a zone is as before; a zone's run outside one
   still waits for its mode.
4. **The focus's words take the mode's judge** (`focus.waits_words`): where `modes.zone_work` says a zone holds the
   fleet, the page says so and what the law in focus waits on ("S188-C4-G1090 is in focus, waiting on every ring (51
   of 52 neighbours judged)"), never "no zone has work" beside a mode that says it has.

## One name a law

The operator, 2026-12-06 17:10 and 17:22, and 2026-12-07 09:55: "where is my new Cx ffff~ffffffff~ffff hex/hash
string/name instead? the url/link can then be hash bashed and doesnt even encode the C-class". A law's name is its
class number and its hash: `C4 5e86~3e2f1a0b~7c6d`, the id's first 4, middle 8 and last 4 characters; `C?` where the
dex has not classed it. **One place makes and reads a name** (`operations/law_code.py`, gsd-law-code-2: `short`,
`name`, `named`, `names_law`, beside the study codes it already made). **The class number** is the dex's numbering
of a law's eight settled words (`classes/reader.settled_words`), in the order the classes were first found, kept in
the names registry beside the zones' numbers (`operations/names.py`: `NUMBERED`, `class_number`, `numbered_laws`; the
zones' merge made general as `numbered_beside` for both); each law's number is noted whenever the dex is written or
grouped (`note_law_numbers`) and served at `/api/names` with the study codes the focus writes in its sentences and the
law each stands for (`law_code.codes_in`). **One function draws it** (`resources/ui/system.js`: `lawName`,
`lawNameTitle`, `renameText`; the names asked once a minute, every drawn name repainted when they come): Now
researching, the Top 100, the explorer and the leader on Home, every law link of the Map, Dex and Top pages, the law
page's heading, identity line, zones, origin and lineage. Every link opens a law by its whole id. A study's code is
the law's history: in each name's mouse-over ("its code in its study"), found by the explorer's search beside the
name itself, kept in the dex's sightings and the committed readings. A name is one unbroken line on every page. **Not
yet**: the folder's own sentences (the focus's words, the mode's why, the events, the decisions' reasons) are still
written with study codes (`focus.label`, 16 calls); the pages draw them as names where the focus knows the code, and
the server's own label is the next step (999).

## Study 189

The operator's order: the blind mapping first, confirmed to run to its end and build a dex of its own; the old dex
imported to test only after. **The design** (`study_189_design.json`): 188's, on four new search seeds drawn at
11:13:47Z, no dex read in at its start. **The criterion** (`study_189_criterion.json`, committed on the design before
any run): P1 to P4 and P6 are 188's, read against 187's census by 188's own code; 188's P5, the probes along a run,
is not predicted again (13.8%, 8.3% and 2.9% at its stall against a bar of 30%, and nothing of 998 moves it); P5 no
law left live with nothing to run in any bundle (188: 6); P7 no queued run waiting on an idle fleet at any bundle's
time (188: 337 queued, none running). **The reader** (`tools/study_189_reading.py`, 188's reader split into its
fetch and its reading so 189's reuses both) run dry on 188's last bundle: P1 to P4 as 188's own reading (P1 49.8% at
zero temperature; P2 93.3% to 99.4% of zero-temperature sizes certified, 187 73.7% to 87.3%; P3 62.7% to 77.0% in
equilibrium, 187 41.4% to 44.4%; P4 81,840 of 81,840 rows), P5 the six laws above, P7 337 queued and 0 running.

## Started once in the sandbox

A folder made fresh on 998 was started with `main.py run --study 189` (two workers, ten minutes, nothing in its
import folder), as a build that changes what the fleet runs must be. The battery passed; the folder recorded itself as
study 189 and made its four blind batches on the design's search seeds, the focus's two campaigns and the standing
controls; nothing was read in, and the fleet stayed in the blind ladder, no zone yet in hand. 199 seeds ran at N=64,
every one of their 1,592 chain rows (as the bundle writes them, `reporting/study_tables.chain_rows`) with its seed's
end, its verdict, the rule (`gsd-certified-3`) and its time: 151 certified (125 completed, 26 frozen), 48 refused (33
at the ceiling, 15 at the mean-degree cap); 7 longer chains bought for refused sizes; no attempt failed; no law left
live whose last buy made no work, and none parked for it. The folder and its schema were removed before the release:
189 starts on the operator's host.

## What moves

The decisions of a law with a refused size above 4,096 (a longer chain or a stop where 996 bought the size again and
made no work), and a law whose buy twice made no work (parked); nothing else of what a law outputs. The frozen sources
re-anchored (`tools/science_freeze.py --write`): `decisions/evidence.py` (the refusal at every size),
`decisions/engine.py` (`made_no_work` a parking rule, the rules revision 998), `decisions/decider.py` (the park),
`decisions/gates.py` (the park an operational gate, 42 streams); a dex 998 writes carries the new science identity (`tests/fixtures/science_freeze.json`, four lines). The committed
readings (`tests/fixtures/committed_readings.json`): two lines added, 189's design and criterion, and the studies
list's line moved with 189's entry; no reading changed.

## The tests

`tests/unit/test_study_188_s_refused_rung_above_the_base_reaches_the_engine.py` (2, 188's numbers, both failing on
997). `test_the_decider_s_findings.py`: the twice-made-no-work buy parks its law, a parked law decided.
`tests/integration/test_study_188_s_fleet_runs_every_queued_run_while_a_zone_leads_postgres.py`: 188 from 10:15:27Z,
a law in focus and its zone with nothing queued, the blind runs claimed; a zone's run waiting with no worker free
takes the newest blind run's slot, and the freed worker takes the zone's run first. The mode and the order tests read
the zone leading (`test_the_fleet_runs_one_mode_at_a_time_and_the_push_its_own_ladder_postgres.py`,
`test_the_fleet_takes_its_work_in_one_order_postgres.py`). `test_a_zone_search_waits_on_nothing_it_can_buy_now.py`:
the page's words and the mode agree on 188's shape. `tests/unit/test_a_law_is_named_by_its_class_and_its_hash.py`:
the name, the class numbers kept as first given, the codes the focus writes. The pages' smoke tests read names
where they read codes, and the law page checks that the names and the folder's codes come in.
`tests/unit/test_study_189_is_188_s_design_blind_on_new_seeds.py`: the design, the criterion on its bytes, P5 and P7
on 188's stall.

## What does not change

No engine and no chain; no schema; a folder with no law in focus and no refused size above 4,096 decides as on 997;
the blind ladder outside a zone runs as before.

## Verification

5018 passed, 41 skipped in 2045.59s (3 lanes at once)
