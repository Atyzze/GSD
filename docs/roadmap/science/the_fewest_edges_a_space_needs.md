# The fewest edges a space needs

Status: not built; raised by the operator on 2026-12-20 at 12:54, written down at 1112; waits for their word.

**What they asked** (2026-12-20 12:54): "instead mechanically building graphs manually to see what the minimum degree needed for 3d
space is, we know that d1 = by default all disconnected islands and at most some pairs of two nodes here and there ... d2 instead
implies a circle".

## What is known without a run

- A mean degree of 1 is at best pairs (a matching); every node of degree 2 is a cycle, which is one dimension. A connected graph of
  mean degree exactly 2 has one cycle (a tree and one edge).
- **Any mean degree above 2 can carry three dimensions at large scales.** The cubic lattice with each node made a ring of six (each
  ring node keeps one of the six edges) has every degree 3; putting m nodes of degree 2 on each of its edges gives a mean degree of
  2 + 6/(6 + 3m): 3 at m = 0, 2.67 at 1, 2.4 at 3, 2.22 at 7, 2.03 at 63 (measured on the built graphs at 1112, the formula checked
  by code). Stretching every edge by a bounded factor keeps the dimension at large scales, so the floor is 2, not reached.
- Read by ball growth alone (not the probes, at 1112): 3.24, 3.16, 3.04 and 2.92 for m = 0, 1, 3 and 7 on periodic graphs of 13,824
  to 24,576 nodes; the window where the growth is three-dimensional moves to larger radii as m grows, so at a fixed N a sparser graph
  has less room to show its dimension.

## The question for GSD

At a given N, how small a mean degree still reads 3 by the four probes? That is a family of known answers: the ring-expanded cubic
lattice and the diamond lattice (degree 4) with their edges cut 0 to 15 times, and the same for the square lattice and the tesseract,
read at 4,096 to 65,536 by the calibrated probes, gives a curve: the least mean degree at which each dimension is read at each size.
A law whose mean degree at N sits under that curve cannot read 3 there however it wires, which says early (the operator's question of
2026-12-16) which laws cannot become a space at a size. It is built like the calibration families (`docs/agent/HANDOFF.md`, "The
instrument on known answers"), criterion first, and appended to the table only by that criterion.

Beside it: the old E4D1 ended at a mean degree of 3.12 with every node of degree 3 or 4 (`docs/roadmap/science/the_first_laws_read_again.md`),
above that floor; whether its graph was a space is a reading of its graph, not of its degrees.
