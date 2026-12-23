**Type: the classes as regions of the weights at zero temperature, by formulas alone; one place that works out a lock. No reading moves.**

# Build 1141: classes by formula

The operator, 2026-12-22 20:03: "so that eventually we may fold all laws into the central candidate + some math formulas around that describe its edges". 1138 wrote the edges of one law; this build asks how much of its class lies
inside them. The ninth of the ten builds. It was kept for the first bundle of 197, which has not come; a bundle is read first by whichever build is open when it does. No schema change; it goes over a running folder.

## What changed

- **Each class's page says how much of it formulas alone can tell**: which starts are locked, what a node comes to by its degrees, how many of its laws are so, and how many laws of other classes are so too.
- **Under the classes on the Dex page the regions are listed**, the largest first, each with the classes in it.

A region needs no run and has nothing fitted: which starts no single move can leave is a set of inequalities of the weights, and the degree at which a node's energy is least is worked out from the weights too.

## Measured on dex 195

543 laws at zero temperature were read from all eight starts and have a class. They fall into 22 regions. In 358 of them, two in three, the law is of the commonest class of its region.

| class | its cold laws | in its region | laws of other classes there | the region |
|---|---|---|---|---|
| C3 | 77 | 73 | 1 | the triangular lattice alone is locked; a web |
| C9 | 54 | 54 | 6 | nothing is locked; strings |
| C26 | 32 | 32 | 3 | empty alone is locked; a web |
| C18 | 10 | 9 | 2 | bcc alone is locked; pieces |
| C13 | 5 | 5 | 1 | the triangular lattice alone is locked; strings |
| C145 | 80 | 56 | 62 | empty alone is locked; empties |
| C45 | 32 | 31 | 50 | nothing is locked; a web |

**So five classes are a region, but for a few laws. The rest are not**: where the graph should empty by its degrees, 26 classes share one region, since what the lattices leave behind on the way differs. That needs more than the lock and the least degree.

## Code

- `classes/regions.py` (new). `research/class_limits.py`: `locked`, `worth`, `end_told`, which `classes/regions.py` and `research/ends_told.py` call in place of their own. `classes/pages.py`: `gsd-class-pages-5`.
- `resources/ui/classes.js`.
- Tests: `test_a_class_at_zero_temperature_is_a_region_of_the_weights.py`, page checks named 1141.

## What the operator decides

Nothing new. It comes with 1140 and 1142, in one pull request.

## Verification

It had no gate of its own: it is released inside 1142, whose gate ran on 1140, 1141 and 1142 together (`docs/build_notes/BUILD1142_NOTES.md`).
