# Brief: the same ends in fewer changes

Read `docs/agent/briefs/SIDE_BY_SIDE.md` first. Branch `fewer-changes`.

**The operator**, 2026-12-24 17:09: "can we use math somehow to reduce equivalence using less moves/sweeps needed?"; 17:49: "can then just abc test multiple engine implementations in parrallel to compare how they perform and which can shave off the most time of these extreme outliers, maybe a different sampler here is even better [...] no idea is off limits".

**Two kinds of same.** (1) *The same way*: every graph passed as often and after as many tries, so also how long a law takes. (2) *The same ends*: each graph as often in the long run, by other moves. Say of each idea which it keeps. The second may tell where a law ends, never how long it takes.

**What is known** (two seeds a law at N=64, no finding): a quarter to a half of all changes go straight back to the graph before the last; 29% to 64% of the graphs passed are new. `a283415b` moves by swaps (80% to 99% of its changes), `ad81c988` by additions and deletions (98%): it takes a link out and puts one in, through a hole that costs energy.
For `ad81c988`, H + 11N = sum over nodes (d-6)^2 + sum over links (t-2)^2 + 3 K4, exactly: its energy counts what is wrong with its sheet (`docs/agent/HANDOVER_1147.md`, "4b. The law of triangles").

1. **The race first** (`research/race.py`, new): several ways, the same seeds, to the end; for each the changes made, seconds, the middle seed and the slowest tenth, with an error on each. A way is a name and a function, so the sheet engine is added by naming it. The end is `closed_sheets.read` and the lowest energy, or the time given.
2. **Back and forth worked out in one** (kind 1): the graphs a run shuttles among, their chances as a matrix, when and where it leaves them drawn at once.
3. **A move that turns a link** (kind 2): one link out and one in as one move, with the chance that keeps the balance.
4. **Copies at several temperatures that trade places** (kind 2): the coldest is the law as drawn.

**Each is proven before it is raced**: on all graphs of five nodes and on six, each graph as often as its energy says (`tools/boltzmann_known_answers.py` shows how), and the control, a wrong balance, refused.

**Your files**, all new: `graph_scale_dynamics/research/race.py`, `shuttled.py`, `turned_links.py`, `tempered_copies.py` and the C they build, `tests/unit/test_fewer_changes_*.py`. **No existing file.**

**Done when**: the race's table holds the quiet engine and each of the three, on 30 seeds of both laws at N=64, and says plainly which is worth nothing.
