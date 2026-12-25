# A settled graph of babe, drawn another way

`research/babe_late.py` ("late") beside `research/babe_draws.py` ("draws"). Made 2026-12-25 on build 1156 with `late_phase.py`; Intel Xeon at 2.1 GHz with two shared cores, one job at a time unless a table says otherwise. The law is `a283415b`, every run is from the empty graph. Times are CPU seconds.

## What is slow, and what changed

Of the changes of a settled graph of 1,024 nodes, 97 to 99.9 in a hundred are exchanges that cost no energy (one seed, beta 4 and 5, 10 million to 1 billion sweeps). "draws" finds one by walking a path of five links and refuses 470 to 2,200 of them for each it takes. "late" draws the same exchange through the link in the middle of that path. Each such link holds a weight, a whole number told by the graph around it: what the two removed links cost, the squares the path would close, and whether another path stands beside it. It refuses 40 to 130.

The way is chosen by the graph: links of price 2 or less, and twice the nodes with more than 4 links, must be no more than one link in 25. A young graph is drawn as before, number for number.

## One run whole (`whole`), 1,024 nodes, 6 seeds

| beta | sweeps | draws | late | |
|---|---|---|---|---|
| 4 | 1 million | 0.55 | 0.66 | 0.83 times |
| 4 | 10 million | 3.26 | 3.54 | 0.92 |
| 4 | 100 million | 26.05 | 16.53 | 1.58 |
| 5 | 1 million | 0.53 | 0.60 | 0.88 |
| 5 | 10 million | 3.70 | 2.60 | 1.42 |
| 5 | 100 million | 26.83 | 10.99 | 2.44 |

**To 10 million sweeps there is nothing to gain at beta 4, and to 1 million it is a little slower at both.** To 1 billion sweeps, one seed, two jobs at once: 251.7 and 138.8 s at beta 4 (1.8 times), 225.7 and 52.1 s at beta 5 (4.3 times). Two engines make two runs of one seed, and these two at beta 5 took 4.0 and 1.3 million changes, so the last figure is that pair's and not the engine's.

4,096 nodes at beta 5, 2 seeds: 6.65 and 6.50 s to 10 million sweeps, 36.5 and 29.4 s to 100 million (1.24 times). At beta 4 a graph of 4,096 nodes had not settled after 100 million sweeps (one seed: 5 draws a change, 1.1 microseconds), and is drawn as before.

## One change of a settled graph (`settled`), microseconds and draws a change, one seed, 4 keys, the best of 3

| nodes | beta | after sweeps | draws | late |
|---|---|---|---|---|
| 256 | 4 | 10 million | 219.7 (3,724) | 44.8 (189) |
| 512 | 4 | 100 million | 334.4 (8,798) | 54.3 (270) |
| 1,024 | 4 | 100 million | 21.1 (473) | 13.3 (48) |
| 1,024 | 5 | 100 million | 102.6 (2,243) | 33.3 (134) |
| 4,096 | 5 | 100 million | 28.0 (586) | 21.3 (53) |

A draw costs about 120 nanoseconds here and 45 there, and a change 4 to 7 microseconds of keeping the weights.

## A study's run, with its points and its counts, 3 seeds, beta 4

| nodes | sweeps | phase 4 | phase 5 |
|---|---|---|---|
| 64 | 10 million | 0.29 | 0.25 |
| 256 | 10 million | 5.15 | 1.35 |
| 512 | 20 million | 7.34 | 3.69 |
| 1,024 | 30 million | 10.35 | 8.45 |

## The same law of motion

Every move of a graph, its price and its chance at a try, in both engines (`chances`): three graphs of 1,024 nodes, 31,078 to 667,443 moves, none in one engine only, no price apart, the largest relative difference of a chance 6.7e-16.

128 nodes at beta 4 to 100,000 sweeps, 3,000 seeds each (`alike`): energy +0.8 sigma apart, changes -0.3, links +0.8, anchor +0.8, squares -0.7, overlap -0.9, triangles 0.0.

## Put right after build 1160

Two mistakes were in the engine as 1160 has it. No study had asked for `gsd-quiet-phase-5`, so no recorded run was made with it.

- **An exchange across a square that is there already** (all four corners linked round) was refused too early: what it costs at the least was told too high, so it was taken less often than its chance. It is priced in full now. Found at laws of degree 2 and 3 on most graphs; at degree 4 to 7 on none of 552.
- **Two paths side by side, the middle link of one of them in a triangle**: that one was given next to no weight, so the exchange was drawn less often than it has to be taken. It has the weight of any other path beside another now. Found on 28 of 1,350 graphs of babe at 16 to 24 nodes, and on none of some 1,400 of 32 to 144 nodes.

Every move of 8,227 graphs, half of them crowded ones made at random and half from runs, of laws of degree 2 to 7, 8 to 64 nodes, beta 3.75 to 7, has the quiet engine's chance to 1e-9 of it, in this engine and in "draws". "draws" had neither mistake. (A link to a node that has eight is left out: neither engine holds a ninth.)

Time before and after, 4 seeds each, from a settled graph of babe, CPU seconds, two jobs on two shared cores: 1,024 nodes at beta 5 from 10 to 300 million sweeps 69.2 and 70.2 ("draws" 222.9); at beta 4 from 1 to 20 million 14.8 and 16.9 (17.8); 256 nodes at beta 4 from 1 to 30 million 5.6 and 5.3 (18.6). The tables above were measured before. "The same law of motion" above is of graphs of 1,024 nodes, where neither mistake showed.

## What was not run

No processor but this one: how much is gained on another is not known. No size above 4,096. No exact count of a small graph's states with this engine, since at 7 nodes the new way is hardly ever in use. No whole study.
