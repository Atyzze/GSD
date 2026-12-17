# Build 1088: study 194 started in the sandbox; a design that draws no law blind now draws none

**Type: what a study's start does when its design draws no law blind (the blind campaign paused at its start), found
by starting 194 in the sandbox, and the push's step when owed seeds queue nothing; it changes what 193 runs and is
applied with a restart** (`docs/agent/PLAN_1081.md`, row 1088; the operator,
2026-12-15 13:41: "agree with all recommendations, start building all the way up to 1090"). Made on 1087.

## Started once in the sandbox

194's design was started here (`main.py run --study 194`, two workers, a schema of its own, dex 193 of 2026-12-15
09:20Z in its import folder; `docs/agent/ENVIRONMENT.md`, section 9).

- **First start, on 1087: it drew laws blind.** A law budget of 0 is no budget at all to the proposer
  (`study.set_law_budget` takes at least one law, and none set means a campaign proposes for as long as it runs), so
  within ten minutes the blind campaign held 80 laws, 48 of them running at N=64. **Mended**: a design whose law
  budget is 0 starts its blind campaign paused (`study_design.start`, `NO_DRAW`), extend-only with no worker, its
  pause recorded with why.
- **Second start, on the mended tree, 35 minutes**: the blind campaign held no job. Dex 193 was read in (710 laws, 351
  carried as recorded, 141 zones each read again here on one reading, 500 owed), the 35 design pushes put on the push
  list to 262,144, and the fleet in push mode on the first of them. The first two ended at 1,024, their N=4,096
  refused (not at rest on 5 of 6 seeds, the longer chain not at rest either): the push's own rule, as in 193. The heal
  step (1082) found 71 central laws in the dex the folder wrote, asked for 36 replays and put 84 laws on the push list
  for their own seeds; nothing could not be made. No part of the step failed.
- **Not reached in 35 minutes on two cores**: a zone's search, so the knob that maps no edge (1086) did not act here;
  the class pushes to 65,536; the healing ten times longer. The host reaches them in its first hours.

## What changed

- `graph_scale_dynamics/operations/study_design.py`: a blind campaign whose design's law budget is 0 is paused at its
  start (`campaign_control.pause`, the reason `NO_DRAW`).
- **The push never stands idle on seeds it could not queue** (`operations/push_ladder.py`, `NOT_QUEUED`; the operator,
  2026-12-15 17:59, with the Dex page of 193 on 1081: "system seems idle, thinks theres no work to be done, despite
  dex its heal meter not being full"): where a size's owed seeds queue nothing, the law's step fails with the seeds,
  the size and the campaign named, the page says so, and after three tries the law is let go (1081's guard) and the
  next law leads. On 1081 such a step said the law was going and bought nothing, every step. The heal meter's own
  stall on 1081 (49 of 79, "83 waiting for their run") is 1082's: the heal step asked no central law for its own
  seeds; 1082 puts them on the push list.

## What it does not do, and why

- No bundle of the sandbox start is read by `tools/study_194_reading.py`: two cores in 35 minutes read no law at the
  sizes its bars count; its dry run on 193 (1086) is what the reader was checked on.

## Outputs of a law

None move.

## The tests

- `tests/integration/test_a_size_short_of_the_design_s_six_is_filled_and_a_failing_push_holds_no_other_law_postgres.py`:
  owed seeds that cannot be queued are named, the law let go after three tries, nothing bought meanwhile.
- `tests/integration/test_study_194_starts_with_its_blind_campaign_paused_and_its_design_s_pushes_postgres.py`
  (new): 194's blind campaign starts paused with no law budget and the pause says why; its other campaigns do not;
  193's design still draws.

## What the operator does

Nothing yet: 194 starts on the host at the operator's go, once 193 has run its push list and heal step, with dex 193
in its import folder: `uv run python main.py run --allow-host <host> --study 194` in a new folder.

## Verification

5542 passed, 41 skipped in 2124.68s (3 lanes at once); the capacity lane, alone after it: 6 passed in 184.21s (0:03:04)
