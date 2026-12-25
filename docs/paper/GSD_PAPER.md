# Closed surfaces from an empty graph: a local energy that grows flat tori and Klein bottles

**Working draft 2, 2026-12-25, on build 1155.** It takes the place of the first draft (build 854), which described a blind survey of such energies and what the survey did not find; that draft is kept beside this one as `NULL_MAP_DRAFT.md`. Sections 3 to 5 say what is shown so far. Section 7 lists what is being measured now and is not claimed. We ask for corrections (section 9).

Code: <https://github.com/Atyzze/GSD>. The programs and runs behind this paper are in `evidence/`; the last section says where each number comes from.

## Abstract

Take a set of nodes with no links between them, and let links appear, vanish and cross at random, favoured by an energy that sees only how many links a node has and how many squares a link lies in. We study one such energy. It has three terms, and none of them mentions a surface. We show that its lowest states are exactly the flat closed surfaces tiled by squares, that is tori and Klein bottles, one or several side by side, and we count them: on 64 nodes there are 27 tori and 5 Klein bottles in one piece. Starting with no links, at one fixed temperature and with the number of links free, 1,000 of 1,000 runs on 64 nodes and 24 of 24 on 256 nodes ended on this lowest energy, without a defect. A second program, written from the formula alone, did the same in 12 of 12 runs. The surface that has formed is not final. About once in 30 million sweeps a pair of links crosses against the energy, and by such steps many of the shapes turn into one another, tori into Klein bottles and back, while the graph stays on its lowest energy for 98% of the time or more; other shapes did not change in 3 billion sweeps. Counting also shows that several small surfaces should be more common than one large one; growth makes one all the same. The surfaces are two-dimensional and the result is shown on 64 and 256 nodes only. Most of the ingredients were known. What we have not found in earlier work is the whole road in one run, from no links to a perfect closed surface with nothing held fixed but the number of nodes and the temperature.

## 1. The question, and what is added

Can a rule that sees only the neighbourhood of a node make a whole space? The question has a history. In quantum graphity every pair of nodes has a link that can be on or off, and an energy on the number of links and on loops is meant to have a lattice as its lowest state [1]. Others wrote energies whose low-temperature graphs are surfaces of triangles [2, 3], or pieces of square lattice on graphs with a fixed number of links a node [4, 5]. Section 8 sets these beside our work.

This paper is about one energy and what it does. It adds four things:

1. **The lowest states, exactly**: a short proof that they are the flat closed surfaces of squares and nothing else, for a whole region of weights, with a count of every shape (section 3).
2. **Growth from nothing**: from a graph with no links, with the number of links free and one fixed temperature, every run at 64 nodes and at 256 reaches a lowest state with no defect left (section 4).
3. **What happens after**: how long a finished surface stays as it is, by calculation and by measurement, and which surfaces turn into others that share their energy (section 5).
4. **A gap between growth and balance**: growth nearly always makes one surface, though by the count several smaller ones are the more common state (sections 3.4 and 5.3).

## 2. The model

### 2.1 The energy

For a graph $G$ on $n$ nodes, without loops or double links,

$$H(G) \;=\; 5\sum_{v}(d_v-4)^2 \;-\; 6\,\square(G) \;+\; \sum_{\ell}\tfrac{1}{2}s_\ell(s_\ell-1).$$

Here $d_v$ is the number of links of node $v$; $\square(G)$ is the number of squares without a diagonal (four nodes joined in a ring and by no other link); and $s_\ell$ is the number of squares, with or without a diagonal, that link $\ell$ lies in. In words: every node wants four links, every open square is rewarded, and squares that share a link cost a little.

Only the product of the energy and the inverse temperature matters, so weights (5, −6, 1) at $\beta=4$ are the same model as (5/3, −2, 1/3) at $\beta=12$. In the project this law has the name `a283415b`.

The rule is told something: that a node has four links and, through the weights, that a link does best in two squares. It is not told that the squares should join into a sheet, that the sheet should close, how large it should be, or which surface it should be.

### 2.2 The moves

One *try* is one of three proposals:

- **add**, 42.5%: pick two nodes at random and, if they are not linked, link them;
- **remove**, 42.5%: pick a link at random and take it out;
- **cross**, 15%: pick two links $a$–$b$ and $c$–$d$ at random and join $a$–$c$ and $b$–$d$, or $a$–$d$ and $b$–$c$, instead.

A proposal that changes the energy by $\Delta$ is accepted with the Metropolis–Hastings probability [6, 7]: $\min(1,e^{-\beta\Delta})$ for a crossing, $\min(1,e^{-\beta\Delta}\,P/(E+1))$ for an addition and $\min(1,e^{-\beta\Delta}\,E/P)$ for a removal, with $E$ the number of links before the move and $P=n(n-1)/2$. In the long run the process visits every labelled graph on $n$ nodes in proportion to $e^{-\beta H}$. A *sweep* is $n$ tries. Everything below is at $\beta=4$, a temperature of 1/4, unless it says otherwise. The number of links, the number of links of a node and the number of pieces are all free.

### 2.3 The programs

The project's engines skip the refused tries and draw the waiting time in their place, which leaves the odds as they are and makes long runs cheap. They were checked against the exact distribution on graphs of 4, 5 and 7 nodes. For this paper we also wrote `from_scratch.py`, a plain simulator of about 130 lines of C that shares no code with the project and was given only the formula and the moves of this section (4.4).

## 3. The lowest states, exactly

### 3.1 What they are

**Proposition.** *For every graph on $n$ nodes $H\ge-4n$. Equality holds exactly when every node has four links, every link lies in exactly two squares, and no square has a diagonal. Every such graph is a set of separate closed surfaces tiled by squares, four around every node, and each of these surfaces is a torus or a Klein bottle.*

*Proof.* A square has four links, so its reward can be shared among them: a link $\ell$ on $t_\ell$ open squares gets $-6t_\ell/4$. Since $t_\ell\le s_\ell$, link $\ell$ costs at least $g(s_\ell)$ with $g(s)=-\tfrac{3}{2}s+\tfrac12 s(s-1)$. The values $g(0),g(1),g(2),g(3)$ are $0,-\tfrac32,-2,-\tfrac32$ and $g$ rises from there, so a link costs at least $-2$, and exactly $-2$ only if it lies in two squares, both open. Half of each link belongs to each of its ends, so $H\ge\sum_v\big(5(d_v-4)^2-d_v\big)$. For whole numbers $d$ the bracket is least at $d=4$, where it is $-4$; at 3 and 5 it is $2$ and $0$. That gives the bound and the conditions for equality.

Now take such a graph and a node $v$. Call two links of $v$ *paired* once for each square that contains both. Each of the four links is in two squares, so it is paired twice. The pairs form either one ring through all four links or two double pairs. Suppose links $va$ and $vb$ are paired twice, through squares $vawb$ and $vaw'b$. Then $awbw'$ is a square too, and at $a$ the three links to $v$, $w$ and $w'$ are paired with one another, which uses up both squares of each. The fourth link of $a$ lies in two squares and would have to be paired with one of these three, which is impossible. So the four squares at every node form one ring around it, and the squares glue into a closed surface without a boundary. A piece with $m$ nodes has $2m$ links and $m$ squares, so its Euler number is $m-2m+m=0$: it is a torus or a Klein bottle. $\blacksquare$

Connected graphs that look like the square grid around every node have been classified before, as *locally grid graphs* [8, 9]. What is ours is that this energy has them as its lowest states, with nothing beside them but unions, and a few narrow tubes only three links around, whose rings of three are triangles.

### 3.2 For which weights

With weights $a$ for the degree term, $-b$ for open squares and $c$ for the overlap, the same proof goes through whenever

$$4c<b<8c\qquad\text{and}\qquad a>\frac b4-\frac c2 ,$$

and the lowest energy is then $-(b-2c)$ a node. Our weights (5, 6, 1) lie well inside. So the lowest states belong to a region of rules and not to one lucky choice. Over how much of this region the surfaces also *grow* is being measured (section 7).

### 3.3 How many there are

All lowest states have the same energy, so in balance every labelled one is equally likely, at any temperature. How often a *shape* appears then depends only on its symmetries: a shape with $k$ symmetries has $n!/k$ labelled copies. The more symmetric a shape is, the rarer.

A surface in one piece is the infinite square grid folded up. For a torus the folds are the $\sigma(n)$ sublattices of index $n$; each one that leaves no unwanted square or diagonal adds $n!/8n$ labelled graphs. For a Klein bottle there are two families, with the glide along the grid and with the glide across its diagonals; their symmetries are $8a$ (or $4a$ where the other side is odd) and $4a$, with $a$ the length of the glide. We checked this rule against a count that lists every shape and finds its symmetries by brute force: 37 sizes, none apart (`count_sheets.py check`).

| nodes | ways to fold a torus | different tori | different Klein bottles | Klein bottles' share |
|---|---|---|---|---|
| 64 | 99 | 27 | 5 | 36% |
| 256 | 483 | not listed | 11 | 38% |

The plain 8 by 8 torus, the one that is usually drawn, has 512 symmetries, the most of all 32 shapes on 64 nodes, and is therefore the least likely: 0.65% of all surfaces in one piece.

### 3.4 One surface or several

Nothing in the energy prefers one large surface to several small ones: both cost $-4$ a node. Counting labelled graphs with every number of pieces gives

| nodes | one | two | three | four | five | six | seven or more |
|---|---|---|---|---|---|---|---|
| 64 | 28.5% | 58.8% | 12.5% | 0.2% | 0 | 0 | 0 |
| 256 | 0.1% | 1.4% | 9.6% | 26.3% | 33.1% | 21.0% | 8.5% |

So in balance a graph of 256 nodes would most often be about five small surfaces. This is a limit on what any energy of this kind can do. Terms that see only a neighbourhood cannot tell a large flat surface from a small one, and counting then favours many small ones. If one large surface forms, something other than balance made it.

We tested the count where the process can reach every shape: on 18 nodes at $\beta=1.4$, where surfaces melt and form again all the time. In 12 runs of 4 million sweeps all nine shapes of one piece took the shares that the count gives, each within 1.7 standard errors. The only other state, two surfaces of nine nodes each, should have been seen about once in our 2,699 looks and was not.

## 4. Growth from nothing

### 4.1 64 nodes

We ran 1,000 seeds from the graph with no links. **All 1,000 reached the lowest energy.** 995 ended as one surface and 5 as two.

| | |
|---|---|
| ended on the lowest energy | 1,000 of 1,000 |
| one torus | 792 |
| one Klein bottle | 203 |
| two surfaces | 5 |
| sweeps to get there, middle run | 2.9 million |
| nine in ten by | 22 million |
| the slowest | 205 million |

With 1,000 successes and no failure, the chance of a failure is below 0.3% at 95% confidence.

### 4.2 256 nodes

24 of 24 new seeds reached the lowest energy. 20 ended as one torus, 3 as one Klein bottle and one as two tori side by side, of 210 and 46 nodes. The middle run needed 439 million sweeps and the slowest 1.6 billion. Four times the nodes took about 150 times as many sweeps.

![One run on 256 nodes](figures/growth.png)

**Figure 1.** One run on 256 nodes. Each picture places the nodes so that distances follow the number of links between them. Links come first: after 100 sweeps the graph has 517 links, five more than the finished surface, but is a tangle. Squares follow slowly, and the last defects take most of the time.

Figure 1 shows the course that all runs share. The number of links settles within about a hundred sweeps. The energy then falls ever more slowly, from −3.07 a node after a thousand sweeps to −3.79 after a million and −3.94 after 300 million, and the surface is complete after 364 million.

### 4.3 From other starts

A study of the project (204) ran the same energy from eight starts, three seeds each.

| start | 64 nodes | 256 nodes |
|---|---|---|
| no links | 3 of 3, three tori | 3 of 3, one torus and two Klein bottles |
| random links | 3 of 3, three tori | 3 of 3, one torus and two Klein bottles |
| five other lattices | 15 of 15 | 15 of 15, five of them as two or three surfaces |
| the square torus | is one already | is one already |

All 42 runs that did not begin on a lowest state ended on one. The square torus is a check, not a result: it begins at the lowest energy.

### 4.4 A second program, and what is needed

`from_scratch.py` was given the formula of section 2 and nothing else. From no links on 64 nodes **12 of 12 runs** closed, into 9 tori and 3 Klein bottles, in 0.4 to 34 million sweeps. Its energy agrees with the project's on 300 of 300 random graphs, and the project's reader of surfaces gives all 12 the same names.

The same program with something taken away:

| change | runs | result |
|---|---|---|
| none | 12 | 12 closed surfaces |
| no reward for squares | 2, 3 million sweeps each | none; 7 and 16 squares in place of 64 |
| twice as warm ($\beta=2$) | 2, 3 million sweeps each | none; 51 and 54 squares |
| zero temperature | 20, 3 million sweeps each | none; all stuck, at −3.5 to −3.8 a node |
| a crossing replaced by moving one link anywhere | 2, 40 million sweeps each | none; stuck at −3.2 and −3.4 a node |

Two things stand out. **The temperature is needed.** Without uphill moves every run froze within about half a million sweeps, a few defects short of a surface; a little heat is what lets them heal. **The crossing move seems to be needed too.** Its place is easy to see: near a finished surface every node already has its four links, and a crossing is the only one of the three moves that leaves that so. But apart from the zero-temperature row these controls are two runs each. They say what failed within the time given, not what could never work.

![Twelve runs of the second program, and how long the project's runs took](figures/descent.png)

**Figure 2.** (a) The energy of the 12 runs of the second program, from no links to the lowest energy; dotted, two runs that move one link anywhere in place of crossing two. (b) The share of the project's runs from no links that have reached the lowest energy, by sweeps, on 64 and 256 nodes.

## 5. After the surface has closed

### 5.1 How long it stays as it is

At zero temperature a finished surface stays for ever: on each of the 32 shapes of 64 nodes, and on the 16 by 16 torus, every single move costs energy (at least 2 on the narrowest Klein bottle, 3 on the narrowest tori, 4 on the others).

At a temperature above zero it does not. On a torus that is wide enough the cheapest move is to cross two neighbouring links; it costs 4 and there are $8n$ ways to do it. With a share $s$ of crossings the waiting time for the first one is

$$W=\frac{e^{4\beta}}{2s}\cdot\frac{2n-1}{2n}\ \text{sweeps},$$

which hardly depends on the size. At $\beta=4$ and $s=0.15$ this is 29.4 million sweeps on 64 nodes and 29.6 million on 256. In 28 runs that began on the plain square torus the first change came after 27.6 million sweeps on average on 64 nodes (20 runs) and 27.1 million on 256 (8 runs). It also says how to make a surface last: at $\beta=7$ the wait is about 5 million million sweeps.

### 5.2 Many shapes change, some hardly do

Most first steps are undone. Some are not, and then the graph comes back to the lowest energy as another surface.

**From the plain square torus.** All 28 runs that began there had become a different surface within 4.2 billion sweeps, after 66 million sweeps in the middle run on 64 nodes and 170 million on 256. In all 28 the first other surface was a Klein bottle, and none was the plain square at the end.

**From every shape.** The plain square turns out to be one of the most restless. We started twice from each of the 32 shapes on 64 nodes and followed each run for 3 billion sweeps. In 49 of the 64 runs the surface changed; 26 shapes changed at least once and 6 did not. What goes with it is how soon a straight line on the surface meets itself, where a straight line enters a node by one link and leaves by the opposite one:

| steps until the shortest straight line closes | 8 | 16 | 32 | 64 |
|---|---|---|---|---|
| shapes | 8 | 8 | 10 | 6 |
| runs in which the surface changed | 16 of 16 | 15 of 16 | 11 of 20 | 7 of 12 |

A reading that fits is that one crossing leaves two faults, and that a new surface results when they travel round such a line and meet from the other side, which is sooner done where the way round is short. We saw this pattern after the runs and have not tested the reading.

**After growing.** Of 11 surfaces grown from no links and followed for 20 billion sweeps, eight changed their name or width 21 to 70 times, one changed once, and two never did (figure 3).

None of them went far. Every one of these 103 runs spent at least 98% of its sweeps exactly on the lowest energy, none was seen more than 13 above it, and in none did the number of surfaces change.

![Which finished surfaces change](figures/wander.png)

**Figure 3.** (a) 11 surfaces of 64 nodes grown from no links, followed for 20 billion sweeps after they closed; each row is one run, with the number of changes at its left. (b) Sweeps until the first change of shape, for two runs from each of the 32 shapes, by the length of the shortest closed straight line. Open triangles: no change within 3 billion sweeps (dashed line).

So two things have to be kept apart. *That* the graph is a closed flat surface is as stable as anything can be at this temperature. *Which* surface it is, often is not. A run that "ended as a torus" was a torus when we stopped looking.

### 5.3 Growth against the count

Section 3.3 says how often each shape should be seen in balance. Growth does not follow it.

| shape on 64 nodes | different shapes | by the count | first formed, 995 runs | 11 followed runs, share of time |
|---|---|---|---|---|
| Klein bottle, 8 steps round | 4 | 25.8% | 15.5% | 26% ± 6 |
| torus, 8 steps round | 12 | 25.2% | 26.6% | 30% ± 7 |
| torus, 10 steps round | 4 | 10.3% | 13.3% | 3% ± 2 |
| Klein bottle, 5 steps round | 1 | 10.3% | 4.9% | 8% ± 2 |
| torus, 6 steps round | 3 | 7.7% | 9.8% | 2% ± 1 |
| torus, 7 steps round | 3 | 7.7% | 13.9% | 15% ± 9 |
| torus, 5 steps round | 2 | 5.2% | 4.3% | 6% ± 6 |
| torus, 9 steps round | 2 | 5.2% | 9.0% | 1% ± 0 |
| torus, 11 steps round | 1 | 2.6% | 2.6% | 9% ± 9 |

Klein bottles are 20% of the surfaces that first form and should be 36%. The followed runs come closer, with 34% ± 7 of their time, but this is not yet a test of the count: some shapes hardly move, so 20 billion sweeps do not bring them into balance. The test on 18 nodes (section 3.4) is the clean one.

The gap is far wider in the number of surfaces. By the count, 71% of graphs on 64 nodes and 99.9% on 256 should be two surfaces or more. We found 5 in 1,000 and one in 24. Growth starts from one connected tangle, and a finished surface cannot easily be cut in two: crossing two links that are far apart costs 10, which at this temperature happens about once in $4\times10^{16}$ sweeps. So the single large surface is a result of how it grew and not of what the energy prefers.

## 6. Size and temperature

**Larger graphs are not shown.** On 1,024 nodes at $\beta=4$ one run from no links levelled off at −3.71 a node. At $\beta=5$ one came to −3.995, a single fault above a closed surface, after $1.2\times10^{11}$ sweeps, and was still running. A surface put there at $\beta=4$ stayed near its energy (−3.996 a node) over $9\times10^9$ sweeps. These are single runs made to plan a study, not findings.

**Why size should matter.** A fault costs the same on any size, but a larger graph has more places for one and many more ways to be disordered. Compare a finished surface with a graph in which every node has four links placed at random, which has an energy near zero. There are about $\exp(n\ln n-1.4\,n)$ times more such graphs, up to smaller factors, and each is $e^{-4\beta n}$ times as likely. On 64 nodes the disordered graphs together are about $10^{370}$ times less likely than the surfaces, but at $\beta=4$ they would win from some 36 million nodes on. This is a rough count and at best an upper limit, since graphs that are partly ordered are left out. It means that no fixed temperature serves for every size: the cold needed grows at least as $\tfrac14\ln n$. Chen and Plotkin found the same trend in their model of triangles, where the transition moves towards zero temperature as the graph grows [3].

## 7. What is being measured and is not claimed here

| question | what would settle it | where it stands |
|---|---|---|
| Which temperature is best, and between which limits do surfaces form? | seeds from no links over a range of $\beta$, held or cooled along the run, at each size | under way: studies 203 and 204, and a search of its own (pull request 207) |
| How far can each weight, and the share of each move, be turned before surfaces stop forming? Does the limit fall on the lines of section 3.2? | study 203: each parameter moved by itself until the surfaces are lost, at 64 and then 256 nodes | under way |
| Do surfaces grow on 1,024 and 4,096 nodes when it is colder? | study 204: six temperatures, four seeds a start, its bars committed beforehand | under way |
| Can the same recipe grow a space of three dimensions? Six links a node and four squares a link has the cubic lattice at −24 a node | runs from no links that end on the lowest energy, and a proof of what the lowest states are | not shown: 11 short runs on 64 nodes came to 97% of that energy at best |
| Do sheets of triangles grow as well? | as above | a law made by hand from this one (`ad81c988`) ends on closed sheets of triangles on 64 nodes in 30 of 30 seeds with added moves, and in 28 of 30 in five minutes without; to be written up apart |

Nothing in this table is used in sections 3 to 5.

## 8. Where this stands beside earlier work

| work | what is held fixed | starts from | what forms |
|---|---|---|---|
| Quantum graphity, 2008 [1] | nodes | no growth run in the part we read | a honeycomb lattice as a candidate for the lowest state |
| Conrady, 2011 [2] | nodes and links | separate links, in its test runs | closed surfaces of triangles with singular points; not orientable at the lowest temperature |
| Chen and Plotkin, 2013 [3] | nodes and links | a random graph | surfaces of triangles that are nearly whole, with handles and defects |
| Wilkinson and Greentree, 2015 [10] | nodes | **no links** | at no temperature, one link at a time: small separate pieces, no lattice |
| Kelly, Trugenberger and Biancalana, 2019 [4] | links a node, and no two short cycles share more than a link | random regular graphs | pieces of flat lattice, up to defects |
| Kelly, Trugenberger and Biancalana, 2021 [11] | three links a node | not stated in the part we read | rings: **every run** on 100 to 1,000 nodes ended as a prism graph or, for other sizes, a Möbius ladder |
| Akara-pipattana, Chotibut and Evnin, 2021 [12] | nodes | **no links**, or random | many squares, cubes and patches of lattice; no closed surface reported |
| Trugenberger, 2023 [5] | four links a node | a random regular graph | the torus is the lowest state; runs do not always reach it exactly |
| **this paper** | nodes | **no links**, random links, lattices | closed surfaces of squares without a defect, in every run on 64 and 256 nodes |

**The closest work** is that of Kelly, Trugenberger and Biancalana. Their energy comes from a discrete curvature, ours from three counts, but both reward squares and both have flat lattices as lowest states. In one dimension lower they already saw every run end on a perfect closed form, of a two-sided and a one-sided kind, as we see here for surfaces [11]. For four links a node they report that the torus is the lowest state and that runs from a random graph do not always arrive [4, 5].

**What is not new**: the question; an energy on graphs whose lowest state is a lattice; the torus as that state; starting with no links; one-sided surfaces from such models; the classification of graphs that look like the square grid everywhere; and the moves.

**What we have not found elsewhere** is a run, or a set of runs, that begins with no links, holds neither the number of links nor the links of a node, keeps one temperature, and ends on a closed surface without a defect; and, with it, the count of all lowest states, the test of that count, and the measurement of how finished surfaces turn into one another. The papers above were read through summaries of their text (see "How the papers were read"), so this sentence is the first one a reader should try to prove wrong.

**Other roads to geometry in networks** do not minimise an energy. Growing simplicial complexes by gluing pieces under a simple rule gives chains, higher-dimensional manifolds or scale-free networks [13]. Farr and Fink grow triangulations of a sphere whose topology is given at the start and ask when they look like a plane [14]. In causal dynamical triangulations a four-dimensional universe appears from a sum over triangulations whose building blocks and layering are given [15]. Energies that reward small patterns are also known in the statistics of networks, where they often collapse into nearly empty or nearly full graphs [16]; the overlap term is what prevents that here, by making a third square on a link cost more than it brings.

## 9. How the rule was found, what it does not show, and what we ask

**It was put in by hand.** This energy was written in September 2026 as a test with a known answer: its lowest state had been worked out, and the question was whether the project's instruments would recognise it. For three months the record said that runs from no links do not get there. They reached 82% to 83% of the lowest energy on 256 nodes after 4,000 sweeps, and at best 83% on 1,024 after 25,000, even when cooled. That was a statement about time: the same rule closes on 256 nodes after hundreds of millions of sweeps.

**A blind search had not found one.** The project also draws energies at random. Among 10,000 of them (study 193), every one that grew anything from no links or random links grew something close to a line, and none a surface. That is what the odds say. About one valid draw in 1.4 million has the lowest states of section 3 with the same kinds of terms and is cold enough, and none of the 199,500 laws that the project's blind designs from 169 to 193 name is among them. Those surveys also ran for far fewer sweeps than a surface needs, so they could not have seen one close.

**What this paper does not show.**

- Nothing above 256 nodes, and no other temperature or weights than those named.
- No space of three dimensions. A torus and a Klein bottle are surfaces, however they are drawn.
- Not that a rule *chooses* one large space. The count of section 3.4 says that this one does not.
- Nothing about physical space. The model has no time, no matter and no reason to be true of nature.
- No check by anyone outside the project. The second program was written by the same AI system that helped to build the first.

**What we ask of readers.**

1. Is there earlier work that goes from no links to a perfect closed surface with the number of links free?
2. Is the count of section 3.3 already in the literature for Klein bottles?
3. Is there a local term that would favour one large surface over several small ones?
4. Will you run `evidence/from_scratch.py`? It needs Python 3 and gcc, and its first run closes in a few seconds.

## Methods and reproduction

| what | command, in `docs/paper/evidence/` |
|---|---|
| the count of section 3 | `python3 count_sheets.py 64`, `python3 count_sheets.py check` |
| the count tested on 18 nodes (3.4) | `python3 count_on_18_nodes.py` |
| the second program (4.4) | `python3 from_scratch.py 12` |
| what is needed (4.4) | `python3 controls.py` |
| growth with the project's engines (4.1, 4.2) | `python3 grow_and_follow.py 64 10000 1000 0 120`, `python3 grow_and_follow.py 256 30000 24 0 900` |
| what every single move costs (5.1) | `python3 every_move_costs.py` |
| starting from the plain square (5.1, 5.2) | `python3 from_the_square.py 8 1 20 4194304000`, `python3 from_the_square.py 16 1 8 4194304000` |
| following grown surfaces (5.2, 5.3) | `python3 grow_and_follow.py 64 20000 11 2e10 120` |
| starting from every shape (5.2) | `python3 from_every_shape.py 3e9 1 2` |

A run counts as arrived when its energy is exactly $-4n$; the surface is then read from the list of links alone, by a program that counts nodes, links and squares, walks around every node, and tells whether left stays left. The seeds of sections 4.1, 4.2 and 5.2 were used for nothing before. No criterion was committed before these runs, unlike in the project's studies, so they are to be read as measurements and not as tests passed.

**How this was made.** The project is run by its operator, Atyzze, who set the question and directs the work. The code, the runs, the proofs and this text were made with Claude, an AI system by Anthropic, in sessions under their direction. The proofs have been read by no mathematician.

**How the papers were read.** The accounts in section 8 come from summaries that a program made of the papers' texts, not from the texts. References marked † were seen only as an abstract, a search result or part of the paper. Every one has to be read in full before this draft is submitted anywhere.

## References

1. T. Konopka, F. Markopoulou, S. Severini, *Quantum graphity: a model of emergent locality*, Phys. Rev. D 77, 104029 (2008), [doi:10.1103/PhysRevD.77.104029](https://doi.org/10.1103/PhysRevD.77.104029). †
2. F. Conrady, *Space as a low-temperature regime of graphs*, J. Stat. Phys. 142, 898–917 (2011), [doi:10.1007/s10955-011-0135-9](https://doi.org/10.1007/s10955-011-0135-9).
3. S. Chen, S. S. Plotkin, *Statistical mechanics of graph models and their implications for emergent spacetime manifolds*, Phys. Rev. D 87, 084011 (2013), [doi:10.1103/PhysRevD.87.084011](https://doi.org/10.1103/PhysRevD.87.084011).
4. C. Kelly, C. A. Trugenberger, F. Biancalana, *Self-assembly of geometric space from random graphs*, Class. Quantum Grav. 36, 125012 (2019), [doi:10.1088/1361-6382/ab1c7d](https://doi.org/10.1088/1361-6382/ab1c7d).
5. C. A. Trugenberger, *Combinatorial quantum gravity and emergent 3D quantum behaviour*, Universe 9, 499 (2023), [doi:10.3390/universe9120499](https://doi.org/10.3390/universe9120499).
6. N. Metropolis, A. W. Rosenbluth, M. N. Rosenbluth, A. H. Teller, E. Teller, *Equation of state calculations by fast computing machines*, J. Chem. Phys. 21, 1087–1092 (1953), [doi:10.1063/1.1699114](https://doi.org/10.1063/1.1699114). †
7. W. K. Hastings, *Monte Carlo sampling methods using Markov chains and their applications*, Biometrika 57, 97–109 (1970), [doi:10.1093/biomet/57.1.97](https://doi.org/10.1093/biomet/57.1.97). †
8. A. Márquez, A. de Mier, M. Noy, M. P. Revuelta, *Locally grid graphs: classification and Tutte uniqueness*, Discrete Math. 266, 327–352 (2003), [doi:10.1016/S0012-365X(02)00818-X](https://doi.org/10.1016/S0012-365X%2802%2900818-X). †
9. C. Thomassen, *Tilings of the torus and the Klein bottle and vertex-transitive graphs on a fixed surface*, Trans. Amer. Math. Soc. 323, 605–635 (1991), [doi:10.1090/S0002-9947-1991-1040045-3](https://doi.org/10.1090/S0002-9947-1991-1040045-3). †
10. S. A. Wilkinson, A. D. Greentree, *Geometrogenesis under quantum graphity: problems with the ripening universe*, Phys. Rev. D 92, 084007 (2015), [doi:10.1103/PhysRevD.92.084007](https://doi.org/10.1103/PhysRevD.92.084007).
11. C. Kelly, C. Trugenberger, F. Biancalana, *Emergence of the circle in a statistical model of random cubic graphs*, Class. Quantum Grav. 38, 075008 (2021), [doi:10.1088/1361-6382/abe2d8](https://doi.org/10.1088/1361-6382/abe2d8). †
12. P. Akara-pipattana, T. Chotibut, O. Evnin, *The birth of geometry in exponential random graphs*, J. Phys. A 54, 425001 (2021), [doi:10.1088/1751-8121/ac2474](https://doi.org/10.1088/1751-8121/ac2474).
13. G. Bianconi, C. Rahmede, *Network geometry with flavor: from complexity to quantum geometry*, Phys. Rev. E 93, 032315 (2016), [doi:10.1103/PhysRevE.93.032315](https://doi.org/10.1103/PhysRevE.93.032315). †
14. R. S. Farr, T. M. A. Fink, *Phase transition creates the geometry of the continuum from discrete space*, Phys. Rev. E 100, 022308 (2019), [doi:10.1103/PhysRevE.100.022308](https://doi.org/10.1103/PhysRevE.100.022308). †
15. J. Ambjørn, J. Jurkiewicz, R. Loll, *Emergence of a 4D world from causal quantum gravity*, Phys. Rev. Lett. 93, 131301 (2004), [doi:10.1103/PhysRevLett.93.131301](https://doi.org/10.1103/PhysRevLett.93.131301). †
16. S. Chatterjee, P. Diaconis, *Estimating and understanding exponential random graph models*, Ann. Statist. 41, 2428–2461 (2013), [doi:10.1214/13-AOS1155](https://doi.org/10.1214/13-AOS1155). †

## Where each number comes from

| section | source |
|---|---|
| 3.3, 3.4 | `evidence/count_sheets.py` |
| 3.4, the test on 18 nodes | `evidence/controls.json`, made by `evidence/count_on_18_nodes.py` |
| 4.1, 4.2, 5.2, 5.3 | `evidence/runs.json`, made by `evidence/grow_and_follow.py` and `evidence/from_every_shape.py` on build 1155 |
| 4.3 | the operator's export of law `a283415b`, study 204, build 1153, seeds 4 to 6; 28 of its runs were made again from the law's file alone and came out the same |
| 4.4 | `evidence/from_scratch.py`, seeds 101 to 112; its controls, seeds 101, 102, 201, 202 and 301 to 320 (`evidence/controls.json`) |
| 5.1, 5.2 | `evidence/planted.json`: 28 runs from the plain square torus, 4,194,304,000 sweeps each, made by `evidence/from_the_square.py`; the cost of every move, `evidence/every_move_costs.py` |
| 6 | `docs/build_notes/BUILD1152_NOTES.md` and `BUILD1154_NOTES.md`; the rough count, this paper |
| 7, three dimensions and triangles | single short runs of 2026-12-25; `docs/readings/race_1_judged.md` and `race_2_judged.md` |
| 9, the old "no" | `NULL_MAP_DRAFT.md`, section 6, and `docs/readings/reach_geometry_1_judged.md` |
| 9, the blind search | `docs/WHERE_WE_ARE.md`; the odds and the replay of the designs' seeds, `evidence/README.md` |
