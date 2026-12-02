# Build 920: a push followed on the law's own page

**Type: a feature build of one page, on the operator's word of 2026-12-01 16:27** ("we initiated a push from this
candidate page and it worked, but we had to go back to home to see it running"). Made on 919. No frozen source is
touched and no reading, score, kind, gate or decision of any law moves. Study 183 runs on 916 and is not touched.

## What changed

**1. Every seed of every size, in the push table of the law page** (`operations/push.py`: `run_rows`, `runs`,
`state_of`, contract `gsd-push-runs-1`; `law_place.reading` carries it as `runs`; `candidate.html` `pushSeeds`).
The table that prices a push ("to N, time, core-hours, memory a seed") has a column **its seeds**: one bar a seed.
A bar's colour is the seed's state and its length the seed's time so far of a seed's time at that size:

| colour | state | what it is |
|---|---|---|
| yellow, glowing, full | whole | its run has ended and is kept |
| green | running | running now |
| blue | taking up its saved state | it ran before, was stopped with its state saved, and has gone on for less than 15 seconds |
| grey | stored | it ran before, was stopped with its state saved, and waits for a worker |
| dashed, empty | waiting | not begun |
| red, full | failed | with its error on the bar |
| dotted, empty | ahead | a size the push will buy once the size below is whole |

Beside the bars: how many seeds are in each state and about how long is left, or, for a whole size, the fastest
and the slowest seed. A seed's time at a size is the median of that law's own whole seeds there, else the price
the table already gives from the two sizes below. A seed run in two campaigns shows its furthest state.

**2. The page follows it.** While a seed of the law is live or the law is on the push list, the block reads
again every four seconds; one click on "push to N" starts it and the next reading shows the ladder. The plots
below already draw a new size within fifteen seconds of its readings (the page follows the fleet's stream since
894), so a size that turns yellow appears in the curves without a reload. A resumed seed shows what it spent
before it was stopped, so the state is the same after a restart.

## What it does not do

- **The four tabs of sixteen plots are not in this build**: they are 921, with a missing point's reason and the
  two causes still to find (triangles and squares a node at the largest size; "how much of its start each chain
  keeps" stopping at the home campaign's sizes). The plan had both in 920; a push followed is whole without them.
- **Blue is drawn for a seed taking up its saved state, not for one being stopped**: the database holds no state
  between running and stored, and a stop takes two seconds.
- **A probe under way is not a bar**: the bars are the seeds' runs; a size is drawn in the plots when its probes
  have read.
- **Nothing on a host has run it.**

## For the operator

- Open a law's page, press "push to N" in its push table, and stay there: the bars fill, and the new size joins
  the plots when it is whole.

## Acceptance, line by line

| what | where it is held |
|---|---|
| the push's bars in each state, as long as their time, with what is left | `tests/ui/candidate_smoke.js`; `tests/unit/test_a_push_is_followed_seed_by_seed_on_the_law_s_own_page.py` |
| read from a real database | `tests/integration/test_the_first_zone_is_searched_by_stepping_and_halving_postgres.py` |
| no reading of any law moved | the gate's science freeze |
| the full lane green | the Verification below |

## Verification

4458 passed, 41 skipped in 1188.35s (3 lanes at once)
