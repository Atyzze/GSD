# Build 1075: the Dex page opens on one strip of steps

**Type: a page and the answer it reads; the phases named as steps, their stored keys kept; no engine, no frozen
source, no score, no decision, nothing 193 runs or records** (the operator, 2026-12-12 10:24, word 5: "The Dex page as
a visual story, less text: one strip across the top"; `docs/agent/PLAN_1074.md`, its row 1075). Made on 1074.

## What changed

- **The strip** (`operations/dex_strip.py`, `gsd-dex-strip-1`; `/api/focus`'s `strip`; `map.js`'s `stripPanel` into
  `mapStrip`, above the ten boxes): import, re-run, classify, bounds, push, then a step for each register entry of
  central laws (heal), then dex written, read from `measurement_register.steps`, so a second requirement is a step with
  no page edit. Each step: done of its total and a bar, the first not done lit, its explanation on its mouse-over;
  under the strip one line for each step at work. The five phases' table waits folded in "Syncing to the dex"
  (`dexPhasesFold`), kept open across a poll (`docs/agent/DEX_PAGE.md`, "The strip across the top").
- **The phases named as the steps** (`dex_groups.PHASES`): import, re-run, classify, bounds, push. Their keys stay
  (`read`, `verify`, `class`, `zone`, `push`), as do the dex's; zones and classes as things keep their names. The
  classify step's mouse-over no longer says "on one seed": since 1071 it reads the seeds the design asks.
- **What the heal step counts** (`central_work.held_laws`): each central work tick records, per requirement, the
  central laws that owe nothing; the strip's heal step is that of all central laws.
- **1070's leftovers**: the import box's mouse-over and `study_seed.release`'s refusal no longer speak of ticks; the
  Operations page says the page has no merge since 1070.

## What it does not do, and why

- **`/api/focus` made small** (the plan's 1075, under 210 kB of its 2.1 MB): its done-when is a measurement on a real
  focus, and none is in hand here; it moves to 1076, measured on 193's first bundle's `focus.json`.
- **The merge action removed** (the plan's decision 5): it is not only the action. `focus_route.merge_dexes`, the
  writer's `--merge`, and `dex_press`'s claim and liveness serve it alone, and three tests drive them; removed together
  at the clean, where `docs/roadmap/cleaning/the_cleaning_road.md` already lists the press's claim.

## The tests

- `tests/unit/test_the_dex_page_s_strip_is_drawn_from_the_register_and_the_sync.py`: the steps in the register's
  order with each phase's numbers; a second requirement of central laws a step with no page edit; a strip before any
  read-in says not begun; the phases named as the steps, their keys kept; the central work's count of laws held.
- `tests/ui/dashboard_smoke.js`, the check named 1075: the strip drawn from rows, its steps in order, the step at work
  lit with what runs now, the heal step's line, the phases folded under it and kept open across a poll, a strip with
  every step done, and one that could not be read.

## What the operator does

Apply 1074 and 1075 together to 193's folder in one restart, after its first bundle is made: the Dex page then opens
on the strip. Nothing 193 runs changes.

## Verification

5475 passed, 41 skipped in 1460.44s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.48s (0:03:03)
