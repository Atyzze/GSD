# Build 1085: healing as a finite-size reading, and the healing run ten times longer

**Type: what the folder runs (a second requirement of the central laws, the healing at 25,000 sweeps), a reader and
193's reading committed; it changes what 193 runs and is applied with a restart** (`docs/agent/PLAN_1081.md`, row
1085, and its decision 3: "a third run length ... the operator's word"; the operator, 2026-12-15 13:41: "agree with
all recommendations, start building all the way up to 1090"). Made on 1084.

## Why

At 2,500 sweeps the share of damaged starts that restore falls with N (56% at 1,024, 44% at 4,096, 31% at 16,384 in
193's dex of the 15th), and ten times the sweeps (250 to 2,500) turned a quarter of the easing cells to restoring. One
length cannot say whether healing slows with N or stops: a third, ten times longer again, can.

## What changed

- **The healing run on to 25,000 sweeps** (`research/own_space_healing.py`, `continued`, `run_start`, `words`,
  `LONGEST`, `THREE`; `research/own_space_screen.py`, `of_longer_envelope`, `longer_summary_of`): each length runs on
  from the one before it in one chain, so 250 and 2,500 read what they did, to the bit, and 25,000 is added; the probes
  are read at 2,500 and at 25,000. The functions take the lengths; their default is the two of before.
- **A requirement of its own** (`resources/register/measurement_register.json`, "healing of the law's own space, ten
  times longer"): the central laws at 1,024 and 4,096 on three seeds, its version the healing's with `+25000`, so the
  readings held at 250 and 2,500 stay held and nothing is read again. The Dex page draws it as a seventh step, "heal
  longer", after "heal" (`measurement_register.steps`). Its cost: about ten times the healing's at those sizes,
  roughly 9 hours of the fleet for 80 central laws on three seeds by the replays' times at 2,500.
- **One reader of healing by size and length** (`research/healing_scaling.py`, `gsd-healing-scaling-1`;
  `tools/healing_scaling.py`): from a dex's central section, each cell that took an edge out by its word at each
  length; the share of each word by size and length; cells matched across sizes; the restoring share by the word the
  start holds in its law's class; and for each class whether its cells that ease at 2,500 restore at 25,000, said as
  slower, stopped or open by their counts, no bar.
- **193's reading committed** (`study_193_healing_scaling.json`, from its dex of the 15th): 3,847 cells. Restoring
  at 2,500: 56.0%, 44.2%, 30.7% at 1,024, 4,096, 16,384; of 674 restoring at 1,024 and read at 16,384, 339 still
  restore. A start its class calls kept: 3 of 40, 1 of 40, 1 of 40. A line: 114 of 198, 85 of 200, 27 of 176. Every
  class is open: nothing is read ten times longer yet.

## What it does not do, and why

- The healing sources are not among the frozen ones (`tools/science_freeze.py`: 79 frozen, none drifted); the test
  that the first two lengths read as before to the bit stands in their place.
- No word is said of a class until its cells are read ten times longer on the host.

## Outputs of a law

None move: the healing's readings at 250 and 2,500 are unchanged; a new reading is added.

## The tests

- `tests/unit/test_the_healing_run_ten_times_longer_resumes_the_same_chain_and_leaves_the_first_two_lengths_as_they_were.py`
  (new): one chain resumed at 2,500, the first two lengths the same to the bit, probes at the lengths named, the
  register's own entry and step.
- `tests/unit/test_healing_is_read_by_size_and_length_as_a_finite_size_reading.py` (new).
- The strip's and the register's tests: seven steps.
- The dex's tests (`test_a_study_is_seeded_from_a_dex_and_writes_its_own_postgres.py`,
  `test_every_class_s_central_law_holds_what_the_register_asks_of_it.py`): both requirements in the central section
  and the class table.
- `tests/fixtures/committed_readings.json`: 193's healing reading pinned by its sha256.

## What the operator does

Apply 1085 with a restart (with 1081 and 1082 if they wait). The heal step's laws are then read ten times longer at
1,024 and 4,096 as the fleet has room; `tools/healing_scaling.py` on the next dex says each class's word.

## Verification

5534 passed, 41 skipped in 2270.72s (3 lanes at once); the capacity lane, alone after it: 6 passed in 184.08s (0:03:04)
