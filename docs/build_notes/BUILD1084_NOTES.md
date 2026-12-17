# Build 1084: what N=1,024 says of 4N, grown on other studies and judged on 193's own

**Type: a reader, its criterion and 193's reading committed; nothing 193 runs or records changes**
(`docs/agent/PLAN_1081.md`, row 1084; the operator, 2026-12-15 13:41: "agree with all recommendations, start building
all the way up to 1090"; at 2026-12-13 20:12: "ideally, we predict everything from low N as much as possible to avoid
having to waste compute on high N but at the same time, many patterns apparently only show up at high N, it is in
effect a finite size scaling study"). Made on 1083.

## What changed

- **One reader of what a start's reading at N says of 4N** (`research/low_n.py`, `gsd-low-n-1`;
  `tools/low_n_reading.py`): for each law and start a dex holds at N and 4N (N = 1,024, 4,096 and 16,384), whether a
  start no probe reads stays so (by family: twins, lattices), and whether each probe read at both reads within 0.1.
  `freeze` grows the rules on the readings the dex imported from other studies and writes them with their counts;
  `read` judges them on the readings run in the dex's own folder: a rule holds where it has no exception there, else
  it fails with its exceptions counted and the first named. Where a dark start would not be run at 4N, the hours its
  chains took there are said.
- **The criterion and 193's reading committed** (`low_n_criterion_1.json`, grown on 10,215 pairs of studies 190, 191
  and 192 in `dex_193_2026-12-15T09-20-58Z`; `study_193_low_n_reading.json`, judged on that dex's readings run in
  193's folder).

## What 193 says

- **A start dark at 16,384 stays dark at 65,536**: no exception on 193's own readings, twins (143 pairs) or lattices
  (259). Holding those starts back would have spared 6.5 and 10.6 hours, 5.9% and 9.6% of the hours of 193's own
  chains in its dex.
- **A start dark at 1,024 or 4,096 does not always stay dark**: lattices 23 of 837 and 10 of 782, twins 4 of 432
  and 1 of 368, each named (334ee9a54f99 among the twins, as G2 found at 1081; fdc563a72c98, the small world, among
  the lattices).
- **No probe holds within 0.1 from N to 4N on every law**: d_V moves most (57 of 700 from 1,024, 49 of 557 from 4,096),
  d_s next; d_B and d_w least. What a probe reads at 1,024 is not yet what it reads at 4,096 on about one start in ten.

## What it does not do, and why

- **The rules were frozen in the build that judged them, on the same dex**: the readings grown on and judged on are
  disjoint (other studies' readings, then 193's own), and the verdict is a count with no bar to tune. But the
  transition counts of 193's bundle were read in the session at 1081 (`docs/agent/PLAN_1081.md`) before this reader
  existed; a reader that sees 194's dex will judge the same frozen file on readings no one has seen.
- It holds no law back and changes nothing 193 runs: whether a rule acts in 194 is 1086's decision.

## Outputs of a law

None move.

## The tests

- `tests/unit/test_what_n_1024_says_of_4n_is_grown_on_other_studies_and_judged_on_the_folder_s_own.py` (new): grown
  on other studies only, judged on the folder's own, exceptions named, hours spared; 193's committed reading on its
  committed criterion.
- `tests/fixtures/committed_readings.json`: the criterion and 193's reading pinned by their sha256.

## What the operator does

Nothing: no restart is needed for 1084.

## Verification

5528 passed, 41 skipped in 1908.53s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.81s (0:03:03)
