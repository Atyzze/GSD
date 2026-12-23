# A law known before it runs

Status: the rule and its tool are in the tree (`research/run_range.py`, `tools/known_runs.py`), tested on laws drawn after the criterion was committed. **The blind draw does not use it and will not**
(the operator, 2026-12-23 08:44): it needs moves from a list, and "the moment we enforce a specific mix of our kind, I'm not a fan, because that is a simplification that needs justification". It goes
to the dex's verification, where one law keeps its own moves and random numbers while its weights are stepped: the plan at the end.

**What they asked** (2026-12-22 21:51): "the classes should be build for all "zones" such that when we find a pattern and it's drawn again we don't compute it because it's already known by class in
advance through the prior sweep of its range ... more and more draws are no longer started as they're all already known". And of any rule that skips (2026-12-19 00:57): "no we want 0%" wrong.

## The rule

A run takes or refuses each move by one comparison: the law's couplings times what the move changes (edges, triangles, squares, degrees), against a bound the random numbers set. The law enters
nowhere else. So **two laws that take and refuse the same changes run the same run, to the bit**, and the changes a run met say exactly which laws those are.

- **A new law inside a run's range needs no run.** Its graph, its readings and its class are that run's. This is a proof, not a forecast.
- **A run gives its own edges.** Take `(d - 6)^2 - 1.55 triangles` at zero temperature and N=256: one run from empty says the triangle's coupling can be anything from -2 to -1.33 and nothing
  changes. That is a central law and its known edges, with no edge search. In study 193 the edge search took 40.4% of the engine's hours (`tools/range_edges_reading.py`).
- **It holds only between laws with the same moves** (swap share, locality) **and the same random numbers**. Today each law draws its own of both, so no run of the fleet can stand for another.

## What was measured

**The test** (`known_runs_criterion_2.json`, committed first; `known_runs_judged_2.json`): 1,660 blind laws from study 196's grid, every one told where the runs before it could tell it, and then run all
the same from all eight starts. **6,305 of the 13,280 runs were told before they ran, and none wrongly.** Three of the repeats that could have been told were missed.

| laws drawn | moves | runs told | wrong | laws told from all eight starts | the last 50 laws |
|---|---|---|---|---|---|
| 800 at zero temperature, N=64 | the whole graph | 59% | 0 | 53% | 76% |
| 300 at zero temperature, N=64 | half of them local | 50% | 0 | 45% | 38% |
| 200 at zero temperature, N=256 | the whole graph | 47% | 0 | 41% | 48% |
| 60 at zero temperature, N=1,024 | the whole graph | 51% | 0 | 48% | 48% |
| 300 at a finite temperature, N=64 | the whole graph | 13% | 0 | 10% | 6% |

The larger graphs tell as many laws as the small ones did after as few draws: the share goes with the number of laws drawn before and not with N.

**Three of its four bars hold and one fails.** The fleet stops a run once it is at rest, and it judges that by the law's own energy. For one told run of 5,986 at zero temperature it stopped the two laws at
60 and at 120 sweeps of the same run, whose graph was still being rewired by moves that cost nothing. The call was right, but the two graphs differ. So a told law must be read at the length its own energy asks for. The counts written
down along the run give that energy without a run.

**How the share grows**, on 3,000 more laws at zero temperature (N=64, two seeds; run once each, repeats counted afterwards, no criterion): of the first 50 laws 26% needed no run, of laws 200
to 400 54%, of laws 800 to 1,200 59%, and of the last thousand 66%. By then 98% of the laws of one term needed none, 76% of two, 54% of three and 41% of four. Two seeds agree on which laws they are. Drawn
out along the same line, about 72% at 10,000 laws and 80% at 100,000: it goes on growing, and slowly. Most of what stays new is laws of three and four terms.

**What repeats is not only the dull half.** Of those runs that end neither empty, nor at the cap, nor as they began, 57% from the square lattice had been run before, and 65% from empty.

**The dex condensed.** Given the same moves and random numbers, its 609 laws at zero temperature are 401 different laws: 258 of them run the very runs of another from all eight starts (N=256, 240
sweeps, one seed; `known_runs.py condense`, no criterion). Its 145 laws at a finite temperature stay 143. Their classes were read on each law's own moves, so this does not merge any class.

**What it costs.** Writing down the changes a run meets takes a scratch copy of the Rust engine 20% longer at zero temperature and 4% at a finite one (N=1,024 and 4,096), every graph the same.
Only the counts the law itself weighs are written down: to count all six for every law would take 7.6 times as long and tells almost nothing more.

**The first test failed**, on 12 calls, and is kept (`known_runs_judged_1.json`): the tool turned on counts the law did not weigh after the lattice was built, and the table behind one of them began
empty. The mended tool never turns a count on.

## What it does not do

- **A finite temperature** gains little: each law's bound lies elsewhere, and only strong couplings behave alike.
- **It says nothing past the length the earlier run went.** At zero temperature runs come to rest, so this seldom matters; at a finite one it does.
- **It is no forecast by class.** Tried on the 351 laws in the tree whose words are known (`study_193_record.json`, many of them near copies from one zone): a law surrounded by laws of one word was told
  right 239 times of 239 when the word was empty, kept, a line, full or another dimension, and wrong 36 times of 778 when it was "dark". "Dark" is many behaviours under one name.

## The plan for 1139 and 1140

Asked for on 2026-12-23 at 08:50, to be read by the build that makes them. Nothing here is decided beyond the first line of each.
**Made at 1142**: 1 (with the vector and the C engine's own source, not Rust's, so no frozen source moved; the numbers are in `docs/build_notes/BUILD1142_NOTES.md`) and 4 (three more seeds of every swept law as drawn, at N=1,024). 2 is
1138's and 1139's. 3 was first counted on 196's log
(`docs/agent/past/STUDY_196_READING.md`): 0.4% of the blind draw's starts at N=4,096 have seeds that end in different words, so no rule is proposed. 5 is open.

1. **Edges from one run** (1139). For the central law of each class at zero temperature: its own moves, its own random numbers, one watched run a start and seed. The run says between which values each
   weight can be without one move changing. The next run is made just past that edge, and so on until the start's word changes: no step is guessed and none is run twice. *First measured* on the central
   laws at N=256 and 1,024 with the Python engine, which does this today: runs needed against halving, by the same edges found. Only if it saves is the Rust engine asked to write the changes down (a
   frozen source, about 45 lines, 20% on a run's time; the diff is in pull request 152).
2. **The temperature, the swap share and the locality** are stepped as 1139 already says. One run tells nothing of them.
3. **A class only where the seeds agree.** A start's word is read from the mean of its seeds (`conditions.read_of`), and the spread between them is written down with no vote (`seed_spread.py`). So one
   seed of three can end otherwise unseen. On 3,000 small laws (N=64, from last night's draw) all three seeds agreed on 90% of the starts, and where two agreed the third did not in 1.8%. *First
   counted* on study 197's first bundle (1138): how many classed laws have a start whose seeds have different words. *Then proposed*: three that agree give the word; a split asks for more seeds; one
   that stays split is a word of its own, "goes either way". `conditions.py` is frozen, so the rule waits for their word on that count.
4. **Other random numbers** for each central law: three more seeds (`push.more_seeds`), with the sweep. The dex's own check runs a record on the record's seeds, which shows that it repeats and not that
   it holds.
5. **Another generator, once.** Every run draws from the Mersenne Twister, begun from the law, the start, the size and the seed. The central laws at N=1,024 on one other generator, against what
   another seed changes by itself. No difference closes the question.
