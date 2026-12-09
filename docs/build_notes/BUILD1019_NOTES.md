# Build 1019: one ladder, keyed by its unit: the start list on the job

**Type: the ladder and the press, at the operator's words of 2026-12-08 12:29 and 16:59** ("1 campaign per class and
a law can thus only be in 1 campaign at a time"; each start "its own full chain that can pass the gates on its own
history"). Made on 1018. One frozen source changes (`decisions/every_chain.py`), re-anchored; no engine, no schema.
No output of a law moves (`tools/outputs_of_a_law.py --against` 1018's: 0 outputs changed, both engines).

## What changed

- **A job carries its start list** (`execution.of_starts`, `scheduling/job_creation.start_list` and `with_starts`,
  `enqueue_simulation_rung(starts=...)`, `DecisionStore.enqueue_seeds(starts=...)`): the starts it runs beside the
  chain from empty, in the campaign's order. The campaign's first start, the random start, a twin, runs in every
  seed (the certificate compares it with the chain from empty, and the engine's chain list always holds it); a job
  with no list, or a list of every start, is a whole seed: **the whole-seed ladder is the case of one unit holding
  every start**, and no second ladder stands beside it.
- **The decider buys the next size for the starts still climbing** (`every_chain.climbing`,
  `with_the_starts_climbing`, the decision's `facts.starts`): in the blind draw, the starts read at the law's chain from
  empty's top size (1018), so a start refused at N is not run at 2N. Every start climbs at the first size, in
  classing, and where none stopped. A longer chain runs the starts its seeds ran (`DecisionStore.starts_ran`).
- **Chosen starts fold into it** (`operations/chosen_starts.press`): a press with some start unticked runs in the
  push's own campaign, beside the law's whole seeds, its jobs carrying the list; no campaign of chosen starts is made
  (`campaign_of` is gone), so a law's runs of every start set are in one campaign. The random start runs ticked or
  not. A folder's campaigns of chosen starts made before 1019 are still read as before (`held`, `CAMPAIGNS_SQL`).
- **Each start is read from the seeds that ran it** (`every_chain.chain_cells`, `two_chains.ran_it` in
  `chains_per_rung` and `two_chains`): a start's cell and side count its own seeds.
- **Whole seeds only, one home** (`chosen_starts.whole_job`, `whole_produced`): the push's rows, sizes, probe prices
  and the size a press may reach read whole seeds, leaving out both a job with a start list and the campaigns of
  chosen starts from before; the start costs mark such a job's seed partial (`start_costs.seeds_of`).

## Duplicates folded

- **Three ways a whole seed was told** from a partial one (`campaign_id NOT IN (CAMPAIGNS_SQL)` in five queries of
  `push.py`, `chosen_starts.py` and `start_costs.py`): one, `chosen_starts.whole_job` and `whole_produced`.
- **A campaign made from another's spec** (`chosen_starts.campaign_of`, one of the three the plan named): gone.

## The rehearsal: a refused start no longer runs at 2N

Study 190's design on this tree, 20 minutes on two workers in a schema of its own, the same seeds as 1018's: 657 jobs
at 64 and 498 at 256, every one in the campaign of its law, and no campaign of chosen starts made. The six laws that
climbed past a refused start at 64 (1018's notes) have their 18 jobs at 256 carrying a start list without it:

| law | refused alone at 64 | its jobs at 256 run, beside the chain from empty |
|---|---|---|
| `6871b2740994` | fcc | random, square, triangular, cubic, bcc, tesseract |
| `2710882b92b1` | triangular | random, square, cubic, bcc, fcc, tesseract |
| `2a807e20ab1f` | bcc, tesseract, triangular | random, square, cubic, fcc |
| `ec8996fb2242` | bcc, cubic, tesseract | random, square, triangular, fcc |
| `fd7846d3da19` | bcc, cubic, square, tesseract, triangular | random, fcc |
| `36c7d523deaf` | every start but the chain from empty | random (the twin runs in every seed) |

The other 480 jobs at 256 are whole seeds. No error in the fleet's logs.

## The tests

- `tests/unit/test_one_ladder_keyed_by_its_unit.py`: a job's start list keeps the twin and the campaign's order, a
  list of every start is a whole seed, an unknown start is refused; in the blind draw the next size is bought for the
  starts still climbing, and a list is set only where a start stopped (not at the first size, in classing, for a
  longer chain or a stop); a start is read from the seeds that ran it, its side counted by them.
- `tests/integration/test_seeds_of_chosen_starts_run_apart_postgres.py`: a press of chosen starts runs in the push's
  own campaign, its jobs carrying the list, no campaign of chosen starts made, the push reading whole seeds only,
  the law page showing the partial seeds; the same and another set of starts in the same campaign.

## Verification

5122 passed, 41 skipped in 1475.44s (3 lanes at once)
