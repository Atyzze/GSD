**Type: no chain ends because its work ran out. A chain ends by what is observed of it, one that a run cut goes on until it has settled, and study 199 asks for this of every law, the dex read in first. A folder begun before keeps its own rule.**

# Build 1144: no budget, and study 199

The operator, 2026-12-23 19:46: "all chains get unlimited time to settle, no exceptions, because our stopping condition doesnt depend on time but on observed metrics changing over time"; at 20:00: "this evidently should eventually make for
study 199, with the budget cap just gone"; at 20:43: junctions are watched too, and a chain that swings within a known range counts as settled; at 21:57: a build "that starts study 199 with now the proper thermalization", its first
work the dex.

## What changed

- **What ends a chain** (`scaleflow/settled.py`, `gsd-settled-1`): over its last five doublings, and over the last one alone, none of its energy, edges, spread of degrees, loose nodes, pieces and largest piece still trends (three of its own
  errors), the share of moves taken stands within half as much again, and the number of junctions (nodes with three links or more) does not move. Swinging about a level passes; drifting does not. The certificate must pass beside it.
- **Two ends that need no such count**: the chain has stood for a fifth of its run on the lowest energy its terms allow any graph, with nothing else drifting in that time; or it has taken no move for at least half of its run. Both ask for 1,000 sweeps at the
  least.
- **A run that was cut goes on** (`operations/to_the_end.py`): the same chain on the same seed, longer, in rounds of eight times the work of the one before, with no last round. After a round it stands behind every chain that has had less, so one
  that takes days keeps no other waiting. At most a quarter of the workers do this at a time; the share is on the System page ("Chains carried on to their end") and in `main.py to-the-end --share`. Only the degree cap ends a chain otherwise.
- **The dex takes the longer run** as its record of that seed, as it has since 1137; the short one stays recorded in the folder.
- **Study 199**: 198's draw and dex check under this rule, with no sweeps of the limits, and a search seed of its own. Criterion X1 to X4 and its reader are committed before any start.
- **1143 is in it.** It can be merged first or left to this one.

## What was measured before it

**Law `a283415b` at N=64**, no budget: nine chains, one from each of the eight starts on one seed and the random start on one more, all ended on the lowest energy its terms allow, -4.0 a node, with 128 edges: the closed square lattice. The square start
stands on it from the beginning; the others took 1.0 to 8.2 million sweeps, where 198 stops them at about a quarter of a million.

**Fresh laws of the blind draw** (another search seed, N=64, one seed of each of the eight starts), each run by 198's rule and then by this one: 54 laws, 430 starts. 198's rule called 354 of the starts at rest. Of those, 225 were at zero temperature, and
**46 of them (11 of 29 laws) were not at their end**: let go on, the same chain took further moves to a lower energy, 45 times with another number of edges, 14 times to no edges at all. For the 129 at a finite temperature this comparison says
nothing: there a graph shakes at rest too, and only its last state was kept.
Of the 37 starts that 198 cut for want of budget, 18 settled within half of that budget under the new rule, which looks at other things; the rest were let run no further here.

**Runs a fleet had made**: 40 chains of 5 zero-temperature laws from the folder that ran study 198 here (N=64), made again on their own seeds to the same length and then let go on: all 40 had been called at rest, and 20 of them (4 of the 5 laws) went on to a
lower energy, 14 with another number of edges, mostly by one to four.

So the old rule did not only cut chains for want of work. It also called some at rest that were not: a law at zero temperature can stand still for longer than the old rule looked and then go on.

**In the fleet**: study 199 was started here in a new folder with that law in its `import/`. Its first runs of it were cut as 198 cuts them, and the fleet let them go on: seven
chains from four starts have settled since, after 1 to 33 million sweeps, each with 128 edges and four at every node. Two of them were taken up by the new rounds, one settling in its first round (2 million sweeps) and one in its second (8 million).

## What it does not do

- **It is no proof.** A chain can stand still for half of its run and move after that; no rule that looks at a chain can exclude it. What is said is what was measured above.
- **It costs more.** The middle run takes four times the sweeps it took under 198's rule, one in ten 16 times or more, and a few a thousand times. Sizes above N=64 were not back-tested to their end: at N=256 and above a chain like `a283415b` may take days.
- **A folder begun before 199 keeps the rule it began with.** Over 198's folder nothing already read moves; its cut seeds do go on once this build runs there, under the new rule.

## Mended on the way

- A chain carried on is claimed by a worker though the push's campaign is never offered to them, and is not sent away because its campaign is not the one the fleet works on. A seed pressed for goes before it.

## Code

- New: `scaleflow/settled.py`, `operations/to_the_end.py`, `tools/study_199_reading.py`, `study_199_design.json`, `study_199_criterion.json`.
- `scaleflow/one_shot.py`, `scaleflow/certified.py`: the end asked for by `limits.settles_by`. A design without it runs as before, to the bit.
- `db/decision_store.py` (`carried`), `services/worker/main.py` (`claim_carried_for_owner`), `db/lane_yield.py`, `scheduling/pressed.py`, `operations/ticks.py`, `services/api/focus_route.py`, `resources/ui/app.js`, `main.py`.
- The science freeze is anchored again: `settled.py` joins it, and `one_shot.py`, `certified.py` moved. No reading of a law under an older study moves.
- `tests/fixtures/committed_readings.json` moved: study 199's design and criterion are added.
- Tests: `test_a_chain_has_settled_when_nothing_it_is_watched_for_changes`, `test_study_199_runs_every_chain_to_its_own_end`, `test_a_chain_is_carried_on_until_it_has_settled_postgres`.

## What the operator decides

Whether to merge, and when to stop 198 and start 199.

## Verification

5457 passed, 41 skipped in 2504.68s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.13s (0:03:03)
