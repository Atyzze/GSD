**Type: Home opens on Workers, whatever they run; a law not classed yet is C0 and its page says which starts it lacks and once why it scores; campaigns are named by their work; nothing a law puts out moves.**

# Build 1134: who works, and what a law still lacks

The operator, 2026-12-22 12:09: the box of what runs "should always be at the top" and be about the workers, tied to no campaign; a film is work like any other; no mark before what a worker does; C0 for a law
not classed yet; and of law 60c6's page: "why did it get scored but remains stuck in ? class? also drop the circled video text, its redundant, though keep the progress bar display for when it is actively
computing, and once done it just dissapears". The second of ten builds approved at 13:39 (`docs/ROADMAP.md`). No schema change; it opens a folder of 1123 to 1133 and goes over a running one.

## What changed

- **Home's first box is Workers**: one row for each law with work under way, in every campaign: its runs, its probes, the joins of its readings, its films. The parts of its rows are the busy workers of
  the header, one for one. Until now the box asked one campaign's runs, so it stood empty while a dex was checked. The landscape, the Top 100 and the ladder stay the blind draw's, under it.
- **A film is a row like any other**: its start, size, seed, bar and time left. "What a film takes here" and "the newest films" are gone, and so are the marks before "evolving" and "probing".
- **The header says WORKERS** where it said COMPUTE.
- **C0 for a law not classed yet**, on every page and in every film's header, where it read "C?".
- **A law with no class says what it lacks**: "C0: random, square, cubic and 4D not at rest at N=64".
- **One score, with its reason**, and that one start is enough for a score while a class waits for all eight. "Recorded 27 of 27" and "makes 2.5 of 26" are gone.
- **A film leaves the law's page once it is made.** While it waits or is being made there is one line, a bar and its time left; one that failed says why. The film is played and downloaded from the arrow
  in its start's own cell, as before.
- **A next size above the dex's says that it waits for a press** on the Dex page (1133).
- **"Hit d32 cap" for "full"** on the law page too (1133 has it on the Dex page).
- **Campaigns are named by their work**: the blind draw, the dex, the push, zone neighbours, laws put in by hand. The number stands in the tooltip.

## Not done here

- A law's old code by study, campaign and graph (S196-C0-G12) is still found by a search and still on a few tables: 1142.
- The words stored for a start's end are not moved (1142).

## Folded

- `readmodel/rung_standing.py`, `films.now` and `films.history`, the reasons why a law waits, `schemes.both_scores`, two readings of the live box and their tests: about 500 lines fewer than 1133.

## Code

- `observability/workers_now.py` (new): `laws(repo, making)`, every campaign's leased runs, probes, joins and films.
- `services/api/overview.py`: `active` is that list, the same whichever campaign is asked. `operations/films.py`: `making`.
- `operations/law_place.py` (`gsd-law-place-7`): `lacks_of`, `unclassed_of`. `dex_level.waits_said`, served as `next_waits` beside a law's decisions.
- `resources/ui/system.js`: `campaignName`, `endWord`, `endsNamed`.
- Tests: `test_the_workers_box_holds_every_busy_worker_of_the_header_postgres.py` (runs, probes, a join and a film in two campaigns, asked from both),
  `test_a_law_with_no_class_says_which_starts_it_lacks.py`, page checks named 1134.

## What the operator decides

Nothing new. Merge 1133, then this, and unpack it over 196's folder; it holds 1133.

## Verification

5812 passed, 41 skipped in 2525.76s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.02s (0:03:03)
