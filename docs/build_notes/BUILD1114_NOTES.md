**Type: the film's standard made procedural: documents and the two reference scripts beside the film's file; nothing a run records, claims, scores or decides changes.**

# Build 1114: one standard for every film

On the operator's words of 2026-12-20 15:47 ("the last one is MUCH better, makes the previous one look like a joke :P", "it also makes the
final x10 slow down not needed") and 15:49 ("standerize it so that later I request the same but now from a different law and different start
and different size and perhaps different move mix, it generates the same video procedurally from the new data from the new sim").

- `docs/roadmap/pictures/the_first_film_replay.py.txt` and `the_first_film_render.py.txt` now make the third cut from any law's spec, size,
  seed and start: the replay reads the chain's edges and its own running energy at stages spaced evenly in the logarithm of the sweeps and
  writes the header from the law page's code (`law_code.name`, `overview.law_label`, the page's rows, `degree_screen.screen`); the render lays
  out each stage until it settles, cuts where less than half the edges are kept, and encodes the film. Tried here on law C9 334e~03cad673~cdca
  from empty at N=256 on seed 15 (1,920 sweeps, 120 stages, 260 edges at the end, 810 frames). They are text beside the film's file, not the
  tree's code; 1115 makes them its tool, through the worker's path.
- The film's file says why the second cut jittered in its last tenth (171 stages 15 to 30 sweeps apart, 0% to 1% of the edges kept from
  each to the next, the largest piece between 65.6% and 100% of the graph, 1 to 7 pieces), and what the standard is.
- The film series is renumbered 1115 to 1118 (`docs/agent/NEXT_BUILD.md`, `docs/ROADMAP.md`, `docs/agent/HANDOFF.md`, `docs/WHERE_WE_ARE.md`,
  `docs/HISTORY.md`); whether a film moves or cuts is settled (it cuts, 15:47); the question left before 1115 is how many films may be
  queued at once.

## Verification

5728 passed, 41 skipped in 1837.58s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.01s (0:03:03)
