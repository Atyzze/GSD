**Type: study design: study 196, the blind draw as what the fleet does whenever nothing else waits, committed before it starts. Campaign 0, with no limit of laws.**

# Build 1125: study 196, campaign 0

The operator, 2026-12-21 15:45: "we also want to start study 196 from a fresh data set again, where we again always default to the default action of
doing blind draws if there is no other work we always simply default to that, call it campaign 0, the first/default one where we always practice/do the
random draws". Approved as item 4 of the roadmap at 16:27. No schema change: 1125 opens a folder of 1123 or 1124.

## The design (`study_196_design.json`)

- **Campaign 0** draws laws blind for as long as the folder runs: no limit of laws (`law_budget` null), numbered 0 (`first_campaign`; a study's
  campaigns are then counted from 0, and every other campaign of the folder after it). A free slot takes, in order, a seed pressed for, a film, a law
  pushed, a dex read in, and only then the draw: the fleet's one order since 1005 and 1122. No group of campaigns keeps a share of the slots.
- **193's draw**, the last blind one: its grid of terms, scales and magnitudes, its axes, its eight starts, its ladder to 65,536, three seeds of each
  start, on a new search seed and on runs' seeds from 21, none of 193's or 194's.
- **195's rules of length**: from 1,024 every size of a start as long as the longest it needed, from 256 none shorter than a smaller one, no longer run
  past a budget; a law goes on while any start climbs. Budgets are a start's since 1123: 100 G at 64 to 24 T at 65,536.
- **The focus by hand**, as in 194 and 195: no zone, no push and no healing by itself. No dex read in; the folder writes its own.

## Its gates, read against 195's laws

193 held laws back by five gates in its draw. Each was set here against 195's runs of the 654 dex laws it read to 65,536, every gate there recording and
holding none, so each law shows what a gate would have stopped and how far the law went after (read on the bundle of 2026-12-21 15:33):

| gate, size | 195's laws it would have stopped | a space probe read them later | scoring |
|---|---|---|---|
| starts_alike, 4,096 | 67 | 55 | 16, five of them at 38, the dex's top score |
| starts_alike, 16,384 | 73 | 50 | 18 |
| starts_apart_by_history, 4,096 | 52 | 39 | 14 |
| starts_apart_twice, 16,384 | 68 | 28 | 14 |
| nothing_read, 4,096 | 81 | 50, each on pieces of a few nodes | 0 |
| empty, disconnected, too_dense, from 1,024 | 34 | 34, the same way | 0 |

So **starts_alike records and holds nothing back in 196**, where 193 held nine in ten: it parked laws whose starts all end alike, and that is where the
lines from empty stand. The two gates of starts apart recorded only in 193 already. The gates that hold stay as 193 had them: nothing_read from 4,096,
letting none through, and the three facts on three sizes in a row, a tenth let through. This is a gate taken off, not one added: the operator's rule
(2026-12-19 00:57) adds a gate only where a test committed first finds no wrong call, and the criterion below is that test for those that stay.

## Its criterion (`study_196_criterion.json`), committed before it starts

| bar | what holds |
|---|---|
| Q1, a run is one start | no run's record holds another start's chain |
| Q2, no size of a start runs shorter than a smaller one | from 256, none missed |
| Q3, every chain's counts add up | 195's six identities, and every reading names its one run |
| Q4, every stored mean is its seeds' | as 195's T8 |
| Q5, the blind draw takes only what nothing else waits for | 193's R6: at most 5% of the core hours given up, no pushed run waiting ten minutes and no run two hours while later work began |
| Q6, no gate that holds stops a law that scores | over every law the four gates stop or let through |
| Q7, laws score as often as in 193 | at least 85 of the first 10,000 |
| Q8, no law grows a plane from nothing | no law of the first 10,000 scores on the empty or random start at a dimension of 1.5 or more (193: 1.21) |

The draw has no end, so Q7 and Q8 are judged on its first 10,000 laws in the order drawn, once each has ended, and said as they stand before. Q8 is the
question the search is for: a law that breaks it is the find, and is run again on new seeds before anything is said of it.
`tools/study_196_reading.py <bundle>` reads them all; the reader is held by the freeze with the others.

## The trial here

Started here in a fresh folder with the command below, 50 minutes on two slots beside a gate. It made campaign 0 ("drawn blind, with no limit of laws"), the focus's
two campaigns after it, drew 80 laws and ran 860 runs of 41 of them, each one start of one seed, all at N=64; then stopped by Ctrl-C, bundled and read:

| bar | read on the trial |
|---|---|
| Q1 | holds: 860 runs, none holding more than one start |
| Q2 | holds, nothing to judge yet: no size from 256 has run |
| Q3 | holds: 860 chains, every count adds up; 859 readings, each naming its one run |
| Q4 | holds: 112 stored means, none differs from its seeds' |
| Q5 | holds: no slot given up, no run left waiting |
| Q6 to Q8 | not judged: no law has ended |

**It found one fault, mended**: the reader stopped with an error on a real bundle, at its last line (the degree predictor's), which its tests had called only in parts. It
now reads the trial whole, and two of the trial's laws are a fixture on which the reader runs end to end (`test_study_196_s_reader_reads_a_whole_bundle.py`). No
size above 64 ran here, so the first laws past 64 are the host's to show.

## Code

- `study_design.start`: a blind campaign with no law budget draws without one; a budget of 0 still pauses it. `repo.number_campaigns_from` sets where a
  fresh folder's campaigns are counted from; a campaign's number is a whole number from 0.
- Tests: the design against 193's and 195's, the gates against 193's, the criterion and its reader
  (`test_study_196_draws_blind_whenever_nothing_else_waits.py`); the start in PostgreSQL, campaign 0 drawing with no limit, a run asked for offered before it
  (`test_study_196_starts_as_campaign_0_with_no_limit_of_laws_postgres.py`).
- `tests/fixtures/study_196_trial_two_laws.json.gz`, new: two laws of the trial, 48 runs.
- `tests/fixtures/committed_readings.json` moved: 196's design and criterion pinned, `studies.json` with its entry.

## What the operator decides

**Start study 196 in a new, empty folder on 1125**, nothing in `import/`: `uv run python main.py run --allow-host <host> --study 196`. 195's folder stays on
1122 and may be stopped first and kept.

## Verification

5766 passed, 41 skipped in 3509.08s (3 lanes at once); the capacity lane, alone after it: 6 passed in 184.10s (0:03:04)
