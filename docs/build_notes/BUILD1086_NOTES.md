# Build 1086: study 194 committed, not started: the classes' finite-size study

**Type: a study's design, criterion and reader committed, and two knobs a design can set; nothing 193 runs changes**
(`docs/agent/PLAN_1081.md`, row 1086, and its decisions 2, 4 and 7; the operator, 2026-12-15 13:41: "agree with all
recommendations, start building all the way up to 1090"). Made on 1085. No frozen source is touched.

## What 194 is

`graph_scale_dynamics/resources/readings/study_194_design.json`, 193's design with what the plan changed:

- **No blind draw** (`law_budget` 0): 189, 192 and 193 said that no law of the pool grows more than a line from
  empty or random; 193's 10,000 laws are the census (`study_193_blind_census.json`). The blind campaign stays, empty,
  so the bundle's tables keep their shape.
- **No edge map** (`focus_plan.search.edges` false, new): a zone's search steps no coupling
  (`zone_search.edges_read`, `begin`). 193 spent 20.7% of its hours on edges, two in three moving at 16,384.
- **193's dex read deeper**: dex 193 of 2026-12-15 09:20Z in the import folder at the start, every law of it run
  again under the floor by its order to 65,536 (`dex.verify_to`).
- **Each class's central law to 65,536** (`focus_plan.search.class_push_to`, new: `class_pushes.to_of`), not to the
  N limit; **the 35 central laws whose class reads a line or another on some start on to 262,144** (`push_first`):
  the words 1,024 does not settle (`study_193_low_n_reading.json`).
- **The healing at three lengths**: the register's two requirements of the central laws (1085).
- **The twins' key holds nothing**: it defers (decision 4); no gate is armed for it.

Its criterion (`study_194_criterion.json`, on the design's sha256, before any start) has five bars, each a count:
**C1** the classes unchanged against 193's record, word by word; **C2** the frozen rules of what N=1,024 says, judged
on 194's own readings (scored); **C3** every class's healing said slower or stopped, none left open; **C4** the floor
by its order ("later in its campaign" and "missed" at zero); **C5** no hour of the edge search and none of a blind draw.

## The reader, run dry on 193

`tools/study_194_reading.py --bundle <bundle> --dex <dex>`, from the readers already in the tree (`study_record`,
`low_n`, `healing_scaling`, `study_193_reading`'s split, `range_edges`). On 193's bundle and dex of the 15th, as it
must read there: C1 holds (the record is that dex: no difference); C2 scored (2 rules hold, 16 fail); C3 fails (50
classes open: nothing read ten times longer yet); C4 fails (193 ran on 1073 for most of its life: 1,399 sizes); C5
fails (the edges 20.7%, the blind draw 56.2% of the hours).

## What it does not do, and why

- **194 is not started**: 1088 starts it in the sandbox; the host starts it at the operator's go, once 193 has run its
  push list and heal step.
- The knob `edges` false is read where a zone's search begins; how a search with no coupling ends is what 1088's start
  in the sandbox shows.

## Outputs of a law

None move.

## The tests

- `tests/unit/test_study_194_is_the_classes_finite_size_study_committed_before_it_starts.py` (new): the design as
  committed, every campaign valid with its floor from 1,024; the criterion on the design's hash; no coupling stepped
  where the design maps no edge; a class's central law pushed to the size the design names.
- `tests/fixtures/committed_readings.json`: the design, the criterion and `studies.json` with 194.

## What the operator does

Nothing yet: 194 is committed and waits.

## Verification

5539 passed, 41 skipped in 2086.56s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.88s (0:03:03)
