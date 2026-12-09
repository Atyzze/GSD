# Build 1005: the fleet's order said once and read from its runs, and study 190 designed

**Type: a reading of the fleet added to every bundle, and the next study's design and criterion** (the plan from 1002,
`docs/agent/PLAN_1002.md`; the operator, 2026-12-07 16:57: "if there is dex/class work to be done, then the blind
search simply pauses as its the least efficient method of finding an interesting candidate ... the blind search is
what we resort back to when there is no other work to be done / the user can always queue specific higher N seeds for
existing laws and whenever a manual push is done, it gets the highest priority and the current job is simply paused,
stored and remains resumable ... we can/should measure/track that over time too"). Made on 1004. No engine, no schema,
no rule of the fleet changes: 998's order is said in one place and read from what the fleet ran.

## What changed

**The fleet's order, said once** (`observability/fleet_order.py`, `gsd-fleet-order-1`): a press of the operator's
first (the first free worker takes it; with none free the newest other run gives its slot up within seconds, its seed
saved), the push's first law, class work (the dex read again, the zones searched, the law in focus and its seeds, a
hand-fed law), and the blind draw on every worker the rest leaves free, giving its newest runs back when class work
waits. These are 998's rules (`pressed.makes_room`, `modes`); what 1005 adds is the reading of them.

**Every bundle carries its runs** (`tables/runs.ndjson.gz`, `rows.runs`): each simulation's campaign, law, size, seed,
who asked for it and when, and each attempt's start, end, wall and processor seconds and the class of what stopped it.
From them `fleet_order.reading` says, over the hour before a bundle or any hour (`by_hour`), the core-seconds each part
of the order held, the runs that gave their slot up and to what (`GAVE`), the runs a pause stopped (`STOPPED`), the
most the preemption lost (the wall seconds of the runs given up, each of which saved its seed at the yield), and every
minute with a run queued and none running (`idle_minutes`), the stall of 188 that 998 closed, now read over the hour
rather than at the bundle's instant. 189's reader reports that hour beside its P7, which it reads as 189's criterion
has it (at the bundle's instant): a criterion is not read on another rule than the one committed before its run.

**Study 190 designed** (`study_190_design.json`), its criterion committed at 2026-12-07 23:34:24Z before any start
(`study_190_criterion.json`, P1 to P10), its reader `tools/study_190_reading.py`. 189's design on four new search seeds
on 1005, its chains from seed 6 (none of 188's and 189's 3 to 5), each law classed first (1004), no law of known answer
leading the zones (`focus_plan.search.known_first` empty), and its budgets four times the 95th percentile of the work
188's certified runs needed at each size (999's notes): 100 G at 64, 180 G at 256, 900 G at 1,024, 1.8 T at 4,096,
13 T at 16,384, 65,536 keeping 189's 24 T. The rule was the operator's to choose; this is the default said to them
at 1004, theirs to change before 190's first start. Its predictions keep 189's P1 to P6, read P7 over the hour before
a bundle, and add P8 (no frozen law mapped ring by ring), P9 (no law mapped before its terms are switched off) and P10
(the runs given up hold at most 5% of all runs' wall seconds). Run dry on 189's last bundle (6 s): P1 to P5 as 189's,
P6 no law classed, P8 and P9 name Z1 and Z2 (frozen, mapped ring by ring, no knockout first), P7 and P10 wait on a
bundle with its runs. `graph_scale_dynamics/resources/readings/studies.json` moves (190's entry), and
`tests/fixtures/committed_readings.json` with it and with the two new files.

## The sandbox

Study 190 started on this tree in a folder of its own (`.study_press`, a schema of its own, two workers), after its
criterion was committed: its four blind batches drew and ran at 64 as 189's did. Then three presses
(`push.more_seeds`, two seeds at 64 each):

* with a worker free (23:40:34Z and 23:40:51Z, two blind runs at 64 of about 2 s each running): the pressed seeds
  started 1 to 3 s later, no run given up;
* with both workers on runs of class work: two laws of dex 189 whose chains at 64 fill the graph to the cap
  (`7ecb3213c012`, `848eb3b9c27e`, 29 s a chain on the host) were hand fed into the running folder, and at 23:43:24Z a
  blind run gave its slot up to them (`preempted_fleet_mode`, 15 s into it), class work before the blind draw;
* pressed at 23:45:53Z, both workers 9 s into those runs: within 5 s both gave their slots up (13.7 s and 14.2 s into
  them, `preempted_fleet_mode`), the two pressed seeds ran (68.3 s and 68.2 s), and at 23:47:09Z, as soon as they
  ended, the two given up took their slots again and finished (65.6 s and 69.8 s), ahead of the blind run, which had
  given its slot up a second time at 23:48:28Z and ran on at 23:52:01Z.

Read by `fleet_order.reading` from the folder's runs over the half hour to 23:52:17Z: a press of the operator's 144
core-seconds (10%), class work 862 (57%), the blind draw 503 (33%); four runs gave their slots up (two of class work,
two of the blind draw), 55.4 s of wall time, 3.7%; no minute with a run queued and none running. **What a yield
loses**: the two runs given up 14 s into a 68 s run took 66 s and 70 s when taken up again, as long as a run never
given up, so the 14 s before each yield were lost whole (the state a run saves when it yields is its last
chunk's, and these runs had not ended a chunk by 14 s). The wall time of the runs given up is then what preemption
costs here, not only its ceiling; a run given up twice (the blind one) lost both times.

## The tests

`tests/unit/test_the_fleet_s_order_is_said_once_and_read_from_its_runs.py`: each run a part of the order, a press
first whatever its campaign; the hour before a bundle, who held it, what gave its slot up, the most it lost and the
minutes it idled; a run that gave its slot up waiting on a press, never on an idle fleet.
`tests/unit/test_study_190_is_189_s_design_classed_first.py`: 190 is 189's design on new seeds with its budgets and
no law of known answer leading; its criterion committed on its design; its reader's P7 to P10.
`tests/integration/test_the_study_s_state_is_rows_beside_its_steering_postgres.py`: the bundle's tables hold the runs.
The tests that name the newest studies take 190.

## Verification

5056 passed, 41 skipped in 1963.59s (3 lanes at once)
