# The finds

Laws the survey found that deserve a place of their own. **Nothing in this folder runs by itself.** To run one, copy its
file up into `import/`:

    cp "import/finds/a283~d3182851~babe.json" import/

Each file holds one law whole, its full hash first, and nothing of its runs. It is what "save JSON" on a law's page gives.

## `a283~d3182851~babe`: closed sheets, grown from nothing

    a283415b10db0ffe8669e64a137ad31828519a342b2750888fdd4fca3b77babe
    +5 (d-4)²  -6 □ind  +1 □overlap        at beta 4, a temperature of 0.25

The first law of this survey that folds a graph into a closed surface with no surface to start from. (Others have asked the
same of laws of their own: `docs/RESEARCH_METHOD.md` lists their papers and what of them was run again here.) It has three terms, each about
a node or a square and none about a surface: every node wants four links, every square with no diagonal is rewarded, and
two squares that share a link cost a little. The graph closes into a torus or a Klein bottle of squares, and each of
these ends stands on the lowest energy the law allows, -4 a node.

What its runs ended as in study 204, on build 1153, three seeds from every start:

| start | 64 nodes | 256 nodes |
|---|---|---|
| nothing, the empty graph | 3 of 3 one closed sheet: 3 tori | 3 of 3 one closed sheet: 1 torus, 2 Klein bottles |
| a random graph | 3 of 3 one closed sheet: 3 tori | 3 of 3 one closed sheet: 1 torus, 2 Klein bottles |
| five other lattices | 15 of 15 one closed sheet | 15 of 15 closed sheets, 5 of them in two or three pieces |

The eighth start, the square lattice, is such a sheet already and stays one. The middle run needed 2 million sweeps at 64
nodes and 800 million at 256. Whether it does the same at 1,024 nodes and above, and how cold it has to be there, is what
study 204 asks.

Run again from this file alone, on the same build and seeds, all 24 runs at 64 nodes and the four tried at 256 came out
the same.
