**Type: what is known of a run before it runs: a start that cannot move is proved so from the law alone, with the reason where it cannot be said; every finished run is set beside it.**

# Build 1128: proof that a start cannot move

The operator, 2026-12-21 15:45: "relying on math predictions on thermalization/finalization to guarantee its end state wheraes openly state where we cant guarantee that due to reason x/y/z which
can then also be classified". Approved as item 7 of the roadmap at 16:27. No schema change and no science source moved: 1128 opens a folder of 1123 to 1127, and changes nothing a law runs or
is judged by unless a design asks.

## The proof

At zero temperature a move is taken only where it does not raise the energy. A lattice start is the same at every node, so all its moves are a short list of what one delete, add or swap does
to the counts a law's terms are made of: 1 delete, 5 to 8 adds and 15 to 142 swaps, by lattice; the empty graph has one move. The list is worked out once with the engine's own counts, to
N=65,536, and committed (26 kB). A law's change for a move is a sum over it. If the least change is above zero, no move is ever taken and the run ends as it began.

**On study 195's bundle: 10,551 of 99,403 runs are proved unable to move, and none of them moved.** They took 52.0 of 422.3 core hours. The other runs, by the reason nothing is proved:

| what the paper says | runs | that moved | core hours |
|---|---|---|---|
| a move is taken | 61,788 | 61,765 | 239.0 |
| its nodes differ (the random start) | 13,674 | 13,674 | 69.8 |
| a finite temperature | 13,390 | 12,830 | 61.5 |
| cannot move | 10,551 | 0 | 52.0 |

At a finite temperature nothing is certain, but the chance of any move can be bounded from above: under one in a million for 392 runs (7.1 core hours), and none of those moved. They are
counted, and called nothing more.

## Where it shows

- **On a law's page**, a row under its sizes: each start's word on paper, with why on hover.
- **On the page of the dex's work**: every finished run beside what the paper said of its start, counted once, and any wrong call by name.
- `tools/proof_check.py <bundle>` says the same of a bundle, in 20 s on 195's.

## What it saves, and what 1123 saved already

Those 52 core hours came from starts waiting for each other: eight starts were one run, so one that could not move went on as long as the slowest. Since 1123 a start is a run of its own
and ends when it took no move over two chunks in a row. At 65,536 a run begins at the shortest length, so 42.6 of the 52.0 hours fall to about 2.7 with no proof at all.

The proof takes most of the rest. Sizes to 16,384 begin at four or sixteen times the shortest length. **Where a design asks (`limits.proved_starts_run_short`), a start that cannot move
begins at the shortest**, and 9.4 hours fall to about 0.6. Its short run is the check: one that moved after all goes on as any other, so a wrong call would cost nothing.

## Folded

- `tools/frozen_on_paper.py`, which built every lattice again for every law and compared dimensions at the end instead of moves (six minutes a dex; it is 20 s for every run now).
- The shadow's word a law and lattice in a flag, its budget of a second a pass, and its hold on the study's state. It read a dex's laws only where zones were drawn; it reads every run now.

## Code

- `research/frozen_paper.py`, contract `gsd-frozen-on-paper-2`; `resources/readings/moves_of_the_starts.json` with `tools/moves_of_the_starts.py`; `operations/paper_shadow.py`,
  `gsd-paper-shadow-2`; `scheduling/proved_starts.py` (new); `tools/proof_check.py` (new).
- Tests: the committed list against every swap there is and from other nodes; the engine moves exactly the starts the paper says move, on four laws and seven starts; the odds; a proved
  start's job, made and run; the shadow on a database, each run once.

## What the operator decides

Whether study 196 asks for it. As committed it does not, and it runs as committed. Asking changes no graph and no reading but the length of runs that move nothing.

## Verification

5801 passed, 41 skipped in 3670.08s (3 lanes at once); the capacity lane, alone after it: 6 passed in 184.54s (0:03:04)
