# Build 941: the laws that clear a damage, run longer and larger

**Type: a research build: one harness, one criterion committed before its runs, the runs judged**, on the
operator's answer of 2026-12-03 10:11 to 940's question ("Agree with the recommendation"): S184-Z21-G0 and the laws
that clear one lattice, with 926's three bcc keepers, run at ten times the sweeps and at 16,384. Made on 940. No
frozen source is touched, nothing is written to a folder, and no reading, class, score, parking, gate or decision of
any law moves. 185's and 186's bundles have not come: they are 942.

## What it found

**K3, K4 and K6 fail; K1 is not read; no cell read mends** (`docs/readings/healing_longer_1_judged.md`).

The nine pairs of a law and a lattice that 940 and 926 found clearing a damage nearer the lattice than the damage
put it (8 laws; 8 pairs at 1 in 256 and S182-C5-G616 on the triangular lattice at 1 in 16), with P1 on the square
lattice the control, were run in three arms on seeds 94101 to 94103, whole and damaged 1 in 256 and 1 in 16, under
the survey's cap and its budget of work for a seed at each size.

| of the eight that cleared 1 in 256 | 4,096 nodes, 2,500 sweeps | 16,384, 250 | 16,384, 2,500 |
|---|---|---|---|
| still clear it, nearer than put | 3 | 8 | 4 |
| edges taken out back (median, all pairs that moved) | 12.5% | 0.0% | 2.3% |

1. **No edge taken out comes back but by lottery** (K2 holds): at most 12.5%, where the small lattice churns
   longest. None of the 56 cells read mends. K1 is not read: 4 damaged starts of 60 never began within a seed's
   budget of work (S178-C15-G2194 on bcc at 4,096 and 2,500 sweeps, both damages, and at 16,384 and 2,500 at 1 in
   16; S182-C5-G616 at 4,096 and 2,500 at 1 in 16), and 13 runs were stopped by it.
2. **Clearing at 250 sweeps is a passing state for most** (K3 and K4 fail). Given ten times the sweeps at 4,096,
   S178-C11-G520, S181-C5-94ec1d35 and S182-C5-G229 on bcc turn to *eases* (the edges put in gone, others made, 14%
   to 22% of the edges taken out back) and S184-Z21-G0 on square ends 1.02 of the damage apart. At 16,384 and 250
   sweeps all eight still clear; at 16,384 and 2,500 four do.
3. **Two pairs clear a light damage in every arm: S184-Z21-G0 on bcc** (0.53, 0.55, 0.53 of the damage apart; the
   probes read its damaged end as its whole end every time) **and S182-C5-G571 on square** (-0.37, 0.50, 0.43; the
   probes agree on d_s and radius, and in the other two arms its largest component is one to five nodes short).
4. **K6 fails: given time, three laws clear a heavy damage on the square lattice**: at 4,096 and 2,500 sweeps,
   S182-C5-G526, S182-C5-G571 and S184-Z21-G0 end 0.38, 0.94 and 0.97 of a 1 in 16 damage apart, with 1.0% to 1.4%
   of the edges taken out back; the probes read none of them whole (d_s 1.01 to 1.37, their whole ends 1.65 to
   2.03). They clear the edges put in; they do not heal.
5. **S182-C5-G616 fills the triangular lattice given time** (*fills* at 4,096 and 2,500, and at 16,384 and 2,500).
6. **The control spreads in every arm** (K5 holds).

**What it says.** No law found puts back an edge taken out, at any size or length tried. Clearing a light damage is
mostly a passing state at 250 sweeps; S184-Z21-G0 on bcc is the one pair that clears it in every arm with the
probes reading it whole. By the criterion's own words, the healing board stays off the pages.

## What changed

- `graph_scale_dynamics/research/healing_longer.py` (gsd-healing-longer-1) and `tools/healing_longer.py` (`laws`,
  `run`, `judge`), on 940's `run_law` and words. While the runs went, before any was judged, `judged` was made to
  fail a prediction one cell against it fails, whatever else is not read, and each cell gained the runs stopped by
  the budget and the sweeps made; no word, band or prediction moved.
- `graph_scale_dynamics/resources/readings/`: `healing_longer_1_laws.json`, written before the criterion;
  `healing_longer_criterion.json`, committed at 09:17:16Z (`7b558c0`), its runs started by the next command;
  `healing_longer_1_runs.json` (90 runs, 57 minutes of two cores); `healing_longer_1_judged.json`; and the page,
  `docs/readings/healing_longer_1_judged.md`.
- `tests/fixtures/committed_readings.json` gains five lines and loses none: those five files, pinned by their hashes.
- `tests/unit/test_the_clearers_are_run_longer_and_larger.py`: five tests.
- Docs: the questions of 926 and 940 leave `docs/ROADMAP.md` for `docs/HISTORY.md`, with the operator's answer.

## What it does not do

- **The budget is a survey's**: four damaged starts never began and 13 runs stopped within it, as a host's job
  would; no run was given more.
- **Nothing past 16,384 or 2,500 sweeps**, and the 1 in 16 damage of 926's two keepers has no reading at 250.
- **185's and 186's bundles are not read**: 942, when they come.

## For the operator

- No question. 942 reads the bundles when they come; the healing board stays off the pages unless a later screen
  finds a clearing that holds.

## Acceptance, line by line

| what | where it is held |
|---|---|
| the clearers at ten times the sweeps, at 16,384, and both | `docs/readings/healing_longer_1_judged.md`, "Each pair" |
| its criterion first | `healing_longer_criterion.json`, `7b558c0`, then the runs; pinned in `tests/fixtures/committed_readings.json` |
| the page is what the tool writes from the runs in the tree, and a run run again is the same | `test_the_judged_reading_in_the_tree_is_what_the_tool_writes_from_the_runs_in_the_tree` |
| no output of a law moves | `tools/outputs_of_a_law.py --against` the record of 937: 0 changed |
| the full lane green | the Verification below |

## Verification

4575 passed, 41 skipped in 1511.53s (3 lanes at once)
