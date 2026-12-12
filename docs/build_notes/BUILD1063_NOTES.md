# Build 1063: the dex carries each chain's course, and says how many cells were still moving

**Type: a reading kept in the dex, recorded only** (`docs/agent/PLAN_1061.md`, its row 1063; the operator,
2026-12-12 01:04: "the dex data alone should be able to confirm that"). Made on 1062. No engine, no schema, no frozen
source, no score and no decision changes; no output of a law moves; nothing the fleet runs changes.

## What changed

- **The dex keeps each chain's course** (`operations/dex.py`, `CHAIN_KEPT` with `course`): the points a run's cheap
  metrics were read at, each chunk's end, its length doubled. Until 1062 they were in a bundle's chain rows alone, so a
  dex could not say whether a chain had settled. A dex read in from an older build carries none and says so.
- **The last doubling, in the package** (`observability/doubling.py`, `gsd-doubling-1`, moved from 1061's tool, no
  rule changed): for each cell, a law at a size from one start over three seeds or more, each certified and off the
  cap, whose course ends on an exact doubling at the chain's end: frozen, every seed moving the same way, the mean
  degree past twice its seeds' error; and each probe read at both ends from 1,024 nodes. It reads bundle rows and dex
  rows alike.
- **The dex's write counts it** (`dex.doubling_of`, the flag `dex_written`'s `doubling`), and the Dex page opens The
  record read again on it: "the last doubling of 890 certified cells: 230 frozen, 472 every seed moving the same way,
  455 past their seeds", by size.
- **The tool reads a dex too** (`tools/doubling_reading.py <bundle or dex>`); on a dex written before 1063 it says it
  holds no course.
- **The register** (`resources/register/measurement_register.json`, `docs/MEASUREMENT_REGISTER.md` written again):
  the course is in the dex's chain rows since 1063; a new entry, the last doubling of a run, no vote.

## What it does not make

It refuses nothing: a cell still moving is counted and named, not held. Whether a class, a push or a zone's edge
should wait for its cells to stop moving is study 193's third decision, and whether the course tells what a longer
run finds is its criterion R3. The course is still read on the twin starts alone, from 4,096: reading it on every
start from 1,024 is about four times its cost of 2% to 5% of a run's engine seconds (the register's price), a cost the
operator weighs before it is spent; it is priced on a run here in 1064. The law page's "budget differs" between two
sizes is 1064's, with the floor.

## The tests

- `tests/unit/test_a_run_s_last_doubling_is_read_from_its_course.py`: the reading as at 1061, now from the package;
  a dex chain row keeps its course and the dex's write counts the cells; a dex with no course says so and claims
  nothing.
- `tests/ui/dashboard_smoke.js`, the check named 1063: the record read again opens on the count, by size; an older dex
  says it carries no course.
- `tests/unit/test_the_measurement_register_names_every_value.py`: the new entry owns `doubling`, the course's text.

## What the operator does

Apply 1063 with 1061 and 1062. From the folder's next dex the course rides in it; to watch: The record read again on
the Dex page, and `python3 tools/doubling_reading.py <the folder's dex>`.

## Verification

5402 passed, 41 skipped in 1818.53s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.64s (0:03:03)
