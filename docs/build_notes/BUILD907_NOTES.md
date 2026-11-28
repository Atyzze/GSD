# Build 907: study 179 starts the zone map again from nothing, and a handover

**Type: a study build and a handover, on the operator's word of 2026-11-28 14:52 to 15:35**, made on 906 from study
178's bundle of 2026-11-28 13:46Z. Not for study 178: study 179 starts on it in a new folder. No score, kind, gate,
decision or probe reading of any law moves; no frozen source, no file under `scaleflow/`, the engines or the schema.

## What the operator asked

"start a new clean study from fresh where we again import the dex that now contains a few zones and all the specific
candidates that didnt find their own group/zone yet and verifies all existing/defined zones starting at the base"
(14:58); "I rather not write extra code to support legacy structures, I rather upgrade it all under the new paradigm
and do it all over from fresh than letting state rot creep in anywhere" (15:01); "nothing is assumed, everything is
re-computed and verified [...] all the zones should be auto-reverified from scratch, as efficiently as possible, test
its known boundaries throughly and push its central law to 1M, dont wait for it to finish, continue exploring the next
zone" (15:35); "reduce the starting 10 campaigns for random seeds to 4" (14:52); and "let that also be the handover
build combined, we fold in the unaddressed items from this conversation, and hand it over to the next agent".

## What 178 showed (bundle of 13:46Z, on 904 since about 12:45Z)

| zone | centre | mapped (UTC) | kind | edges held at 16,384 |
| --- | --- | --- | --- | --- |
| Z1 | S178-C15-G2302 (44 laws) | 11-28 08:19 | frozen | 3 of 3 |
| Z2 | S178-C12-G67 (P1) | 11:43 | still | 1 of 10, under 903's rule: its box is seed noise |
| Z3 | S178-C15-G2401 | 12:09 | frozen | 1 of 1 |
| Z4 | S178-C15-G1225 | 12:30 | frozen | 4 of 4 |
| Z5 | S178-C15-G2032 | 13:04 | frozen | 4 of 4 |
| Z6 | S178-C15-G1168 | 13:43 | frozen | 3 of 4 |

Z7 (S178-C15-G2125) began at 13:43Z; G2320's family failed as a zone (its kinds apart) and G1's was skipped. Since
P1 a zone takes 20 to 40 minutes, each central law on the push list beside the next zone. The dex 178 writes each
hour carries every zone (`docs/ARCHITECTURE.md`, "Zones one after another"); a study reading it in would, until now,
pass over every law inside them as if 179 had mapped them itself.

## The criterion, set before the change

* A zone a dex brings passes no law over; only a zone the study maps does.
* After P1, the centre of each zone a dex brings is searched again, if the dex check confirmed it: each line reads its
  recorded extent, then its recorded edge; as recorded, the line is done in two reads; moved in, it is halved from
  there; moved out, it steps on; a centre denied is passed by.
* Study 179's design: four blind batches of 2,500 on four new search seeds, 178's rules otherwise; its criterion
  written on its design's hash before its first start; it starts with nothing seeded.
* No code carries an old search or an old zone forward: 904's `again` and 905's `ended_again` are removed.
* Every term switched off is read before any line steps; a line whose term off reads alike is never stepped.

## What changed

1. **A zone read in is a question** (`operations/zone_search.py`: `zones` leaves out the zones of regions a dex
   brought, `imported` lists them, `prior_of` their recorded lines, `begin` gives each line its prior, `next_at` and
   `_take_prior` read it; `operations/dex_check.py`: `imported_first` after `known_first`, P1's own recorded zone its
   prior too). A search and its zone keep what they were read from (`imported`); the Map page says "searched again
   from study 178's Z1".
2. **Zero first** (the operator, 16:08: "first try 0? see if it makes ANY difference at all, if no, discard it"):
   every term switched off, and at zero temperature the move mix and locality, is judged before any line steps; a
   line whose term off reads alike is marked inessential, never stepped, open in the box; the zone keeps its `core`
   and its `inessential` terms (`zone_search.essential`, `off_key`, `_dynamics_off`). On 178's G124 (the screenshot of
   16:08) its three terms off each read other: all three are its core, and its ten lines step as before.
3. **Nothing carried forward**: `again` (904) and `ended_again` (905) and their pages' marks (a step judged under an
   earlier rule, lines set aside, a zone judged again) are removed.
4. **Study 179** (`resources/readings/study_179_design.json`, `study_179_criterion.json`, `studies.json`): four blind
   batches, a dex read in and verified first, its zones searched again; how to start it: `docs/OPERATIONS.md`,
   "Starting study 179".
5. **The handover**: `docs/agent/HANDOFF.md` (where the work stands, how the operator works with builds),
   `docs/ROADMAP.md` ("Next, in order": 179 read; 908 the zone gate for the blind draw, a campaign per zone, every law
   tagged; 909 classes and overlap; 910 the atlas, the law page in pages without flicker, a law to the clipboard as
   an image; then the project's own map), `docs/agent/ZONE_MAP.md` (items 11 and 12), `docs/HISTORY.md` (the
   operator's words of 14:52 to 15:35), `docs/agent/NEXT_BUILD.md` (908).

## What it does not do

* **The zone gate for the blind draw, a campaign per zone, the tags**: 908.
* **Re-open 178's zones in 178**: the operator chose a fresh study instead (15:01).

## For the operator

* Merge #44 to #49 in order. Stop 178 and start 179 in a new folder with 178's newest dex in its `import/`
  (`docs/OPERATIONS.md`, "Starting study 179"); or apply 906 to 178 meanwhile.

## Acceptance, line by line

| the acceptance | the test |
| --- | --- |
| a recorded edge that holds read in two steps; one that moved stepped and halved from there; an imported zone passes no law over; its centre chosen once verified, a denied one passed by | `tests/unit/test_the_zone_search_judges_its_centre_where_its_steps_are.py` |
| the zones a dex carries say which laws they hold; a study reading them in passes none over until it maps each again | `tests/integration/test_the_zones_are_searched_one_after_another_and_carried_in_the_dex_postgres.py` |
| each term switched off before any line; a term that changes nothing never stepped, open in the box; at rest the chain's moves checked, not switched off | `tests/unit/test_the_zone_search_judges_its_centre_where_its_steps_are.py` |
| 179's design: four blind batches, new seeds, a dex first; its criterion on its design's hash | `tests/unit/test_study_179_starts_the_zone_map_again_from_nothing.py` |
| 179 starts four blind batches and its focus with nothing seeded | `tests/integration/test_study_179_starts_with_four_blind_batches_postgres.py` |
| the Map page: a zone searched again says from where | `tests/ui/dashboard_smoke.js` |
| the full lane green | the Verification below |

## Verification

4310 passed, 41 skipped in 1203.41s (3 lanes at once)
