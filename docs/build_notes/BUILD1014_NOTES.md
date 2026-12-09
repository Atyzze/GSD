# Build 1014: a class runs in campaigns of its own, its law kept where it was found

**Type: the focus, at the operator's words of 2026-12-08 12:29 and 14:11** ("1 campaign per class and a law can thus
only be in 1 campaign at a time"; "keep the law where it was originally found, the class's campaign would indeed create
its own dedicated campaign to explore its first/original law, but we keep the record that it came from the blind draw
campaign 0"). Made on 1013. No engine, no schema, no frozen source, no output of a law moves; the blind draw and its
order are as they were.

## What changed

- **A class gets its own two campaigns when the focus first takes one of its laws** (`focus.class_campaigns`, called by
  `start_next`): the law's neighbourhoods (N) and its seeds (S), each a copy of the focus's own campaign of that kind,
  named `study <S>: C<n>, its first law <label> (group <G>)` and described with the campaign the law was found in,
  where it stays (the blind draw's batch: the record of its origin). A second law of the class runs in the same two.
  A class with no number yet in the register (1013) is held under its first law's label.
- **The state keeps them** under `class_campaigns`: each class's two campaigns, its first law, its origin and when it
  began, and an event. The focus's two campaigns from before 1014 stay as `shared`, where earlier laws' runs end.
- **The classes not in focus wait behind**: `zone_first` sets every queued run of their campaigns behind, in the tier
  of earlier laws' leftovers (998), as it did for earlier laws in the shared campaigns; with no law in focus they are
  released. The first try at 1014 left them in the zone's tier, ahead of the blind draw, and the fleet's test of 998's
  order caught it (`test_the_fleet_runs_one_mode_at_a_time...`: a run queued before the focus began is taken last).
- **Stopping, resuming and leaning the focus take every class's campaigns** (`focus.every_campaign`), and the typical
  run time of the zone reads them all.

## Left for the handover's list

- The zone's edges (E), the depth and the push (D, P) per class; today they stay the focus's own, shared.
- A class keyed by its words rather than its number, so a class numbered after its first law began keeps one key.
- The Explorer naming a law's class campaign beside the campaign it was found in.

## The tests

- `tests/unit/test_a_class_runs_in_its_own_campaigns.py`: a class's first law makes its two campaigns, named and
  described with its origin; a second law of the class makes none; a law with no number is held under its label; the
  focus's campaigns listed whole, the classes not in focus apart; a repository that makes no campaigns leaves the
  focus as it was.
- `tests/integration/test_a_focus_runs_beside_the_blind_draw_postgres.py` on PostgreSQL: the focus's first law runs in
  its class's own campaigns, which name its origin; a law of another class runs in that class's.
- The 53 test files that drive the focus, 284 tests, pass on PostgreSQL, 998's order of the fleet among them.

## Verification

5089 passed, 41 skipped in 1819.57s (3 lanes at once)
