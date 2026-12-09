# Build 1010: each start's own verdict, recorded and read

**Type: the certificate's record, at the operator's words of 2026-12-08 10:42** ("all starts should be considered its
own unique pattern and its other starts are merely neighbors to help inform"). Made on 1009. Two frozen sources change
(`scaleflow/equilibration.py`, `scaleflow/certified.py`), re-anchored. No run, no decision and no reading changes: the
494 outputs of a law that move (`tools/outputs_of_a_law.py --against` 1009's) are every one a failure that now names
its chain (`.../failures[i]/chains: "new"`), on both engines.

## What changed

- **Every failure of the certificate names the chain it belongs to** (`chains`, beside its words): a chain's effective
  samples, drift, structural trend and rest name that chain, the twins' split and structure name both. A failure that
  names no chain (the certificate missing, numerics) is every chain's.
- **Each start's own verdict is read** (`certified.chain_alone`): a start certified on its own where the seed's last
  two checks named it in no failure, as the seed's own rule asks two in a row; `certified.failing` gives its reasons.
- **The bundle says which start held a seed back**: each row of `tables/chains.ndjson.gz` carries `held_back` (the
  seed's last check failed this chain's own tests) and `held_by` (their codes); false on a certified seed, empty where
  the record names no chain, as an older record does.

## The reading this was made for (a rehearsal of study 190's design on this tree)

15 minutes on two workers in a schema of its own: 379 seeds measured, 83 refused, all at N=64 (52 at the ceiling, 31
at the mean-degree cap, which names no chain). Of the 52 at the ceiling, one start alone held 6 back (triangular 2,
empty 2, bcc 1, given 1), two to seven starts held 30, all eight 16. Each start held back 23 to 39 seeds (empty 39,
fcc 23). The failures: too few effective samples (122, and 72 with none yet), drift (42), not at rest (19), the twins
apart in energy (19) or structure (18), a structural trend (13). At N=64 a refused seed is mostly a run too short for
several starts at once, not one start holding the rest; whether one start holds a law back at 1,024 to 16,384 is read
on the host's first bundle of this tree (`held_back`). No job had a budget past its size's; 19 longer chains in the
blind draw, each on the size's own budget.

## The tests

- `tests/unit/test_each_start_s_own_verdict_is_read.py`: each failure names its chain; a start is certified on its own
  where its last two checks name it in none, and a failure naming no chain is every chain's; the bundle's row says
  which start held its seed back, and nothing where an older record names none.

## Verification

5082 passed, 41 skipped in 1612.50s (3 lanes at once)
