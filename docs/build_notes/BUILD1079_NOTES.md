# Build 1079: each start's time over N on the law's page, every seed's bar, and 194 proposed

**Type: the law's page and the reading it draws; a proposal page; nothing 193 runs or records changes** (the
operator, 2026-12-13 13:57: "we only see '3 seeds' and not all seeds and all starts their progress bar", the time per
law and start tracked and predicted from "its trend over N", and the machine's load beside it; 15:42: "continue
buiilding until 1080"). Made on 1078.

## What changed

- **Each start's time over N** (`operations/start_costs.py`, `gsd-start-costs-2`): beside each start's seconds a seed
  at each size it ran, its trend, a straight line through the logarithms of its median seconds at the sizes from
  N=1,024 (its last two below that where it ran no more), the power held between 1 and 3 and anchored at the largest
  size it ran, so every size of the ladder is priced from it (`trend`, `along`); the growth between its last two sizes
  stays beside it. And the host's load: while the seeds of a size ran, how much of the CPU the rest of the machine
  took, from the telemetry's own samples (`resource_telemetry.external_cpu_percent_estimate`), the median over those
  seeds (`load_of`); a seed's window is its successful attempt's start and end.
- **The law's page draws it** (`candidate.html`, `startTrendBlock`, `trendSvg`): under each start's costs, a chart of
  its time a seed against N on logarithmic axes, the sizes run solid, the sizes priced from its trend dashed, and a
  table of every start by every size (the median and its seeds where it ran, "~" and the priced time where it did
  not, its trend's power and whether it was held), the rest of the machine's CPU under each size.
- **Every seed of a size draws its bar** (`pushSeeds`): a seed read or failed full, a seed running or probing as far
  as its time so far, a seed not begun empty; the clocks stay on the seeds running, three at most a size. The three
  running seeds a size were all it drew before.
- **Study 194 proposed** (`docs/agent/STUDY_194_DESIGN.md`): 193's design with each class's response in place of its
  edge map, about 40% of the hours less at 193's first bundle's mix; not committed: the operator says whether the
  edge map goes, and 193's second bundle comes first.

## What it does not do, and why

- **194 committed**: its one change is the operator's to make (the edge map), and a criterion is set on bundles 193
  has not given yet. The plan's 1079 row asked for it committed; it is proposed instead, its decisions listed.
- **Resumable probes**: a change to the frozen measurement code, on the operator's word (the answer of 13:57).

## Outputs of a law

None move: nothing under `engine/`, `engine_rs/`, `measurements/`, `decisions/` or `scaleflow/` changed.

## The tests

- `tests/unit/test_each_start_s_time_is_projected_from_its_trend_over_n_beside_the_host_s_load.py`: the trend's line
  from 1,024, its power held, anchored at the largest size; each start's trend and every size's priced time; the
  rest of the machine's CPU, the median of each seed's own mean; no telemetry, no load.
- `tests/ui/candidate_smoke.js`: the check named 1079 (each start's time over N tabled and charted, a size not run
  priced from its trend, a power held said, the rest of the machine beside each size); the checks 920 and 944 moved
  to every seed's bar, a seed not begun drawn empty.

## What the operator does

Merge after 1078 and apply 1074 to 1079 in one restart. Say whether 194 drops the edge map for each class's response.

## Verification

5503 passed, 41 skipped in 2067.72s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.39s (0:03:03)
