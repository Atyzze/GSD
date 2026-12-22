# Build 1108: the first reader of what 1107 records: frozen, flickering, rebuilt

**Type: a reader in shadow: one tool, its known answers and the pages.** Made on 1107. Nothing a folder runs, writes or decides changed, so study
195 starts on 1107, as its design says; 1108 may be applied in its place and runs the same.

The operator, 2026-12-19 14:23 and 14:24 (1107's notes): the build map's decision 2 asks for two builds, 1107 to record and 1108 to read, and its
decisions 3 and 4 say what is read. This build holds the first of those readers whole and names what it leaves for 1109.

## The reader (`tools/start_brackets.py`, `gsd-start-brackets-1`)

For every lattice start of every law at every size, whatever its word, over its seeds (a seed run at two lengths read on its longer run):

- **frozen**: no accepted move on any seed.
- **flickering**: moves accepted, and on every seed under 2% of the start's edges lost and under 2% of the end graph's edges new.
- **rebuilt**: 2% or more on any seed, with its kind: thinned (only the start's edges lost), thickened (only new ones), rewired (both).

The two shares are exact fractions of the counts 1107 keeps (`start_counts`: the start's edges, the end's, those in both); a share at 2% is over.
**The barrier is tested before it is used**: at a size where a kept lattice start has its larger share between 1% and 4% on a seed, no bracket is
said, the start is named, and what would have been said is counted beside as read and not said. A start of another word in that band is named and
closes nothing. No bracket is said for a start with a seed that lacks its counts or breaks one of T7's identities. A bundle of before 1107 is refused:
no bracket is guessed from moves or degrees.

Beside the bracket, deciding nothing: an exact return (moves accepted, the end graph the start graph); mixed movement (some seeds frozen, others
not); still changing (a start edge lost in the late window); the brackets by word and by temperature; the random start's lost share by size, with no
word; from the course, at 4,096 nodes and above, every crossing of the barrier along a run by law, size, seed and sweeps. And for a start that reads
a line or dark, seed by seed: on pieces where its largest piece is under half the graph (the rule's own bound, `conditions.rule`), on a giant
otherwise; a line's largest piece on a giant read as a path, a ring, a branched tree or neither, from its leaves, largest degree and cycle rank.

It judges nothing, changes no word and no class, and is not held by the science freeze: study 195's criterion names it under `reported`, not among
its bars.

## Its known answers, written before it was first run

`tests/unit/test_a_lattice_start_is_said_frozen_flickering_or_rebuilt_from_its_counts.py`, 19 cases, all passing on the reader's first run: a seed
no move touched; one that moved under 2% on both counts; thinned, thickened and rewired, a new edge counted as a share of the end graph; a share at
exactly 2% over and one edge less under; an exact return; a start edge lost in the late window; a seed without its counts and two that break an
identity; a start frozen only where no seed moved, rebuilt where any seed is, rewired where one seed lost and another gained, with mixed movement
marked; a start with a seed that has no bracket; a seed run at two lengths; every lattice start whatever its word and no word for the twins; a kept
start in the band closing its size and one of another word not closing it; the band's two ends; a bundle of before the counts refused; the counts
by temperature; every crossing along a run; the largest piece as a path, a ring, a branched tree or neither; a line and a dark start on pieces or
on a giant seed by seed; the reading in plain lines.

## On the two bundles of 1107's trials

Both hold N=64 alone, where every start is far from its lattice, so they try the reader and say little of the laws:

    study_195_2026-12-19T16-42-30Z (20 laws read):
      120 lattice starts with a bracket: rebuilt, rewired 119; rebuilt, thickened 1 (a68b46a1ac8c on the triangular start); none kept, the barrier open
      a line, 112 starts: 87 on a giant on every seed; by seed 308 on a giant and 28 on pieces; of those on a giant a ring 260, a path 4, neither 44
      dark, 43 starts: all on a giant on every seed
      the random start, 60 chains: 73.1% to 99.2% of the graph they were given lost, the median 96.7%
    study_195_2026-12-19T16-27-42Z (61 laws run):
      366 lattice starts with a bracket: frozen 1; rebuilt, rewired 364; rebuilt, thickened 1 (the same)
      dark, 331 starts: 330 on a giant on every seed, 1 on pieces on every seed
      the random start, 181 chains: 39.5% to 99.2% lost, the median 83.9%

And two seeds of dex 194 run again on 1107 at N=4,096 through the worker's child (6cfe45aceb2d seed 6 and c7f43e3bea3c seed 16; their rows made by
the table's own function, no words read), which try the course as well: 16 chain rows, each with its course and holding the six identities; 12
lattice starts: frozen 1 (c7f43e3bea3c triangular), flickering 1 (6cfe45aceb2d fcc, 0.03% lost and 0.03% new), rebuilt and rewired 6, rebuilt and
thinned 4 (c7f43e3bea3c on bcc, cubic, square and tesseract: every start edge lost and none new, a start that emptied); from the courses, 10 of
the 12 lattice chains went over the barrier at a point (at 480 sweeps in the first law, at 928 in the second) and none came back under it.

a68b46a1ac8c on the triangular start, read by hand from its rows: 192 start edges, all kept on its three seeds, 20, 21 and 26 adds and no other move,
so 9.4% to 11.9% of the end graph new and nothing lost: thickened. The build map named the same law at 4,096 from 194's record as the one start that
only grew. 194's last bundle is refused, as it must be.

## What the build map listed for 1108 and this build does not hold

Each has its line in `docs/ROADMAP.md`, "Planned builds, in order", and in `docs/agent/NEXT_BUILD.md`.

- **Dark by its reason** beyond on pieces or on a giant: full, a small world and the rest, with the curvature's shape beside. The bounds are the
  catalogue's and the shaper's; they are read where they are defined, not written a second time in a tool, and I had not read them through tonight.
- **Each seed's probe values on the dex's chain rows** (decision 5). It changes what a folder writes into its dex, so it wants its PostgreSQL test
  and a trial here first; nothing is lost meanwhile, since a bundle holds every seed's reading and from 1107 each names its run.
- **The reader on a dex.** It takes a bundle; a dex written by 1107 or later carries the same counts on its chain rows.
- **Transitions between sizes, the words by seed, the twins by their ranges of end edges, the Einstein ratio by seed**, the law page pooling a
  run's seeds with the dex's, and the tables at their own grain: none is built.
- **The landscape's statistics** keep their own line.

## Tests

- New: the 19 known answers above.
- `python3 tools/start_brackets.py` on the two trial bundles and on 194's last bundle, and the reader's functions on two seeds run again at 4,096, as above.

## Outputs of a law

`python3 tools/outputs_of_a_law.py --against` the record written on the untouched 1106 tree (2 engines, 8 seeds): 0 outputs changed.

## Verification

308 passed in 163.05s (fast lane, 51 test files); the capacity lane, alone after it: 6 passed in 183.24s (0:03:03)
