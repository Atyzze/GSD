# What the blind draw fixes, and what could be drawn instead

Status: measured on 2026-12-23, nothing changed. The operator agreed in principle to changing them in one new study (09:44), with a drawn curve in place of the seven degree terms.

**What they asked** (2026-12-23 08:50): "are there other presets that we're selecting from that we should instead randomize fully? ... is there anything else where we could embrace more, better randomness
than we currently are?"

**How it was measured**: laws drawn by `services/proposer/blind.py` on study 196's grid (197's is the same), each run on the Rust engine for a fixed length, from the eight starts unless said. Two ends are
"alike" when both are empty, both at the degree cap, or their mean degrees lie within 10%. Every change is set against what another seed alone changes. No criterion was committed first, and no class was read.

## The draw keeps one law in three

Of 62,168 laws drawn, 32% were kept. 12% were over the complexity limit, 10% held a term twice, 3% had no lowest energy, and **43% were refused as having "no sparse phase"**: no term that is sure to hold the
number of edges down.

**That rule is wrong at zero temperature, and mostly right at a finite one** (corrected the same day: `what_the_rules_turn_away.md`; strong weights hold at a finite temperature too, 7 laws in 100 at N=65,536 by the
formula). At a finite temperature a graph can gain disorder by adding edges, and more of it the larger it is, so a cost that grows only in proportion loses in the end. At zero temperature disorder counts for nothing. The simplest case is one term, every node wanting six neighbours, written as `|d - 6|`:

| | N=256 | N=1,024 | N=4,096 | the draw |
|---|---|---|---|---|
| at zero temperature | degree 6.0 | 6.0 | 6.0 | refuses it |
| at a finite one | 29 | at the cap | at the cap | refuses it, rightly |

The share of laws with a start that ends neither empty nor at the cap (100 laws of each kind at zero temperature, from empty, square and cubic; 60 at a finite one, from empty and square):

| | N=64 | 256 | 1,024 | 4,096 |
|---|---|---|---|---|
| zero temperature, refused | 47% | 42% | 48% | 52% |
| zero temperature, kept | 32% | 36% | 44% | 44% |
| a finite temperature, refused | 43% | 33% | 20% | not run |

Of the refused laws' starts at zero temperature that were at neither end at N=1,024, about half (58 of 113) had the same degree at 4,096; of the kept laws' 82 of 107. So part of them do fill as the graph
grows, and part do not. **Of the laws at zero temperature that pass every other rule, 49% are never drawn.** Whether they make a class the dex lacks is not known: none was read.

**It also tilts what is drawn.** The 13 terms are drawn equally often, but in the laws that are kept the fourth power of the degree stands 3.5 times as often as a count of squares.

## Adding against removing

The swap share is drawn, but what is left is always halved: as many tries to add an edge as to remove one. The engine takes any two shares. With 10% of those tries adding, 3.8 more starts in a hundred
ended otherwise than by another seed alone; with 90%, 7.1 more (300 laws at zero temperature, N=64; 0.7 and 1.0 the errors). At a finite temperature the resting state does not depend on it, only how soon it is reached.

## Fixed, and best left so

- **Zero temperature on a coin of its own.** A temperature drawn from a range never lands on zero, so without the coin those laws would not be drawn at all.
- **Free moves always taken** at zero temperature. Taking half of them changed no more than another seed does (12.3% against 12.2% of starts). Taking none is not the limit of any temperature.
- **Sizes that are powers of four.** From empty, 243, 250, 257, 270 and 360 nodes ended as 256 does, but for luck (8.3% against 7.8%). The lattices need sizes they fit.
- **The same eight starts, three seeds and sizes for every law.** They are the ruler and not the draw: a class compares laws by them. The random start's degree is drawn for each law already.
- **The degree cap.** It is where a run is stopped, not what a law is.
- **No term that changes with N** and **a complexity of at most 7** are the operator's own choices. The second refuses 12% of draws, five in six of them of four terms.

## The terms themselves

Which terms a law holds is drawn, from 13 the engines know. Seven of those are fixed shapes of one thing, the energy of a node by its number of neighbours: edges, wedges, squares, cubes, fourth powers and
the two anchors. **A single term could hold any such shape**, a value drawn for each number of neighbours from 0 to 32, and the fixed ones would be cases of it. That is the one place where the list
of terms is itself a preset. It needs every engine, the paper's proofs and the law's name changed, so it belongs after the curvature term (step 4 of the roadmap's order).

## Proposed

1. **The sparse-phase rule off**, as a setting of the draw that a new study turns on: 197 draws 196's laws again and must not change. Advised, with two more of its rules (`what_the_rules_turn_away.md`).
2. **The share of adding drawn as the swap share is.** Advised, in the same study.
