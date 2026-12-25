# The evidence behind the paper

`GSD_PAPER.md` rests on these files. Nothing in the fleet, the pages or a study uses them.

| file | what it does |
|---|---|
| `count_sheets.py` | lists every closed surface of squares that has the lowest energy on n nodes, with its symmetries, and the shares that follow; `check` compares the rule for the weights with a brute-force count |
| `from_scratch.py` | the second program: a plain simulator in C inside one Python file, written from the formula, and a judge that reads a finished graph from its links alone. It imports nothing of this project |
| `grow_and_follow.py` | runs from no links with the project's engines, and the walk of a finished surface from one shape to the next |
| `from_every_shape.py` | starts from each of the 32 surfaces on 64 nodes and says when it first becomes another |
| `from_the_square.py` | starts from the plain square torus and says when it first moves, when it first becomes another surface and what it ends as |
| `every_move_costs.py` | the least cost of one added link, one removed link and one crossing, on every surface of 64 nodes and on the 16 by 16 torus (5.1) |
| `count_on_18_nodes.py` | the count of section 3.3 against the second program, on a size where every shape is reached (3.4) |
| `controls.py` | the second program with something taken away (4.4); a number behind it shortens every run by that share |
| `runs.json` | every run of sections 4.1, 4.2, 5.2 and 5.3: its seed, how many sweeps it took, what it ended as and, where it was followed, every change and how long it was each shape |
| `planted.json` | the 28 runs that began on the plain square torus (sections 5.1 and 5.2). A surface is named by its shortest closed walk and what that leaves, so `torus 8 x 8` covers several shapes; the plain square itself would read `the planted square`, and none ends on it |
| `controls.json` | the second program's runs, with and without something taken away (4.4), and the small graphs on which the count was tested (3.4) |

## The odds of drawing such a law blind

Section 9 says that about one valid draw in 1.4 million has the lowest states of section 3 with the same kinds of terms and is cold enough. This is how it was worked out on 2026-12-25.

- **The draw** is `services/proposer/blind.py` with the grid of the designs from 170 to 193: one to four terms out of fourteen, strengths from 0.005 to 20 on a log scale, either sign, beta from 0.1 to 100 on a log scale, half of the laws at zero temperature, complexity at most 7.
- **What counts**: a degree term of any kind, a reward for squares or for open squares, and the overlap of squares, with weights for which section 3.2's argument holds (four links a node and two squares a link are best), and beta times (b/4 - c/2) at least 3.25, b being the reward for a square and c the weight of the overlap. For this paper's weights that product is beta itself: at 3.5 and 4 runs on 64 nodes arrive, at 2.5 and below none did in the time given.
- **The sum**: for each choice of terms its chance to be drawn times the share of 200,000 draws of weights that fall in the region, over the share of all draws that are valid (0.29). One in 1.37 million; without the condition on the temperature one in 260,000.
- **Checked** against the project's own draw for one choice of terms: 28 hits in 2.15 million draws, 1.30 in 100,000, where the sum gives 1.38.
- **The replay**: the 199,500 blind laws that the committed designs from 169 to 193 name follow from their search seeds. All were drawn again; 454 of them are laws whose names stand in this repository's readings, so the replay is the real draw. None has the lowest states of section 3.

## Repeating the runs

The programs that use the project's engines (`grow_and_follow.py`, `from_every_shape.py`, `from_the_square.py`) need the project's Python environment (`docs/agent/ENVIRONMENT.md`) and a processor with AVX-512. The others need Python 3 alone (`count_sheets.py`, `every_move_costs.py`) or with gcc (`from_scratch.py`, `controls.py`, `count_on_18_nodes.py`). The same seed gives the same run. On one core of a rented machine a run from no links took about a third of a second on 64 nodes and one to two minutes on 256.
