# Build 1077: a size waits for its smaller sizes; a run reads its floor at its start; R1 says why

**Type: what the fleet runs (the claim of a job and the run's loop, `scaleflow/one_shot.py`, a frozen tree, explained
here and re-anchored), the bundle's chains table and 193's reader; it changes what 193 runs and is applied with a
restart** (the operator, 2026-12-13 13:44: "Agree with the recommendation", and 13:57 on the order of sizes: "I think
it's fair to let our algo depend on the lower rungs being filled, required even"). Made on 1076.

## Why: R1 traced

193's first bundle (1076's notes): 463 of 10,491 sizes of a law and start from 1,024 ran a chain fewer moves a node
than a smaller size of it. Its 1,333 chains under the floor are four ways around one check, the floor read where a run
ends: 868 never passed their certificate and ended at their ceiling, where the floor is not asked; 287 passed before
the longer run of the smaller size was made, by another campaign; 112 passed in the push's ladder, which queues every
size of a law at once, before its smaller sizes had ended; 66 passed after the longer run had ended, 65 of them in
the same campaign.

## What changed

- **A size is taken only once its smaller sizes in its campaign have ended** (`db/repo_jobs.py`,
  `SMALLER_SIZES_ENDED`, a clause of every claim): a job whose design arms the floor from N waits while a job of the
  same law, kind and campaign at a size from N up to its own is queued or running. A size below the floor's start
  holds nothing back, nor does another campaign, nor a design that arms no floor.
- **A run reads its floor before its first chunk** (`one_shot.run_one_shot`): the floor known when it starts stands
  though a later read fails; where it passes, its ceiling rises to the floor whenever the floor is read. A run that
  never passes still ends at its own ceiling (the 868): the dex refuses an uncertified chain, and running them on to
  their floor would have cost about 5% of the first bundle's engine hours.
- **The bundle keeps the floor each run read** (`reporting/study_tables.py`, the chains table's `floor`,
  `under_its_floor`, `floor_asked` and `floor_waited`, from the run's terminal record), so a chain under its floor
  is explained from the bundle, not by tracing.
- **R1 says why** (`tools/study_193_reading.py`, `gsd-study-193-reading-4`; its verdict as committed): each chain
  under its floor is counted as never passed, passed before the longer run in another campaign, passed before it in
  its own, or the floor's own miss. On 193's first bundle: 868, 287, 112 and 66, as traced by hand at 1076.

## What it does not do, and why

- **The order across campaigns**: a fleet mode takes jobs from its own campaigns only (`worker.main`, `modes.here`),
  so a push size held back by a 1,024 queued in the dex's campaign would wait for a mode that may not come. Across
  campaigns a run reads its floor at its start and doubles while a smaller size of its law runs anywhere, as before.
  A smaller size run longer later, by another campaign (the 287), is not prevented by any order: it did not exist
  when the larger ran.
- **R4 and 192's close** are dropped (the operator, 13:44: "I Rather stop being dragged down by old data"): 193 reads
  everything it needs of 192 from its final dex; R4 stays unread by that choice.

## The operator's rule for gates

The operator, 2026-12-13 13:44: a gate must save about 25% of the compute or more, or the complexity it adds is not
worth it. The twin key saves 4% on 193's blind laws and is not carried into 194. Where 193's first bundle spent its
119 engine hours: the zone edges 40% (24% at 16,384), the blind draw 21%, the push 20%, the dex's laws and zones read
again 17%, central laws and other 3%; of 105 edges read again at 16,384, 36 held where 4,096 put them and 69 moved.

## Started once in the sandbox

193's design was started here on 1077 (schema `st1077`, two workers, 30 minutes) with dex 192 in its import folder:
603 jobs arming the floor from 1,024 and 38 runs recorded, the fleet in push mode for most of it (the design pushes
S192-C3-G8794 to 65,536 at its start). No job ran while a smaller size of its law was queued or running in its
campaign, and none ended before one; of 104 chains from 1,024 with a smaller size of their law and start, none ran
fewer moves a node than the most a smaller size had run. At two of three looks one worker stood idle in push mode
while the dex's zones waited at 64, a size the order does not touch: the push mode's rule, not looked into here. The
folder and the schema were removed.

## Outputs of a law

The science freeze is re-anchored for `graph_scale_dynamics/scaleflow/one_shot.py` alone (`tools/science_freeze.py
--write`): its run reads its floor before its first chunk, and raises its ceiling to the floor whenever a pass reads it.
None move: `tools/outputs_of_a_law.py --against` 1076's record, written on 1076's tree with the same calibration table,
names 0 outputs changed (a design arms the floor, and the record's does not).

## The tests

- `tests/integration/test_a_size_is_taken_only_once_its_smaller_sizes_in_its_campaign_have_ended_postgres.py`: the
  deepest size waits while a smaller size of its law is queued or running in its campaign, and is taken once every one
  has ended; a 256 holds back no 1,024, another campaign holds back nothing, and a campaign that arms no floor takes
  its sizes as before.
- `tests/unit/test_a_size_runs_no_shorter_than_a_smaller_size_of_its_law.py`: a floor read before the first chunk
  stands though every later read fails.
- `tests/unit/test_each_chain_under_its_floor_is_told_why_and_the_bundle_keeps_the_floor_it_read.py`: R1 counted
  as committed with each chain's reason; the chains table's floor fields.

## What the operator does

Merge, then apply 1074 to 1077 to 193's folder in one restart: from then a size of a law waits for its smaller sizes
in its campaign, and every run reads its floor at its start. R1 on the next bundle says whether the 112 and the 66 are
gone; the 868 stay by choice and the 287 by design.

## Verification

5495 passed, 41 skipped in 1954.60s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.21s (0:03:03)
