**Type: a run goes over to an engine without refused moves and back as its graph asks, study 201, videos that slow down where the graph changes, laws written by hand as files that join the dex, and a file taken out of `import/` stops its runs. No reading of an older study moves.**

# Build 1146: the quiet phase, and study 201

The operator, 2026-12-24 07:45, with 1145 running study 200: "we want 1146 yes, anything to speed up these laws! and test whether or not we can switch engines mid-run to adapt based on the current observed regime? but maybe thats over engineering and maybe we shouldnt mix engines". Between 07:45 and 08:16 they also sent what
200's first minutes showed: 13 laws in `import/` they had not put there; videos too fast where most happens and cut off at their end; a "▷ 3" that read as three seeds; a Custom page whose search finds nothing and whose laws cannot be kept as files.

## Can a run change engines midway?

Yes, and it is worth it. Late in a run the engine is asked millions of times for a move that is refused: law `a283415b` at N=64 takes one in 3,000, then one in 20,000, and fewer the longer it runs.

- **The engine without refused moves** (`research/quiet_moves.py`) works out the chance of every move the graph can take, draws how many tries go by before the next one, and makes it. It is the engine's own law of motion: every chance equals the engine's by a full count on 16 random laws, and it stands at each of the
  1,024 graphs of five nodes as often as its energy says.
- **One change costs** 1 to 4 ms at N=64, 5 to 13 at 256, 32 to 86 at 1,024 and 700 to 850 at 4,096 (one core of the sandbox). So it pays only where moves are rare, and the denser the graph the rarer: for `a283415b` from one move in about
  100 times the nodes on. The line is told from the law and the graph (measured on 247 graphs of 27 laws), a run is looked at eight times in every doubling of its sweeps, and it comes back when its graph gets busy. To N=1,024; above that a change costs too much yet.
- **Where it goes over depends on its graph alone**, not on the clock or the machine, so a run stopped, saved, taken up again or filmed is the same run to the bit.
- **The mix is named.** A record says at which sweep its run first went quiet (`quiet_from_sweep`). From there on it is another run of its seed than the dex's record of it, so the dex's check compares how it ends and not move by move.

**What it gives**, on `a283415b`:

- **N=64**: 48 fresh seeds from four starts ended on the lowest energy the law allows, each in 3 to 33 s. The vector engine alone took 520 s for one of them, and needs one to eight million sweeps for most.
- **N=256, from the empty graph**: one seed ended there too, as a closed square sheet: 256 nodes of four links each, one piece, 256 squares, d_s 2.05 and d_V 1.98. No page of this project names another graph that grew a second dimension from nothing past N=64. It took 4.2 billion sweeps in all, 13 to 15 minutes on one core; at the pace
  1145 has on the operator's machine that would be almost four days. One seed is no rule: 201 says what the others do.
- **It costs nothing where it does not help.** The first way of deciding when to go over weighed dense graphs, and graphs at rest, again and again: four runs of the trial took 8 to 54 s for what takes 1 to 5 s now.

## What 200 gets wrong

**200 ends some runs too early.** Its rule says a run is at rest once it took no move for as long as it had run before. On `a283415b` at N=64 that ended 4 of 57 seeds above the lowest energy, with their next change due within about as many sweeps as they had waited. In 201 such a run goes on while its graph has a
move left; a wait costs nothing now. The rule itself is frozen and stays as it is.

## Study 201

200 with `limits.quiet_phase`, a search seed of its own, and no laws put into `import/` by the program. Its criterion, Q1 to Q4, was committed before any start: every run ends by itself; `a283415b` ends at N=64 only as the closed square lattice; a run that never went quiet is its record's to the bit; 197's bars hold.
Its reader is `tools/study_201_reading.py`.

## The import folder

- **`lattice_lock_laws.json` was put there by the program**: 13 laws 198's design made to lock lattices no law of the dex locks. They took 3.45 of the first 7.5 core hours at N=64 of 199. 201 puts nothing there.
- **A file taken out left its runs waiting**: its laws were let go and 312 of their runs at N=64 stayed in the line. Now they are let go with it, those under way end, and what has run stays. Put back, they go on.

## Videos

- **Slower where the graph changes** (07:52). Each whole turnover of the degree distribution gets five seconds, 40 at the most, and the first sweeps are shown move by move, 32 looks a sweep. From empty a graph turns its degree distribution over about four and a half times in its first eight sweeps: under 2 s before,
  25 now.
- **It settles at its end** (08:05): after the last move the graph stands and its drawing moves on for four seconds, until it is at rest. No sweep is added.
- **Small pieces are drawn small.** A largest piece of a few nodes used to fill the picture.
- **The time told for a video** counts its whole run. It counted the last stretch only: 0.2 s for a run of 13 minutes.
- A video made before is offered again and stays until the new one takes its place.

## The law's page

- **"▷ 3" was seed number 3.** The button says "▷ seed 3" and the column "runs". **A press takes a seed that waits already**, the lowest number first, and puts it at the head of the line; it asked for a new one before, which is why 3 ran and 0 waited.

## The Custom page

- **A stop there ends the runs under way too.** It let go of the waiting ones only, and a run has no length any more, so two runs of a law that had been stopped held both workers of the trial.
- **The search finds laws by any part of their name.** It wanted a whole name, so `babe` found nothing.
- **Save, save all, upload** (08:12, 08:15): a law as a `.json` that can be put into any folder's `import/`; upload takes such a file, a bare spec, or the file a law's page saves.
- **A law that ends as no other does joins the dex's list by itself** (08:15), once all its starts have settled at N=1,024: it is written to `import/` as `hand_crafted_<its short id>.json` and gets the dex's runs. At N=64 and 256 nearly all laws end alike, so nothing is told there.

## Not shown again

The passphrase login whose presses answered "not found" (2026-12-23 19:30): on this build all six addresses the pages press take the passphrase, in the test folder and in a browser. A refusal now names the address it was asked at.

## What it does not do

- The quiet engine is not used above N=1,024, for the curvature term, or for a law whose dynamics is a local walk.
- 200's folder keeps 200's rules, also under this build.
- Pull request 169's race waits for the operator's word.

## The committed readings

`tests/fixtures/committed_readings.json` moves: `study_201_design.json` and `study_201_criterion.json` are new, and in `studies.json` 201 is added and 200 is said to have started. `tests/fixtures/science_freeze.json` gains 201's reader and nothing else in it moves: no frozen source, no science fingerprint and no cell of the table changed.

## Verification

5606 passed in 2022.07s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.22s (0:03:03)
