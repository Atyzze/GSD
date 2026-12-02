# The zone map: where the project is heading

The heading the operator set on 2026-11-26, 19:06 to 19:59, and what the data and the code already say about it.
Builds from 887 follow it; `docs/agent/NEXT_BUILD.md` says the next step, `docs/ROADMAP.md` ("From 886") the order.

## The aim

The dex ends as a list of **zones**, not laws. A zone is a region of law space where every law does the same thing.
Each zone is named by its **central law**: the law in the middle of its boundaries, run and pushed to the largest N
the host allows. That run is the zone's signature, its pillar of data; every other law of the zone is described by its
distance from it. A law with no zone around it is **a lucky hit**: its readings are kept, to be revisited.

The operator's words: "the central last law pushed to the highest N becomes its real signature then, all other laws
are then simply a derivation/distance/range-from the central data pillar" (19:49); "the DEX should in the end just be a
list of zones" (19:21); "laws can obviously belong in multiple zones, there will be overlap regions between terms"
(19:59).

## What the zones of the dex are (911, 913)

Read before building on the aim: `tools/conditions_reading.py` on study 181's bundle
(`docs/build_notes/BUILD913_NOTES.md`). Of the dex's 230 laws none reads above a line from empty or random; 10 make
a line there and 7 turn a lattice into one; 139 only keep a lattice they were given (98 never move it, 41 thin or
rewire it and it still reads as itself); 74 change a lattice, which then reads another dimension, and those are
worn lattices: thickened, thinned or breaking, d_s and d_V mostly apart. 910's zones mapped where a lattice is left
standing: 11 of the 18 zones of study 181 had a keeper at their centre and took 35 of its 56 core-hours. So since
913 a law's **class** is what it does to its starts (`observability/conditions.py`), a candidate zone is one class
inside one term set, and **a class that keeps a lattice is parked**: no zone drawn, no search, no central law, no
push. 42 zones are left of 112. At zero temperature (208 of 231 laws) whether a lattice is left untouched is known on
paper, exactly, with no run (`tools/frozen_on_paper.py`: 1,248 of 1,248 lattice starts on 181's bundle). What is not
known: whether any changer holds a dimension as N grows (60 of 87 still read another dimension at 16,384, 14 read
their lattice's again), and whether any law makes anything but a line from nothing: study 182's P7.

## Law space

* **Every coupling of every term.** A term a law lacks is a coupling of 0, so the term sets are not separate spaces:
  each is a face of one space, and two term sets meet where a coupling goes to 0. A zone can cross from one term set
  into another through such a face; switching a term off, and setting it to 0, are the steps that find out.
  `focus_regions` already counts a missing term as 0 in a region's ranges.
* **The dynamics**: the inverse temperature or zero temperature, the locality, the move mix.
* **N, the axis of resolution.** The same law shows more of itself the larger it is run; see "Zones over N".

At 886 the dex held 132 laws in 76 term sets, 45 of them one family around S176-C11-G79 (881's and 886's notes);
dex 183 holds 289 laws in 75 term sets, 103 zones (918).

## What separates two zones: behaviour, read from the curves

Not the term set and not the couplings: what the law does. What a law does is read, for each of its eight starts,
from its probes as curves over N: the four dimensions (d_s, what a random walk feels; d_V, how balls grow; d_B, the
box dimension; d_w, how far a walk gets), and beside them the mean degree, the giant piece and the reach. Everything
else the project reads (the kind, the score, the lexicon's nearest type) is made from those.

**The phenotype (879) is the quantizer already in the code** (`observability/phenotype.py`,
`resources/catalogue/phenotype.json`): each curve from 256 described by the fewest of three forms, a constant (within
5% of its weighted mean), a power of N or a line in log N, and named in categories ("reach as N^(1/2), d near 2",
"reach as log N, an expander or a tree"). Twenty geometries of the calibration table take the forms they predict, the
exponents within 0.06. Two phenotypes are as alike as the share of categories they hold in common.

**Answered by the operator, 2026-11-27 01:55** ("What makes a neighbour alike", `docs/ROADMAP.md`): two laws are alike at N when every
curve both have **locked in** by N takes the same form, at the same value or exponent within the score's own margins,
and their starts relate the same way (the twins, empty and random, agreeing or not; the lattice starts kept, changed
or lost). A curve is locked in when its form holds over at least three sizes; one that is not yet locked in does not
count either way. More readings lock in more curves, so more readings give more structure, never less: two laws alike
at 4,096 may be told apart at 65,536, never the reverse.

**The kind** (`observability/catalogue.kind`) is a one-word summary of the same curves (made, ring, small_world,
frozen, still, rewired, moved, broken, apart, empty, full, grown): a first sort, too coarse for a zone's edge. G37, in
focus on 177, reads "made" on one of its own three seeds and "moved" on all six of its seeds' campaign; two of its
ring at 0.1 read "made". **The score is not a zone's measure either**: G37 scores 27 on its seeds, and its two
neighbours at 1e-9, the same physics on new random streams, score 7. The kind held there; the score did not.

## Zones over N

A zone is stated with the size it holds to: "Z1 at N = 16,384". Over N a zone can only split, as curves lock in; the
central law's run to the largest N is where the zone's finest description is read. **A law can be in more than one
zone** in two ways: nested (in Z1 at 4,096 and in one of Z1's parts at 65,536), and on a boundary, where its curves
sit inside the margins of two zones at once: a boundary law, marked as such, not forced into either. Where the
boundary itself lies, and what grows there, is a later question (the operator, 19:21).

## Shapes: what the probes can tell apart, and what they cannot

* **A circle from a torus**: told apart. A ring reads d near 1 and its reach grows as N; a two dimensional torus reads
  d near 2, its reach as N^(1/2) (the phenotype's known answers: the ring as N, the square and triangular lattices as
  N^(1/2)).
* **Growth**: a power of N is a geometry; log N is a small world, an expander or a tree; d_w tells normal diffusion
  (2) from a fractal's or a tree's.
* **A torus from a plane patch or a sphere**: not told apart today. All three read d near 2 and reach as N^(1/2); they
  differ in topology, the cycles that wrap around and the boundary, which no probe reads. A topology probe would be
  a new appended group (the ledger, 855): for instance the number of independent cycles a graph keeps that its
  triangles and squares do not fill, as N grows (two for a torus, none for a sphere or a disc), its known answers
  committed first on the calibration table's tori and open patches.

## How a zone is mapped (the operator's order)

1. **Study 178, clean**: the blind draw as the base load, run only when nothing else has work (885's order; since 893
   the blind ladder is a mode of its own, run only when the push list is empty and no zone has work).
2. **A dex read in becomes its own campaign** (made at 887, `operations/dex_check.py`): every law run again on its
   seeds and each chain checked like for like against the dex's (`dex.verify`); each law confirmed, denied or
   unmatched, listed on the Map page as it reads, opened like any law of the folder; nothing taken into focus before.
3. **One zone at a time, the one most likely to confirm fast** (19:49: "not the most special/unique one but the one
   most likely to confirm fast"; made at 887, `operations/zone_choice.py`): the confirmed laws of one term set with the
   most within the confirm radius (0.1) of one centre, then the larger group; controls never. In 177's dex of 19:33Z
   that is G79's family, 29 within 0.1 of S176-C12-G100, one ahead of G37's (28 of S177-C12-G1015).
4. **Its edges, as efficiently as possible, over every parameter and N** (made at 890, `operations/zone_search.py`;
   its laws judged at 4,096, the level 888 reads a dex to): judge the laws already there first, with no new run; then, per parameter, step out both ways, doubling until the behaviour changes, and halve the gap three
   times; each point judged at 4,096, and only the two points either side of an edge run to 16,384. N by the central
   law, made from the middle of the points read alike, run, and pushed to half the host's memory (since 892 it joins
   the end of the Top page's push list, which the operator orders; since 893 the N-push redoes its ladder from 64 on
   every worker until not one seed of the next size fits the host).
   Since 910 the search buys each point whole in a campaign of its own (every size to 4,096 at once, no decision
   between sizes) and reads each edge again at 16,384 by adding that size to the laws that stepped it; 179's
   confirmation, put into the zone campaign, stood three hours behind the fleet's other work.
5. **Benchmarked, before anything is automated over several zones**: for every edge, its runs, core-hours and hours;
   how often the call at 4,096 matched 16,384; the zone's ranges and its N. Each zone may behave differently; they are
   learned one by one (19:49). The ring method's run on the same law is in 177's dex: the 44 laws of G79's term set
   176's map drew, 5,280 chains, 3.2 core-hours, 78% of it at 16,384; the search is priced at 2.7 to 3.3 core-hours on
   the same centre (`docs/build_notes/BUILD890_NOTES.md`), its real figures kept in its `benchmark`.
   Since 916 a candidate zone is one settled class in one term set: only the words that hold at 4,096 and at 16,384
   name it, and its laws are named for it (`S183-Z7-G0` its central law).
   Since 916 an edge that is not where it was at 16,384 is followed one step along the steps its line ran, and
   says where it then is; what 4,096 foretold of its two laws is kept beside what 16,384 read.
   Since 915 a step is judged by the scheme in force (`observability/schemes.py`): two laws differ on a start where
   its word differs and a number both read is apart by more than its margin, so a threshold a law sits on is no
   edge.
   Since 914 the central law is pushed to 65,536 by itself (the plan's `search.confirm_to`), deeper on a press of
   the law page, which prices each size; a search buys its centre, its terms off and, on free workers, its lines
   three verdicts on at once.
6. **Then zones one after another, the dex a list of zones** (made at 891, `zone_search.ended`, `dex_check.next_zone`):
   a zone kept with its centre, members, box (each parameter's alike extent), edges, the size they held to and its
   central law, on its region in the dex; the rule asked again without the laws inside a mapped zone or near an
   unconfirmed centre, so a zone mapped once, here or in a dex read in, is not searched again; the lucky hits listed to
   revisit. Since 914 side by side: a search whose edges' runs at 16,384 are bought steps aside and the next zone
   begins, up to two aside (`search.side_by_side`).
7. **Each zone with every worker, its N by the N-push** (made at 893): the fleet in one mode at a time, the zone search
   while a zone has work, its free slots running its lines' next points ahead; a zone's central law joins the push
   list, and the N-push takes it from 64 to the last size one seed fits, at most 1,048,576 unless pushed past it (897;
   the operator, 15:47: "not auto extend beyond 1M and to stop there"), 3 seeds a rung (900; 19:52: "might as well
   stick to the usual 3"). Study 178's first push (S178-C15-G73, from 12:00Z of 2026-11-27) is the check of it, at 1,048,576.
   Since 903 the push no longer holds the whole fleet (the operator, 2026-11-28 09:43: "no need to pause the entire
   fleet just because a depth worker started"): its seeds are claimed first and the zone search runs beside it.
8. **Which zone, on paper first** (made at 903; the operator, 2026-11-28 09:43: "we just need 1 data point to probe
   around", and 09:56). Every law is read on paper (`research/degree_screen.py`): the degree its degree terms give
   every node, by how much a node, and how much its triangle and square terms weigh against that gap. Zone 1's centre
   reads shaped (degree 6 by 0.006 a node, its squares 42 times that); zone 2's set by degree (8, by 1.7 a node, its
   squares 0.008 of it); the six laws of 177's dex that grow from empty all forced to degree 2, a set of rings. A
   forced family is written down with its degree edges and never run; a family whose triangles and squares weigh
   against its degree goes first, then the larger; one law alone is a zone; P1, the lattice control, comes before any
   law of the dex, its steps within its own terms and budget. On zone 1 the paper's one degree edge agrees with the
   search: term 1 up to 1.8 times, then degree 7, where the search read its edge between 1.8 and 1.9 times; where
   the squares weigh more than the degree's gap the paper draws no edge, and zone 1's term 2 held down to 0.05 times
   though its degree terms alone would turn degree 7 at 0.56.
9. **A zone's edges are the class's, not its seeds'** (made at 904; the operator, 2026-11-28 12:08, "Fix it in
   904"). A zone is the couplings that keep one large-N structure, its kind and its curves' forms and exponents, so
   two laws are the same only when their curves agree within what their seeds can tell apart. P1's first search found
   its ten edges at 1.25% to 11%, every one on reach's slope, against a centre that read 0.954 in one campaign and
   1.048 in another on a 5% band: the seeds, not the couplings. Since 904 the centre is read where its steps are, a
   gap within twice the two curves' uncertainty from their seeds is no gap, and a power and a log are compared in the
   centre's form; P1's 44 steps were judged again from their runs.
10. **A zone found the way a universality class is** (made at 905; the operator, 2026-11-28 13:16 and 13:42). At
   rest (finite temperature) the engine samples the Boltzmann measure whatever its move mix and locality: the search
   steps the couplings and beta (every coupling scaled together, the direction a temperature moves: P1's one edge,
   between 5% and 10% up, lies along it) and checks how the chain moves once each way at 50%; a change there says the
   law is not at rest at the sizes read, not an edge. A law is inside a zone at rest by beta times each coupling. A curve that parts
   from the centre's counts only where it still parts at the largest size read (zone 1's two edges at 256 alone close
   by 1,024). A step's seeds spread twice the centre's at an edge is said beside it. 905 also judged a mapped zone's
   edges again under each new rule; 907 removed that: a zone is searched again from nothing in a fresh study.
11. **A zone read in is a question** (made at 907; the operator, 2026-11-28 14:58 to 15:35). A study that reads a
   dex keeps its regions as read and passes no law over by them; after P1 it searches each one's centre again, the
   recorded extent and edge of each line read first: a line that reads as recorded is done in two reads, one that
   moved is stepped and halved from there. Study 179 starts the zone map again this way, from 178's dex. Zero first
   (the operator, 16:08): each term switched off before any line is stepped; a term whose absence changes nothing is
   no part of the zone's core, and its line is never stepped.
12. **Keepers parked, a step judged by every start** (made at 913; the operator, 2026-11-29 08:19). The dex is
   classed before its first zone is chosen; the zones go in the order of their classes, what reads above a line from
   empty first, then the changers from sound to breaking, then the lines, one zone a class of lines; each candidate
   zone is searched once, its other laws compared with its centre from the check's readings. A step is alike when
   every one of the eight starts is in the centre's state (full, empty, kept, a line, another, dark); the curves'
   verdict is kept beside it. An edge is where a start's state changes, read again at 16,384 by the same judge. No
   line on beta, locality or the swap share. A centre that classes a keeper, as the lattice control does, is parked
   before any step. When no zone waits the blind draw runs.
13. **The dex is zones only** (made at 918; the operator, 2026-12-01 14:41). A zone is one record
   (`operations/register.py`): its class, its term set, its edges at each size, its central law, and every
   reading taken of it by its size, run here or imported. A law is a reading inside a zone; a law alone is a
   zone of one reading. A register of this host and science is read in with no law run
   again; a zone is verified here when a run reads it as the record does, to the bit or within the probes'
   tolerances; a reading that does not match is one more reading of its range. Classes are found, not named
   beforehand (`universality.found`): what the calibration cannot tell apart is one outcome, what does not settle
   is in none.
14. **To its end by itself** (made at 927, on study 183's stall; `operations/focus_step.py`,
   `operations/step_parts.py`): with a dex read in the focus takes zones and nothing else, so after the last zone
   the zoning says done as a state of its own, the push runs its laws side by side and the blind draw takes the
   other workers; a law the folder's design cannot run is said so at the start and is no zone's centre; a zone
   that ends is saved before the next is chosen; a part of the step that fails is put back, said with the line it
   failed at, and stops no other zone; a search failing for the wait's two hours is given up as unconfirmed. Study
   184 is the first to run it on a host.
15. **Next: every dex law tagged, any set compressed** (the operator, 2026-11-28 13:42 to 15:35). Each law of the dex
   gets its zone tags (inside a zone, its centre), carried through every merge; a law near a family that failed as a
   zone becomes a centre in turn; the study counts the laws tagged and says when its dex is zoned; a blind draw inside
   a mapped zone is seen before and not run, and at 99% so refused the draw turns to edges and overlaps; each zone its
   own campaign (908). Zones whose central laws read the same at the largest N, in any term set, are one class (909):
   the dex compressed to its regions, each with its shape, its centre and its law at the largest N.
