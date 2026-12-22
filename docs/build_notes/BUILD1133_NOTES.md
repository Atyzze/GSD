**Type: the Dex page opens on how far the check of the dex is, the dex is checked to N=4,096 unless a larger size is pressed, tables sort by their headers, and "full" reads "hit d32 cap"; nothing a law puts out moves.**

# Build 1133: how far the dex is, and how far it goes

The operator, 2026-12-22 12:09: "when I imported the [dexes] I don't see any progress anymore"; a box at the top of the Dex page with a bar, "an ETA", "the location that it is watching" and several dexes
as "data pools", no upload button, a link to the page of its work; no buttons to sort by, "just by clicking on the column name"; and "change the default confirmation/verification of the dex to 4k
base and also give the user the option a button to verify it up to whatever specified rung (and always doing bottom up work so the etas can be optimally computed for the next rung)". The first of
ten builds approved at 13:39 (`docs/ROADMAP.md`). No schema change; 1133 opens a folder of 1123 to 1132 and goes over a running one.

## What changed

- **A first box on the Dex page, "Checking the dex"**: how many laws are checked and to which size, a bar, the size that runs with the laws through it, and the time left of this size, of the next and of
  all of it, each with a range and the hour it ends. Its link "details" opens the page of the dex's work; "how the dex is made" is gone.
- **The watched folder stands in the box**, and each dex in it on a line of its own: its laws, how many are new, how many another dex holds too, how many are checked, its own bar. A dex just put in
  says that it is being read in, with its size; until now nothing did.
- **4,096 unless pressed.** Every law of a dex runs again from its eight starts on three seeds to N=4,096. Each larger size has a button that says first what it costs, and it opens once every law is
  through the size below. "Stop at N=4,096" takes a press back.
- **Several dexes are one pool.** A second one is read in while the first is being checked, where it waited for it. A law both hold runs once and is compared with both records; one checked before the
  second came is compared again without a run.
- **"Hit d32 cap" stands where the Dex page said "full"** (the operator, 15:38, to the session that studied dex 195): a run ends at a mean degree of 32, and what it would become past it is not known.
  The word that is stored stays, since the classes' numbers hang on it (1142).
- **Tables sort by their column headers**, the list of classes and the laws of a class: once one way, again the other. The four buttons are gone.

## What it costs, on dex 195

744 laws, every start and seed, in core hours of the record: 36 to 4,096 (about 2.2 hours on 16 workers), 77 more at 16,384, 348 more at 65,536 (29 hours in all). 4,096 is the size a law's class is
read at here, so a law checked to it has its class.

## Over 196's folder

What runs at a larger size goes on to its end. What was only queued there waits for the press, and comes back with it. A seed or a push asked for on a law's own page is not held back. 196's criterion asks
nothing of the dex.

## How good the told times are

- **A run whose size had not been timed yet was told eight times too long.** Since 1123 a run is one start of one seed, and the record's time was still that of its eight starts together. Both are one
  start's now.
- **Each time has a range.** Replayed on dex 195, on random sets of the 46 to 114 laws whose times are known at both sizes: what the next size took, and the one after it, fell inside the range
  every time, from 4,096 to 65,536; what a size still took while it ran did so in 94 of 100. The range is 1.6 times either way for a size ahead, and narrows as laws end: 1.14 with half of 744
  through. With a handful of laws it is wide.
- **Not good yet: N=1,024 told from N=256.** Runs under 1,024 take a second or so and say little. The range there is three times either way, and says so.

## How it was tried

Study 196 was started here with a small dex of four of dex 195's laws, a second one of four, two of them the same, put in while the first ran, and the folder was stopped, given newer code and started
again twice on the way. The six laws ran 576 runs to N=4,096 and stopped there by themselves: all six match, and each kept the class dex 195 gave it (C3, C7, two C26, two C45). "Check to N=16,384",
pressed in the page, had runs under way within seconds. The try found two faults that the tests had not: a check that said it had ended while a new dex ran, since laws of a dex taken out were
counted; and a bar that went back as times were learned. The bar now goes by the record's times and never does.

## What it does not do

- The sizes go to the end of the campaign's own ladder, 65,536. Past it is the push's, law by law.
- The larger sizes count every law not ended; some end on the way, so a cost is "up to".
- A law's own page does not yet say that its next size waits for a press (1134).

## Folded

- The same progress was drawn three times. The Top page's copy is gone, with its part of the route; on the page of the work the strip of steps is drawn only where a study lists laws of its own.
- The lines that told an end without a range.

## Code

- `operations/dex_level.py` (new, flag `dex_level`): the size, the press, what waits, what is judged again. `DecisionStore.enqueue_seeds` makes no run above it for the decider; the decider itself, the
  policies and the campaign's spec are not touched, so no frozen source moved.
- `operations/dex_progress.py` (new), `GET /api/focus/dex-progress`; `POST /api/focus {"do": "dex_level", "n": ...}`.
- `operations/eta.py`: `spread`, `share_done`, the sizes ahead, the unit. `dex_check.seconds_of` (`gsd-dex-seconds-2`). `imports.listing(reader=None)`: the page never reads an archive itself.
- `resources/ui/classes.js`: the box, and one way to sort.
- Tests: `test_the_dex_is_checked_to_4096_and_a_larger_size_waits_for_a_press_postgres.py` (the level and its press, a folder already at 65,536, three dexes with laws in common, a dex not read yet);
  `test_nine_in_ten_told_times_of_a_dex_check_fall_inside_their_stated_range.py`, on the run times of 543 laws of dex 195, no law named (`tests/fixtures/dex_195_run_times.json.gz`); two page checks
  named 1133.

## Beside the build

The handover of the study of dex 195, sent at 16:08, is folded into the ten builds, its four questions as it advised (`docs/ROADMAP.md`, `docs/HISTORY.md`; `CLAUDE.md`, item 7, on two sessions at once).

## What the operator decides

Nothing new. Merge it and unpack it over 196's folder.

## Verification

5824 passed, 41 skipped in 2762.81s (3 lanes at once); the capacity lane, alone after it: 6 passed in 184.02s (0:03:04)

The gate ran before pull request 140 (three new files of the other session, none of them touched here) was merged. Set on it, the contract tests, the freeze, the release's own tests and 140's tests were run
again and pass; the whole lane runs on both together in 1134.
