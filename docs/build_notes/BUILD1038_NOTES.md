# Build 1038: a class's campaigns rest

**Type: what the fleet runs, at the operator's word of 2026-12-10 15:24** ("yes continue", to closing a class's
campaigns once its work is over and waking them when the class is taken up again; 14:18: "right 1 campaign for each
class ...too many classes, that should reaaaly be consolidated"). Made on 1037. No engine, no schema, no frozen
source, no decision changes; no output of a law moves: a campaign at rest holds every law and run it held, and runs
again as before when work is put into it. Started once in the sandbox (below), its PostgreSQL test first.

## Why

On the host's System page (14:05) study 192 had 366 active campaigns: since 1014 and 1022 each class takes up to four
of its own (neighbours N, seeds S, the zone search's edges E and their verification V), and they stay active for good,
being continuous. The controller makes an engine pass of every active campaign every pass (its heartbeat was 102 s old
at 95% of a core, `SCHEDULER_SNAPSHOT_LAG`), the proposer reads them, the claims join them, the dashboard read them
all. Most hold only decided laws and nothing queued.

## What changed

- **A class out of focus rests** (`services/controller/main.py`, `_completion`; `class_rest.may_rest`): at the end of each
  controller pass a class's own campaign, its class not in focus and the campaign not one the focus runs now, is
  completed once every law of it is decided and nothing of it is queued or leased (the rule bounded campaigns already
  completed by, `campaign_complete`; an empty one too). The shared campaigns, the blind draw, the push and the class in
  focus never rest. The campaign's event says why (`class_rest.AT_REST`).
- **Work wakes it** (`wake_completed`): a job queued into a completed campaign, or a law put into one, sets it active
  again at once, as the focus's own inserts and the zone search's buys already did for theirs; so a press on a law of
  a class at rest runs. **And a pass wakes what any other road left** (`class_rest.wake_owed`): a class's campaign at rest
  with a run or an analysis queued or leased, or a law not decided, is set active at the next pass (one query for all).
- **Its own module** (`operations/class_rest.py`): `focus.py` stands at its size limit (100 KB,
  `tests/unit/test_size_ratchet.py`), so what rests and wakes a class is a module beside it, which reads the focus's
  state by `focus.load` as the controller does.
- **The study bundle still reports a class at rest** (`quiet_report.reportable` adds `class_rest.resting`); the dashboard
  still counts it (an idle campaign, refreshed every 10 minutes since 1037).

## The sandbox

Study 192 from empty on this tree, in a schema of its own, two workers, seven minutes (`main.py run --study 192
--workers 2 --wall 420`): 6 campaigns made, 96 runs done, the controller's pass (the rest and the wake among it) at
every tick with no error, the fleet torn down at its wall and the run ended 0. No class is taken by the focus in
seven minutes, so the rest and the wake themselves are held by the PostgreSQL test below, which drives the
controller's own `_completion` and the repository's inserts.

## The tests

- `tests/integration/test_a_class_s_campaigns_rest_and_wake_postgres.py`: of a study with a blind batch, the shared
  campaigns, a class in focus and one out of it, only the class out of focus rests, its event saying so, and it stays
  in the study bundle's campaigns; a class with a law undecided or a run queued does not; a run pressed into a class at
  rest wakes it and is claimed, and a law put into one wakes it; a law made undecided again by another road is woken
  at the next pass; an empty campaign completes only as a class at rest.
- `tests/unit/test_which_class_campaigns_may_rest.py`: only a class out of focus may rest; the shared campaigns
  never, nor a campaign the focus runs now; with no focus held, none.

## Verification

5245 passed, 41 skipped in 1623.52s (3 lanes at once)
