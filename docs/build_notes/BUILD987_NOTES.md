# Build 987: the law's controls by start

**Type: a law's page** (the operator, 2026-12-06 17:39: "add the checkbox as to whether or not to show that data in
the plots below [...] if one of them is off, create a simple confirmation [...] we need/want to start tracking eta
data per start [...] will also show different N-push possible per start"). Made on 986. No frozen source is
touched, the schema is 966's, no output of a law moves, and `tests/fixtures/committed_readings.json` does not move.

## What it changes on a host

- **The boxes are in the chains' key**, beside each start's colour, name and ⟨d⟩: unticked, a start leaves the
  plots and its table. The controls say in one line what is hidden and what a press would run.
- **A press with a start hidden asks first**: "Not every start is shown below. These seeds will run the chain from
  empty and square alone [...]", with the button naming what it runs. With every start shown nothing is asked.
- **Each start's own cost**, under the push table: its chain's time a seed at the largest size it ran (fastest,
  median, slowest), its growth over N, the next size priced alone (time, and the memory a seed of it and the chain
  from empty would ask), and its **reach alone**, the largest size that fits the push's room. Every chain records its
  own seconds and the edges its graph held; a seed's memory is one number a process, so it is fitted once a law, on
  its whole seeds from 1,024, as a base and a price an edge, the worst seed's margin kept; a seed of chosen starts is
  set beside what it was priced (`operations/start_costs.py`).
- A press of chosen starts runs first, whatever the fleet is doing: that is the page's priority for a law and start.

## What study 187 says of each start's cost

From its bundle of 12:31Z (`tables/chains.ndjson.gz`, every chain of every law, the median over seeds): the chain
from empty and the random start's are 16% to 19% of a seed's chain time from 1,024 to 65,536; at 65,536 the
tesseract's chain took 31 s, the fcc's 26 s, the bcc's 24 s, the random start's 20 s and the chain from empty's 6 s.
So a seed of empty and random alone costs about a sixth of a whole one's evolving there, before its probes.

## The operator's other words of the day, in the pages

A new seed of a law the dex holds is more of that law in the dex (988's); what a review watches for, one lens at a
time: `docs/agent/REVIEW.md`. The plan moves down one: 988 the dex as the root, 989 the zone made solid, 990 names and
pages, 991 study 188 designed, 992 the handover.

## The tests

`tests/unit/test_each_start_has_its_own_cost_and_reach.py`; `tests/ui/door_check.js` (by
`tests/unit/test_the_door_in_a_browser.py`) unticks a start in the key, reads what the controls say, cancels and then
confirms the press, and reads each start's cost.

## Verification

4927 passed, 41 skipped in 2176.75s (3 lanes at once)
