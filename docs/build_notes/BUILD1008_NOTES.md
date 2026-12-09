# Build 1008: Home without Which laws or the start table, the fleet's hour under Now researching, no dropdown closed by the tick

**Type: the pages, at the operator's word of 2026-12-08 09:46 to 09:52** ("the 'which laws' control panel can now be
removed"; the start table "isnt what I wanted, get rid of that entire table", its dropdown "disappears within 0-4s after
opening ... noticed this on mobile being an issue too"; the fleet's last hour "is useful but we want it displayed
horizontally under the researching now box"; and "you may start with building straight away"). Made on 1007. No
engine, no schema, no frozen source and no rule of the fleet changes; no output of a law moves.

## What changed

- **Which laws is gone.** Home stays the blind map: in the study's view the landscape, its counts, the Top 100 and the
  fleet ladder's candidates read the blind campaigns alone (`blindScope`), and a law the dex has classed stays out of
  the Top 100. A campaign chosen on the Campaigns page reads that campaign alone. The filter's state and its eleven
  controls, the Top 100's filtered ranks, the panel's measured height (`--gsd-filter-h`) and the selection line's words
  (`GSD_SELECTION.chosen`) went with it.
- **The start table is gone**: Home's panel, its measure chooser, its start and cell picks, `GET /api/starts` and the
  folder's grouped reading behind it (`start_table.reading`, `CELLS`, `MEMORY`). `tools/start_table.py` still reads a
  bundle start by start (`of_bundle`): on 190's bundle of 08:04:07Z a chain's median is 0.54 to 0.64 s at 4,096 for
  every start, 2.4 to 3.4 s at 16,384, and a seed's median memory 432 MiB at 65,536.
- **The fleet's last hour runs across the page under Now researching**: its hour, then the order's four parts side by
  side, a column each, their core-seconds and share as two rows, then what gave its slot up and the idle minutes. On a
  phone the table scrolls in its frame.
- **No dropdown is closed by the tick.** Home redraws every four seconds. The start table was written whole
  (`innerHTML`), so its open dropdown was replaced by a new one at the next redraw, on a desktop and on a phone alike.
  Which laws had its own guard (no redraw while one of its dropdowns had focus); the fleet's hour had none. Since 1008
  every region a redraw writes into is patched in place (`LIVE_HOSTS`, 930's `patchHtml`, which keeps each node whose
  markup did not change, with its focus and value): the fleet's hour joins, and so does the campaign author's form,
  whose parent chooser was redrawn whole when the server's preflight answered.

## The operator's questions, read on 190's bundle of 08:04:07Z

**Three rows of `fa75~c06c1966~0efe`.** One law in three campaigns, and the Explorer lists a row per campaign.
Batch 4 drew it (`S190-C4-G859`) and ran it from 64 to 16,384 on seeds 6 to 8; at 07:09:39Z its chain from empty
read d 1.573 at 4,096, a lucky hit, so the push took it (campaign 8, `G1`) and the scouts (campaign 7, `G26`). The
Explorer is to be retired (the operator, 09:52), so its rows stay; two faults under them go to 1009:

- **Seeds run twice.** The push ran 16,384 on seeds 6 to 8 that batch 4 had queued 4 s before: it counts only the
  seeds finished elsewhere (`kept_runs.elsewhere`). The scouts ran seed 6 again from 64 to 16,384. Eight runs, the same
  chains to the bit, 159 s of wall time here; more at larger N.
- **A stale "running".** Every run of the law ended by 07:37:10Z, yet both rows say running (`EXTENDING`): the push
  ended at 07:10:44Z without ending its candidates' state.

**Seeds over their budget.** No first run goes over (0 of 11,151 runs). 124 later runs do: the longer chain of a
refused size (991), the same seed continued to x256, at most 5.3 times the size's budget at N=64, 4.6 at 256, 7.5 at
1,024 and 3.8 at 4,096; none at 16,384 or 65,536. The host's ladder an hour later read 1.12 T at N=64 against its
0.1 T. `engine.longer_chain_needs` prices the longer chain from its seeds' own rate and sets the budget to that price
(`budget_scale = needs / budget`), so the size's budget no longer bounds it, and the ladder's work column sets those
runs against the size's budget without saying so. The operator's rule (2026-12-06 19:48): the budget is the room a
start has; where it runs out the state is kept and the rung says what more it needs. 1009 makes it hold: a seed's
whole work, its longer chain included, within its size's budget, and a seed that needs more stays refused with the
amount. In this bundle 43 runs certified past their budget (34 completed, 9 frozen).

## The plan from 1009

`docs/agent/PLAN_1008.md`, the operator's points of the 8th folded in, written from the reading of the two handovers
of 2026-12-06 against 1007 (the P0's gaps: dex v4, refusals in the exports, the push under C7, T1; the packing
handover's pre-check, replay, general recording and Recorders page). 1009 the budget holds and the push and the scouts
run no seed twice; 1010 refusals in every export; 1011 the certificate audited on a random sample; 1012 a class keeps
its number; 1013 dex v4; 1014 replay and the packing pre-check; 1015 the merge or Top takes the Explorer; 1016 the
handover.

## The tests

- `tests/ui/dashboard_smoke.js`: the hero with no filter panel under it; the fleet's hour across the page, its parts
  side by side in two rows, patched in place; the blind map leaving classed laws and the other groups aside with no
  control on Home to bring them back; the selection's ladder and the Top 100's order without a filter; and no region
  the smoke draws a dropdown into is written whole. The cases of Which laws and the start table are gone with them.
- `tests/ui/live_select_check.js` (`tests/unit/test_a_dropdown_survives_the_page_s_tick.py`): in a browser, a focused
  dropdown keeps its node and focus through a redraw of a patched region, and loses them in a region written whole.
- `tests/ui/hero_check.js`: the landscape holds its plot beside the Top 100 with no filter panel under the row.
- `tests/unit/test_home_is_the_blind_map_read_start_by_start.py`: Home asks for the fleet's hour and no start table;
  `tests/integration/test_the_start_table_and_the_fleet_s_hour_read_postgres.py`: a folder's chain rows grouped by the
  bundle's reading.

## Verification

838 passed in 895.25s (fast lane, 152 test files)
