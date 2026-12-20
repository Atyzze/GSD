**Type: the film of a run as a tool of the tree (`research/film.py`, `tools/film.py`) and the last handover of its session; two dependencies added (matplotlib, imageio-ffmpeg); nothing a run records, claims, scores or decides changes.**

# Build 1115: the film of a run, a tool of the tree

On the operator's word of 2026-12-20 16:40: "since the video we've approved was made here, lets make the build 1115 here still to
reproduce/match that and also turn that into the handover, yes?".

## The tool

- `research/film.py` (`gsd-film-1`): `replay` runs a chain's seed again by the engine (`engine.run_simulation`, resumed stage by stage at
  sweeps spaced evenly in their logarithm, 220 asked), its start built by the one-shot loop's own helpers from the family its record names;
  `film` refuses a film whose last stage is not its record's end (edges, largest degree, pieces by size), a record whose moves are not
  whole sweeps and a record that ended at the mean-degree cap; `layouts` lays out each stage until it settles (classical MDS, 40 steps of
  stress majorisation; 12 from the last positions where half the edges are kept), the other pieces on a ring; `frames` moves the dots
  only between stages that keep half their edges, else holds and fades in 3 frames; `header` is the law page's name (`law_code.name`),
  composition (`overview.law_label`), rows and paper screen (`degree_screen.screen`); `encode` writes H.264 at 30 frames a second. A JSON
  beside the film keeps each stage's sweep and share of edges kept. No graph is written.
- `tools/film.py <dex> --law <name or id> --n <N> [--start] [--seed] [--stages] [--out]`: the record is the dex's chain row of that law,
  start and size with the longest run (the given seed's, if one is given); exit 2 with the reason where it is refused.
- **Dependencies**: `matplotlib` (draws; it carries its own fonts) and `imageio-ffmpeg` (encodes; it carries an ffmpeg where the host has
  none), declared in `pyproject.toml` and locked. The host's next `uv sync` fetches them; nothing the folder runs imports them.

## Checked here

- **Every kind of start comes out as recorded.** Law C9 334e~03cad673~cdca at N=1,024 on seed 15, 7,680 sweeps, its starts built as the tool
  builds them: the chains from empty, from the random start (`random_mean_degree_23.180088`) and from the square lattice ended with 1,029,
  1,031 and 1,028 edges, the dex's records of that run (the first film, with the engine's defaults, had the random start wrong: 1,028).
- **The approved film again**: `tools/film.py` on the dex of 11:40, the same law from empty at 1,024 on seed 15: 165 stages, 1,402 frames,
  46.7 s; its end the record's (1,029 edges, largest degree 3, pieces of 1,006, 9 and 9); 7 min 58 s here. At 256: 150 stages, 1,282
  frames, 86 s.
- Its stages are the standard's even grid where the film of 15:52 took the early stages of 1112 and every tenth of the dense last tenth,
  and it is drawn by matplotlib where that film was drawn by cairo: the rules, the head and the last frame are the same, the frames between
  are not the same pixels.

## The handover

`docs/agent/NEXT_BUILD.md` names 1116 and plans 1116 to 1118 (the film as queued work, the button beside each start's "+", the home page's
"Now researching"); `docs/agent/HANDOFF.md`, `docs/WHERE_WE_ARE.md`, `docs/ROADMAP.md`, `docs/HISTORY.md`, `docs/TOOLS.md`
("tools/film.py") and `docs/ARCHITECTURE.md` ("The film of a run") say what 1115 is; the two reference scripts of 1113 and 1114 leave the
tree, the tool taking their place.

## Tests

- Changed: the two new dependencies among those the imports may name (`tests/contract/test_imports_are_declared.py`).
- Added (`tests/unit/test_a_film_of_a_chain_is_its_record_run_again.py`): the stages' grid; the share of edges kept; a chain run again from
  empty, from a random start and from the square lattice ending as the fleet's own run of all three ends, at N=64; a film made and its JSON
  kept where its end is its record's, refused with nothing written where it is not, where the moves are not whole sweeps and where the
  record ended at the cap; the head is the law page's name, composition, rows and paper screen, wrapped, and the film's file name.

## Verification

296 passed in 134.04s (fast lane, 52 test files); the capacity lane, alone after it: 6 passed in 182.84s (0:03:02)
