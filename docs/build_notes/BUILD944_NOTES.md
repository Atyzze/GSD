# Build 944: the push keeps what ran, a press runs first, the law page's controls; the handover

**Type: the fleet and the pages, on the operator's word** of 2026-12-03 13:26, 13:32, 13:47 and 14:21. No frozen
source changes (`tools/science_freeze.py`: 78 sources, 0 drifted), so no outputs check: what runs changes, not what a
run reads. The last build of its context; 945, the overhaul's design, is the next one's (`docs/agent/NEXT_BUILD.md`).

## Why

"When I click push to, it doesnt just push to that, it also redoes every single seed from scratch": a push ran its
law's whole ladder again in part P, the same seeds as before, so the same chains. The table showed the push's runs and
the plots the law's own, hence 13:32's "which is lying?" (two of the push's seeds at 65,536 paused, nothing ticking).
"+3 seeds" queued in the law's own campaign, which ran only when its kind of work ran, and never where the law had
ended there.

## What changed

- **A push counts what its law ran** (`operations/kept_runs.py`; `push_ladder.rungs`, `trim`, `_queue`, `_step_law`):
  a seed of the law done in another campaign with the same job spec (law, engine, seed, start multiplier, run policy,
  budget) counts toward the rung's three; a rung short gets only the seeds it lacks, numbered past them; a queued
  seed it already ran is let go, never one the operator pressed for.
- **A press runs first** (`scheduling/pressed.py`): its seeds go to the push's campaign when it runs the same chains
  (`push.press_campaign`); any worker takes them first, in any mode, and they never yield to it; with no worker free,
  the newest run beside them gives its slot up, saved; the push's first law only on the operator's word.
- **Asked first**: a push that would pause another law's seeds (`push.pauses`, `confirmed`), and a press when every
  worker runs the push (`blocked_by_the_push`, `do: let_press_pause`): a box, "see that work" or "pause it".
- **The plots join the same chains** from every campaign, each seed once (`law_elsewhere.measurements`).
- **The law page**: the class one line in the identity card, its long words on its name; the controls a folding panel
  of their own (N, time, growth, memory, growth, seeds read, queued and paused, progress, one button); a bar only for
  a seed evolving or probed now, at most three, each with a ticking clock; each start's dimension and mean degree,
  the random start its own draw, by dimension; the picture beside the repro buttons, copied and saved at once; gone:
  the header's push toggle and hash, the "what this law is" fold, "no GG region yet", the line under the tabs and the
  paragraph on how a push climbs.
- **The handover**: `docs/agent/NEXT_BUILD.md` the brief for 945 in the operator's words; `docs/agent/INVENTORY.md`
  every primitive and name at 944 and where it lives; HANDOFF, WHERE_WE_ARE and HISTORY at 944.

## Tests

`tests/integration/test_a_push_keeps_the_seeds_a_law_already_ran_postgres.py`,
`tests/integration/test_a_press_runs_first_and_makes_room_within_seconds_postgres.py`;
`tests/unit/test_the_law_page_reads_every_campaign_of_its_law.py` (joined, and other chains kept apart);
`tests/ui/candidate_smoke.js` (the controls, the clocks, the legend, the header). Changed to what is now true: the
zone search's press, the start order, two stubs.

## For the operator

- Restart 185 on 944; a push under way goes on, its queued seeds its law already ran let go at its next step.

## Verification

4596 passed, 41 skipped in 1901.55s (3 lanes at once)
