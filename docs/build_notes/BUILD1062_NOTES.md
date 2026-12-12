# Build 1062: the fleet serves every queue, and the operator confirms a roadmap before it begins

**Type: one change to what the fleet runs, and a standing decision recorded** (`docs/agent/PLAN_1061.md`, its row
1062; the operator, 2026-12-12 02:58: "keep going until you reach the handover built i guess, thought I would have
wanted confirmation of the proposed road map before beginning, for in the future round"). Made on 1061. No engine,
no schema, no frozen source, no score and no decision of the decision engine changes; no output of a law moves. What
the fleet runs changes in one place, below, checked first with its PostgreSQL tests.

## What changed

- **A zone campaign with a run left queued is in the fleet's mode** (`operations/modes.py`, `compute` and
  `waiting_in`): with no zone at work, the mode listed only the push's and the blind campaigns, and a run queued in a
  zone campaign (a class's own base block, a zone's edges bought to be read again) was served by no worker. Now every
  zone campaign with a simulation or a probe reading queued or under way is in the mode's campaigns, before the blind
  ladder, its runs in the zone's tier as they were; it leaves the list once nothing waits there. The mode's own words
  say so ("the runs left queued in 4 zone campaigns are served before the blind ladder"). A zone campaign is not put
  in `first` (what the analyzer reads first and what makes a blind run give its slot) unless a zone is at work.
- **The 1061 guard keeps its use** (`kept_runs.served`): a twin queued in a campaign the mode leaves out (a closed
  one) is still no seed of the push in flight; its test now rests on a closed campaign.
- **The operator's standing decision** (`docs/HISTORY.md`; `docs/agent/WORKING_WITH_THE_OPERATOR.md`, "How they
  decide"): a new roadmap is put to the operator and confirmed before its first build begins. This roadmap,
  `docs/agent/PLAN_1061.md`, went on at their word of 02:58, to the handover.

## What it does on the host

On 192's folder as the bundle of 23:40Z left it: the 94 runs queued in campaigns 5, 7, 22, 25, 41, 43 and 46 are
served before the blind ladder at the mode's next reading, about 84 seeds at 16,384 and 6 at 64 (the two laws of 1061's
push, whose own seeds the push runs since 1061 and whose twins are then kept or let go by the sweep), and their probes
read; then the campaigns of the classes at rest complete as `class_rest` says.

## Found, not mended here: the slot thrash

The bundle's runs table (`tables/runs.ndjson.gz`, `error_class`) holds **42,326 attempts stopped as
`preempted_fleet_mode`, 49.4 wall-hours** (a fifth of the study's 271.9 h of simulations; E6's 49.41 core-hours are
these, counted over the whole study, not its last hour), on 777 jobs: median 8 attempts a job, at most 429, a median
of 2.8 s an attempt, 20,256 of them at 16,384. All in the blind campaigns 1 to 4; 13:00 to 21:00Z, none in the last
hour. 741 of the 777 jobs ended done. The rule that stops them (`scheduling/pressed.makes_room`): when a run waits in
the mode's `first` campaigns and no worker is free, the newest blind run gives its slot; a freed worker that then does
not take the waiting run (the bundle cannot say why: memory admission is the likeliest, while the push held its
reserve) takes another blind run, which gives its slot again within seconds. The cause is measured in the sandbox
before it is mended (`docs/agent/PLAN_1061.md`, row 1065).

## The tests

- `tests/integration/test_the_fleet_runs_one_mode_at_a_time_and_the_push_its_own_ladder_postgres.py`: in the blind
  mode a zone campaign with a run queued is in the mode, before the blind ladder, its run claimed first and never
  stopped by the mode; with nothing queued there it is not listed. It asserted the opposite at 1061 ("a zone's run
  waits for the zone search").
- `tests/integration/test_a_push_keeps_the_seeds_a_law_already_ran_postgres.py`: the left-out campaign is a closed
  one.

## What the operator does

Apply 1062 to 192's folder with 1061 (one restart, the running seeds saved). To watch: the Dex page's Working now and
the mode's words; the zones' edges at 16,384 running; in the next bundle, `preempted_fleet_mode` attempts by hour.

## Verification

5401 passed, 41 skipped in 1719.54s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.59s (0:03:03)
