# The finds

Laws that were seen to do something worth keeping. **Nothing in this folder runs by itself.** To run one, copy its
file up into `import/`:

    cp "import/finds/a283~d3182851~babe.json" import/

Each file holds one law whole, its full hash first, and nothing of its runs. It is what "save JSON" on a law's page gives.

## `a283~d3182851~babe`: closed sheets, grown from nothing

    a283415b10db0ffe8669e64a137ad31828519a342b2750888fdd4fca3b77babe
    +5 (d-4)²  -6 □ind  +1 □overlap        at beta 4, a temperature of 0.25

Three terms, each about a node or a square and none about a surface: every node wants four links, every square with no
diagonal is rewarded, and two squares that share a link cost a little. Left to run from no links at all, the graph closes
into a torus or a Klein bottle of squares, and each of these ends stands on the lowest energy the law allows, -4 a node.

**The law was written, not drawn blind.** It is P2 of this project's known answers
(`graph_scale_dynamics/resources/hand_fed/known_answers.json`), the lattice law at beta 4: that a square lattice closed into
a torus is its lowest state was known beforehand. **What was found is that a graph that starts with nothing gets there.** The
record said it does not: "The empty start cannot reach the lattice law's torus" (`positive_control_criterion.json`), and at
1,024 nodes and above no run came there in up to 25,000 sweeps, at beta 2 or cooled to 8
(`docs/readings/reach_geometry_1_judged.md`). At 64 and 256 nodes it is a matter of time: from 0.4 million sweeps to 20 billion.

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

### What others had shown

- Konopka, Markopoulou and Severini 2008 (doi:10.1103/PhysRevD.77.104029): the question itself, every link free to be on
  or off, an energy on links a node and on loops, and a lattice as a candidate for its lowest state.
- Wilkinson and Greentree 2015 (doi:10.1103/PhysRevD.92.084007): that model started from the empty graph, one link added or
  taken away at a time where it lowers the energy most, at no temperature. It ends as small separate pieces or, with one
  more term, as one piece that is no lattice; they conclude that moves of several links at once are needed.
- Trugenberger 2016 (doi:10.1103/PhysRevE.94.052305): a rule with free links whose lowest states are held to be graphs of
  four links a node with as many squares as fit. From random starts the squares stayed far too sparse for a surface.
- Trugenberger 2023 (doi:10.3390/universe9120499): on graphs held at four links a node, the torus is the lowest state. Runs
  from a random graph do not always reach it.
- Kelly, Trugenberger and Biancalana 2019 (doi:10.1088/1361-6382/ab1c7d): random graphs of a fixed degree fold into pieces
  of flat lattice, up to defects.
- Conrady 2011 (doi:10.1007/s10955-011-0135-9): a fixed number of loose links, 45 to 180, becomes closed surfaces of
  triangles, never orientable at the lowest temperature, with singular points left in them.
- Chen and Plotkin 2013 (doi:10.1103/PhysRevD.87.084011): from random graphs, surfaces of triangles that are almost whole,
  with many handles.
- Akara-pipattana, Chotibut and Evnin 2021 (arXiv:2102.11477): free links, from an empty graph too. Many squares and cubes
  form, and no large surface is reported.

**What is not new here**: the question, an energy on a graph whose lowest state is a lattice, the torus as that state, a
start from the empty graph, and a torus reached, not always, from a random graph whose links a node are held at four.

**What is added here is the whole road in one run**: from no links at all, with the number of links free and four links a
node only favoured by the energy, never held, at one fixed temperature, to a closed sheet on the exact lowest energy with no
defect left. In the papers above, as far as they were read, no run is reported to do all of that. Here the 6 runs from no
links did, at 64 and 256 nodes, and so did the 6 from random links; the 30 from other lattices reach the lowest energy too.
Each end is named, a torus or a Klein bottle, with its two lengths, and how long it takes is measured: about 400 times longer
for four times the nodes. It rests on two sizes and three seeds a start, the papers were read through a tool's account of
their text, and no one outside this project has checked it.
