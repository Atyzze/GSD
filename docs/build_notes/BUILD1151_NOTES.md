**Type: what the operator starts goes first, one run can be paused by hand, unfinished work moves to another folder, and `a283415b` has an engine of its own at 1,024 nodes. No run, reading or class moves: only which run goes when, and how fast.**

# Build 1151: your work first, nothing lost at a stop, and babe at 1,024 nodes

The operator, 2026-12-25 01:00: "I want everything merged and this list empty and at least 1 new build waiting for me that has all the new goodies in it"; 2026-12-24 23:34: "is there no way to get benefits at 1024 then?". On top of 1150 this takes in the pull requests that were left: 169, 176, 179, 181 and 186.

## An engine for `a283415b` above 256 nodes (186)

It knows one law, `a283415b`, and those that differ from it only in what a node's links cost, colder than beta 3.75. After a change it weighs only what stands near it, where the quiet engine goes over the whole graph.

| a change, one sandbox core | quiet engine | this engine |
|---|---|---|
| N=1,024, after 1,000 sweeps | 20.8 to 25.1 ms | 0.36 ms |
| N=1,024, after 64,000 sweeps | 13.6 to 17.3 ms | 0.29 ms |

- **It switches itself on** for graphs of 257 to 1,024 nodes, in any study that has the quiet phase (201 to 203): the same runs to the last bit. As with the sheet engine, each run makes its first 24 changes with both and says so if they are apart.
- **Checked by whoever merges**: 61 runs on draws of its own, 260 to 1,024 nodes, 17,856 changes, none apart (453 s with the quiet engine, 11 s with this one).
- **One fault found so and mended**: after 262,144 changes in one go a counter ran over and the run went astray, which the first 24 changes cannot show. It is tested now, and a run of more than 500,000 changes at 1,024 nodes stands where a fresh count puts it.
- **What it does not make faster**: how many changes a graph needs. At N=256 a run of `a283415b` takes some 100,000 to 900,000 and at 64 a few thousand, so at 1,024 count on many hours a seed still.
- **Beside it, used by nothing yet**: `research/babe_draws.py`, with random numbers of its own, at any size: 35 microseconds a change at 1,024 nodes in a trial here, 1 to 2 at 4,096 while the graph is still busy. It needs its proof (the same chances for every move) and a study that asks for it. Its session goes on.

## Your work first (pull request 176)

- **The newest thing you start goes before everything else**: a press, a law you push, a file you put into `import/`. With no worker free, what you did not start gives its place first, then the oldest of what you did. Each run is saved where it stands and goes on later. In the trial a new press had its workers after 4 to 14 seconds.
- **The runs of one press take turns of fifteen minutes** when there are more of them than workers.
- **One run can be paused, gone on with or ended by hand**: the three buttons on a run's page (1150) work now. A paused run stays paused over a stop.
- **The search for how far a law can go counts as your file's work**, and goes before the other runs of that file.

## The blob (181)

At every stop and every pause the folder writes `export/blob_<study>_<time>.zip`: each run that has not ended, with the state it goes on from. Put it into the `import/` of another folder, on this build or a later one, and every run goes on from the very move it was saved at. In the trial 29 of 29 moved runs ended exactly as the same runs never stopped. A stop takes about a second longer. The System page names the newest file.

Not in it: the push list, and what is known so far of how far a law can go. That search begins again in a new folder (it keeps the runs the blob brings), so leave 203 in its own folder and lay a new build over it.

## Fewer changes for the same end (179): two races read

Thirty seeds of each law at N=64, from nothing to the lowest energy, 300 s of a core at most. Each rule was committed before its seeds ran (`race_1_criterion.json`, `race_2_criterion.json`).

| way | `a283415b`, middle seed | `ad81c988`, the law of triangles |
|---|---|---|
| the quiet engine | 6.0 s | 12 of 30 came there |
| **the sheet engine** (in use since 1149) | **0.23 s** | 28 of 30, middle 23 s |
| the same, back and forth worked out in one | 0.16 s, no difference shown | 29 of 30, 23 s |
| a move that turns a link in its sheet | 17 s | 21 of 30, 18 s |
| copies at several temperatures that trade places | 4.0 s | none |
| both of these | 27 s | **30 of 30, middle 6.2 s** |

For `a283415b` nothing beats the sheet engine: 26 times the quiet one. For the operator's own `ad81c988` turning links and trading temperatures together is 3.8 times sooner still, and every seed came there. Such a way keeps where a law ends, not how long it takes, so it may be used to find ends and never to say how fast. Nothing in the fleet uses it yet.

## The fixed-link model beside the lattice law (169), not run

Its programs and six predictions are in the tree. The race needs about four core hours and the operator's word.

## Verification

6035 passed in 6461.16s (3 lanes at once); the capacity lane, alone after it: 6 passed in 186.32s (0:03:06)
