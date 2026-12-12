# Build 1049: the push climbs again, and the four faults of the 11th

**Type: a fix to what the fleet runs, for study 192's live folder** (`docs/agent/PLAN_1049.md`, its 1049; the
operator's screenshots and bundle of 2026-12-11 10:28 and their answer of 11:26, "all as advised"). Made on 1048. No
engine, no schema, no frozen source, no decision rule and no output of a law moves. What moves on the host: the push.

## What changed

- **The push reads the size it ran itself** (`operations/push_ladder.py`, `db/decision_store.py`). Since 1009 it buys a
  size only above one read where its seeds ran, and it read its own size from its own campaign's evidence. That
  evidence gives a law's sizes only once the campaign's base block is in it, and the push never runs the base: it
  counts the seeds its law ran in the blind campaign that found it (`kept_runs.elsewhere`). So at its first own size
  it read "unread" on every pass and waited for good. On 192's bundle of 09:22:44Z the push campaign had run 9 seeds
  in 11 hours, and 46 of the 49 laws on the push list had never started. Now the push campaign's store borrows a
  law's base sizes, summaries and measurements from the campaign holding most of the kept seeds at each size
  (`DecisionStore.borrow`, `push_ladder.holders`), for the push's reading and for its longer chain at a refused size.
  A store that borrows nothing reads as before.
- **A push says why it waits** (`push_ladder.WAITS`, `waits_of`): its seeds under way, a size not read yet where its
  seeds ran (with the campaign), or a size above the side laws' reach. The law's page shows it on its push line, the
  Dex page in the push list's "where it stands", and the bundle carries it in the focus.
- **A press stamps its own time** (`push.PRESSED`, `since_of`): "by the operator, since" was the time the law first
  joined the list (05:07Z, a scout's entry), not the press (07:26Z and 09:08Z).
- **Every page shows a record's time in the browser's zone** through the header clock's helper (`clockLocal`): the
  Dex page's six places, the law page's `clockOf` and the core-hours bar's mouse-over printed UTC as text.
- **The fleet's last hour left Home**: its panel, script, style, route (`/api/fleet-order`) and Home's tests. Its
  reading stays in the bundle (`observability/fleet_order.py`).
- **A bundle holds the focus while it is made** (`quiet_report.holds_the_study`, `services/controller/main.py`): from
  the first pause to the bundle written the controller takes no step of the focus, the study map, the scouts, the
  automatic extension or a class's wake. At 09:21:41Z the focus had opened campaigns 26 to 28 two seconds into the
  request and ended 23 and 24, so the bundle said "3 missing" and "could not resume 23, 24". The push runs beside a
  bundle as before. A campaign that ended while paused is said so (`ended_while_paused`), not as a resume failure.
- **The density prediction committed before the laws it reads** (decision 2):
  `graph_scale_dynamics/resources/readings/study_192_density_criterion.json` (D1, D2) and `tools/density_reading.py`,
  run dry on the bundle of 09:22:44Z: 808 of 841 finite-temperature laws rise (96%), 56 of 571 zero-temperature (10%).

**Not in 1049, moved to 1053**: the score board reaching the sizes a push ran. The board is kept by the engine pass,
which the controller skips for the push campaign; a law page's title and the dex's claim still stop at the blind
campaign's last size.

## On the host

Apply, restart. Within a minute the push queues three seeds of S192-C3-G8794 at N=1,048,576 in campaign 8 (about
6.4 GiB each in btop, about 1.9 hours); the side law beside it reads its 65,536 and ends at its ceiling, and the next
side law starts. The law page's push line says "since" the press and, while it waits, why.

## The tests

- `tests/integration/test_the_push_reads_its_own_size_where_its_base_ran_elsewhere_postgres.py`: the base block run
  in a blind campaign, the push's own size read and climbed (it fails on 1048 with "unread"), a refused own size held,
  and a waiting push saying why on the law's page and the push list.
- `tests/unit/test_the_push_reads_a_size_before_it_climbs.py`: which campaign a kept size is read from.
- `tests/unit/test_a_study_bundle_holds_the_focus_while_it_is_made.py`: held in every active stage, not otherwise;
  the controller's pass with and without a bundle; a campaign ended while paused.
- `tests/contract/test_every_page_shows_a_time_in_the_browser_s_zone.py`; `tests/ui/dashboard_smoke.js` (Home without
  the fleet's hour, times in Europe/Amsterdam); `tests/unit/test_home_is_the_blind_map_read_start_by_start.py`.
- `tests/unit/test_the_density_prediction_is_committed_before_192_s_later_laws_are_read.py`.

## Verification

5301 passed, 41 skipped in 1711.47s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.18s (0:03:03)
