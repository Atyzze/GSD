# The film of a run

Status: the tool built at 1115 (`research/film.py`, `tools/film.py`); the film as queued work at 1117 (`operations/films.py`); its button
on the law page at 1118; on the home page at 1119; raised by the operator on 2026-12-20 at 12:54, the first films made
at 1112 outside the tree.

**What they asked** (2026-12-20 12:54): "a roadmap item im perhaps more interested in is completing the pipeline and being able to
generate such a video of the entire graph its evolution rendered into a movie from the first move to the last one", with "prettier
smoother better visualisations of the entire graph", and the question which laws of the dex to film. What drew them to the project in
the first place was the old renderer's pictures (`docs/origins/rr_visualize.py.txt`, `docs/origins/rr_video.py.txt`, about February 2026).

## No graph is stored to make it

A chain is the same to the bit on every engine and every time it runs: study 195 ran 79,480 runs of dex 194 again to 65,536 and every
one came out the same to the last move (the dex of 2026-12-20 11:40). So a film needs no stored graph: the renderer runs the seed
again, reads the graph at the moves it wants, draws it and drops it. What is kept is pixels. The decision of 2026-11-11 (no end graph
is stored, what computes it again is) holds as it is.

## What the old renderer did, and what a new one changes

Read at 1112 on the eight frames they sent of E4D1 (N=3,201, seed 0, iterations 1,829,312 to 29,000,000) and on random graphs of the
same degrees (`docs/build_notes/BUILD1112_NOTES.md`, "The old renderer, read"):

1. **Every frame was laid out from nothing.** Spring, UMAP and MDS each start again at each frame, and only the axes' signs are fixed
   between frames, so a node does not move from one frame to the next; the film cross-fades between unrelated pictures for half a
   second. A film keeps one layout across its frames: each frame starts from the last one's positions, a dot is the same node all the way,
   and between two frames the dots move, **but only where the graph keeps most of its edges from one frame to the next**: that share is
   measured for every pair of frames and drawn on the film, and where it is small the frames are cut, not moved into each other (below,
   "The first film").
2. **Pieces apart from the largest bend two of the nine panels.** The landmark MDS fills every distance it cannot walk with 1.5 times
   the longest it can, so every landmark in another piece gives the same row, and the spectrum shows a run of equal eigenvalues: the
   "(x18) 3528.00" of the frame at 8,975,572 counts landmarks outside the largest piece, not a structure. The Laplacian's lowest
   eigenvalue is 0 once for every piece (201 times on a random graph of that frame's degrees), and the solver at a tolerance of 1e-3 gave
   back one of them, so the spectral panels show whichever vectors it landed on. A film lays out the largest piece and packs the rest
   around it, each counted.
3. **UMAP read the wrong neighbours.** It was given each node's row of the adjacency matrix with the cosine distance, which makes two
   nodes close when they share neighbours; two neighbours share none unless they close a triangle (4,978 of 4,981 edges of a random
   graph of the last frame's degrees have a cosine of 0). Its panel is a ball in all eight frames. Left out.
4. **Frames were chosen by mean degree** in steps of 0.01, so most fall where the mean degree climbs and few where the graph changes
   its shape at a steady degree. A film takes frames at moves spaced evenly in their logarithm, or by the moves accepted since the
   last frame, so that a quiet stretch is short and a change is slow.
5. **The instrument beside the picture.** The four probes' readings (d_s, d_V, d_B, d_w) and the start's word along the run, drawn
   under the film as it plays, from the readings the chain already has.

What the old renderer had right and a film keeps: one colour per node carried across every panel, so that one layout can be read in
another's terms; the progressive order of frames (first, last, then halves), so a long render shows the whole run early.

## The layouts worth having

- **A lattice start drawn where its nodes began.** Every node of the six lattice starts has a place in its lattice; drawn there, a
  kept edge is a short line, a lost one a gap and a new one a long line across. Kept, flickering and rebuilt (1108) become visible
  in one picture, and a melt shows whether it starts at one place and spreads or everywhere at once.
- **Distances kept** (stress majorisation of the graph distances, in 2D and 3D), the layout whose picture means what the probes
  measure: a line looks like a line, a lattice like a lattice, a soup like a ball.
- **The spectral layout done right** (the lowest nonzero modes of the largest piece, solved by shift and invert), as the
  second view.

## Which laws, and what could be found

One film per class of the final dex of 195 (173 classes in the dex of 11:40): its most typical member, all eight starts side by side,
plus every outlier named by its law id. What a film can show that the probes do not, each a question that becomes a measure only by
reading it in shadow first: where a line forms (one tube or many joined); whether a dark graph is even or clumped; whether a lattice
melts from a front or everywhere; how a law fills (islands that join, or one piece that grows). The old E4D1 frames already show one:
its graph kept far more of its nodes in separate pieces than a random graph of its degrees, and is far longer than one
(`docs/roadmap/science/the_first_laws_read_again.md`).

## The first film (made at 1112, outside the tree)

Law 334ee9a54f99 of the dex of 11:40 (its empty start a line on a giant), from empty at N=1,024 on seed 15, run again by the tree's
engine to 7,680 sweeps in 165 and then 319 stages, its graph read at each stage, drawn and dropped. Its end is the record's: 1,029 edges
after 7,864,320 moves, pieces of 1,006, 9 and 9 nodes, the largest with 996 nodes of degree 2 and 10 of degree 3, as the dex's census of
that run says. The operator on the first cut (2026-12-20 13:55): "holy moly, that video, woah, amazing! my main wish there is to slow
it down further! especially the last 10% of the frames/time should be slowed down x10", and the law's whole Hamiltonian on the film.

**What it showed that no reading says**: from one stage to the next almost no edge stays. Between sweeps 11 and 12, 6.1% of the edges
are kept; 48 to 50, 10.6%; 248 to 259, 1.1%; 1,273 to 1,326, 0.4%; in the last tenth (3,995 to 7,680, stages 15 to 30 sweeps apart)
0.0% to 1.0%. The law's energy reads degrees alone (4.67761 |d - 25| + 0.353496 d^3 a node, lowest at degree 2), so a swap of two
edges changes no degree and no energy, and at zero temperature it is always kept; 18.6% of the moves are global and 96.8% of those are
swaps. What persists is the degree sequence (the mean degree rises past 2, to 2.076 at sweep 562, and falls to 2.010, 10 nodes of
degree 3 left at the end); the wiring is drawn again, a random graph of those degrees, every few sweeps. A film of such a law shows a
sequence of graphs, not a graph that moves; a film tool says which it is showing, from the share of edges kept.

**What the operator asked of it** (2026-12-20): slower, the last tenth ten times slower (13:55); the law's whole Hamiltonian on it
(13:55); the law named as the law page names it, "C9 334e~03cad673~cdca" (14:41); and a button beside each start's "+" that queues
the film of that law, start and size, the film made by a worker that "now researching" on the home page shows, for every law, start and
size, "as far as the hardware currently allows" (14:41). Their questions on the second cut (14:53), answered here once:

- **H per node** is the law's energy over the number of nodes: each node pays 4.67761 |d - 25| + 0.353496 d^3 for its degree d, and the
  mean of that is drawn. Its lowest is 110.413, every node at degree 2; at 12 junctions it is 110.437, the junctions' 2.04 each over
  the 1,024 nodes.
- **Why this law**: of the dex's members whose chain from empty makes a line at 4,096, it is the one whose largest piece held the most
  of the graph there (99.7%), with two terms and zero temperature; a line from empty grows something from nothing.
- **Why 96.8% swaps**: the blind draw gave the law its move mix; the swaps are 96.8% of the 18.6% of moves that are global, so 18.0% of
  all moves, against 0.3% each for a global add and delete. A swap changes no degree, so for a law of degrees alone it costs nothing
  and is always taken.
- **Why a frame is a cloud of grey lines with only 12 junctions**: from one stage to the next almost every edge is new (below), so the
  dots stand where the last wiring put them and the new edges run across them; the layout, given twelve steps a stage, often had not
  untangled the new string yet. The string is there at every stage; it is another string each time. The third cut lays out every stage
  until it settles and cuts between stages that share less than half their edges, saying so on the frame.

**The third cut, and the standard** (2026-12-20 15:47: "the last one is MUCH better, makes the previous one look like a joke :P", "it also
makes the final x10 slow down not needed"; 15:49: "standerize it so that later I request the same but now from a different law and different
start and different size and perhaps different move mix, it generates the same video procedurally"). The jitter of the last tenth in the
second cut came with the slowing: there the stages were 15 to 30 sweeps apart (171 of them), each kept 0% to 1% of the edges before it,
the largest piece went between 65.6% and 100% of the graph and the pieces between 1 and 7, so ten times more stages showed ten times more
of that churn, and the dots were moved between unrelated wirings. The standard is the third cut at one pace: stages spaced evenly in the
logarithm of the sweeps; each laid out until it settles; a cut with a fade of three frames where less than half the edges are kept, said on
the frame; the law page's name, composition, rows and paper screen at the top; sweep, mean degree, H per node (the chain's own running
energy over N, with its lowest where the paper screen gives one), junctions, largest piece and pieces under it; the mean degree and the
largest piece along the run at the bottom. At 1115 the tool of the tree makes it (`tools/film.py`, from a dex), its start built as the
fleet builds it, so every start comes out as recorded (the operator, 16:40: "lets make the build 1115 here still to reproduce/match that").

**Two balls and a waist** (2026-12-21 23:07; made at 1126 from a handover written against 1122). The film of C75 924a~580cf0a7~1cce from random at N=1,024, seed 9, showed two red
balls joined at a waist and stopped at sweep 7,680. The balls are not alike: every node of one has degree 5 (559 nodes), of the other degree 6 (280), and 4 and more shared one red.
And the chain was not at rest: over the last doubling its edges hardly moved (2,400 to 2,394) while H per node fell from 1.93 to 1.38. Carried on, the balls come apart between
sweeps 41,667 and 44,003. So: a colour for each degree with a key that counts them; a film goes on while its energy falls; every piece of 12 nodes or more is laid out,
or the second ball is drawn as a solid disc on the rim. What the handover measured on 51 chains of dex 195, run to four times their length: 26 of 44 at zero
temperature go on under the new rule (3 under the old), none of 7 at a finite one, for about 11% more stages. A film may still go on to eight times its run; 32 would
show more balls come apart (7 of 14 seeds of this law, 3 within 8) for about 39% more stages than the run.

## What it costs

A replay costs what the run cost: seconds to minutes at 4,096, hours at 65,536. The layout of a frame is cheap at 4,096 and needs a
compiled loop at 65,536 (the sandbox has two cores and no GPU). A first build: one law, one start, N=4,096, a film of a few hundred
frames, the replay and renderer as a tool beside the tree's engines, no study and no folder touched.
