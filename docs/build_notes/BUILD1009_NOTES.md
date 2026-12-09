# Build 1009: the budget by phase, one budget computed once, the push holding at a refused size and running no seed twice

**Type: the fleet's rules, at the operator's words of 2026-12-08 09:49 to 10:42** ("why are the seeds still going
over the set budget? whats the point of having a max if its not being respected"; at 10:16, "in the blind draws phase
this is acceptable, it is only during the classifying that we have a zero tolerance for chains not being absolutely
fully thermalized"; at 10:15, "loads of redundant multiple implementations of the same underlying principles ...
definitely also something to watch out for"). Made on 1008. Three frozen sources change (`decisions/engine.py`,
`depth.py`, `decider.py`), re-anchored; no engine, no schema; no output of a law moves
(`tools/outputs_of_a_law.py --against` 1008's: 0 outputs changed).

## What changed

- **The budget by phase.** A campaign is the blind draw by its design alone (`engine.blind_draw`: kind `blind` or
  group A), read once into the policy (`Policy.blind_draw`, in the fingerprint only where it is true, so every other
  campaign's fingerprint is as before). In the blind draw the size's budget is a hard maximum: every buy runs on it
  (`depth.budget_scale` 1: no merit's 2, no design's 2), and a longer chain at a refused size is bought only where its
  price from its own seeds fits that budget (`budget_gate` at scale 1), else the law parks `over_budget`, its words
  the units of work the longer chain needs. In classifying (class work, the push, the dex check) zero tolerance: a
  refused size runs its longer chain from each seed's saved state to the x256 cap at the price its own seeds give
  (991's `longer_chain_needs`), and a class is read only where every start it needs is certified.
- **One budget, computed once.** A job's budget was computed in five places (the decider, the decision store's check,
  the push, the dex check, a press of more seeds or chosen starts) and checked against a sixth. Now
  `enqueue_simulation_rung` computes it from the size's budget and the scale its caller passes; the callers pass the
  scale alone. The dex check's `buy_longer` takes the engine's price (`engine.longer_chain_scale` on the law's rung,
  `DecisionStore.rung_of`) where it took the design's 2.
- **The push holds at a refused size (C7).** It bought the next size once one seed below had finished, certified or
  not. Now it buys a size only above one read where its seeds ran (`push_ladder.read_at`: the push's own rung, and the
  rung of each campaign whose seeds it keeps); at its own refused size it orders the engine's longer chain through the
  decider (`_held_at`: `at_a_refused_rung`, `_apply_and_record`, recorded in the push campaign's trail), and at a
  size refused where its seeds were kept, or after its longer chain, it ends there with the refusal's words.
- **The push runs no seed twice.** A seed queued or running in another campaign under the same chains is taken
  (`kept_runs.elsewhere(in_flight=True)`): the push lets its own queued copy go and waits for it. On 190's bundle of
  08:04:07Z, 51 seeds ran in more than one campaign, 464 engine-seconds of 31,053 (1.5%), most a blind batch's seed
  run again by the class work's campaigns 6 and 7: the decider's campaigns do not yet count each other's seeds, which
  is a duplicate the plan holds.
- **A law's state ends with its push.** The push wrote its law into its campaign as `EXTENDING` and never ended it:
  both of 190's rows of `fa75~c06c1966~0efe` read running with nothing in flight. `_end` now ends it (`DONE`, or
  `STOPPED` for a refusal or a failure).
- **The ladder counts class work's priced runs apart.** Each size counts its runs by the budget each ran under
  (`kappa_seconds.note_work`, `work_by_budget`), and the cut column says how many ran on a budget their own seeds
  priced above the size's (`priced`), which a blind run never does.

## The operator's points, answered

- **How a chain is certified** (10:42): answered in the chat from `scaleflow/equilibration.py` and `certified.py`;
  the summary is in `docs/agent/PLAN_1009.md`, "The certificate as it stands", with what a share of accepted moves
  would add and why it is no test of equilibrium on its own.
- **Dex 187 as the reference register** (10:42): `gsd-dex-3`, written 2026-12-06 21:43:56Z by build 969 in 187's
  folder, 376 laws, 170 zones, 74,032 chain runs (the counts of the record pinned at 991). Kept beside 190's bundle
  for 1010's reading of the starts, the certificate audit, the register and the replay; it is unverified prior.
- **The duplicates** (10:15): the ones met in the parts 1009 touched are folded (the budget's five computations, the
  dex check's own scale); those met and not folded are listed in `docs/agent/PLAN_1009.md`, "Duplicates met".

## Readings

- **The class reader holds zero tolerance on 190's bundle of 08:04:07Z** (`tools/dex.py classes`): it classes one law
  (C1, a line from every start), read on 104 chains at 4,096 and 16,384 in campaigns 1, 6 and 7, every one certified
  (`completed`). The 54 seeds of class work that ended at the ceiling uncertified (52 in the neighbourhoods, 2 at the
  zones' edges) belong to 29 laws, none classed.
- **Where the budget went past** (the same bundle): all 124 runs past their size's budget were longer chains in the
  blind batches; class work's and the push's runs went past none. 1009 stops the blind ones; class work's longer
  chains run on at their priced budget, now counted apart.
- **The rehearsal**: 15 minutes on two workers, study 190's design on this tree (`main.py run --study 190 --wall 900` in a schema of its own): 414 runs of the four blind batches done and 969 jobs written, not one with a budget past its size's and no run past its own; 20 longer chains bought at a refused size, each on the size's own budget; no error. Class work and the push did not start in that time (the focus classes nothing in 15 minutes on two cores, and a push needs a press): their side is held by the tests above.

## The tests

- `tests/unit/test_the_budget_is_a_maximum_in_the_blind_draw.py`: the design names the blind draw; the fingerprint
  moves for a blind policy alone; at a refused size the blind draw parks a longer chain past the size's budget with
  its price and runs one that fits on the size's own budget, class work runs it at its seeds' price; no merit buy
  stretches a blind budget; one rule prices a longer chain for the decider and the dex check alike; every decision
  replays.
- `tests/unit/test_the_push_reads_a_size_before_it_climbs.py`: a size is read where its seeds ran and refused where
  one did not certify; at its own refused size the push orders the engine's longer chain at the seeds' price.
- `tests/integration/test_a_push_keeps_the_seeds_a_law_already_ran_postgres.py`: a seed queued or running elsewhere
  is waited for and never run twice; no size above an unread or refused one is bought, and the law's state ends.
- The decider's test doubles take the scale where they took a budget (`test_decider.py` and seven more); the push's
  memory tests read every size as read (`push_ladder.read_at`), which its own tests judge.

## Verification

5079 passed, 41 skipped in 1676.48s (3 lanes at once)
