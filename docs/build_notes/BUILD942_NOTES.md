# Build 942: the push table a line a rung, a picture of the page, a passphrase, the ladder unlit

**Type: the operator's points on the pages, and one answer**, on their words of 2026-12-03 11:27 with study 185's
bundle of 10:22Z and its dex of 09:20Z. Made on 941. No frozen source is touched and no output of a law moves
(`tools/outputs_of_a_law.py --against` the record the untouched 937 wrote: 0 changed). Studies 185 and 186 are not
touched; applying 942 to a folder changes what its pages show, and the passphrase only once its file is written.

## What changed

**The law page's push table** (`candidate.html`, "the push table as one line a rung"):

Its columns: N (the four automatic marked *auto*), time a seed and memory a seed (each with its N^x), seeds (read so
far, those queued beside them in small), progress (a bar a seed, only the time left in words), push (one button).

- **The core-hours and "fits with" columns are gone**; what a size fits with is said on its push button.
- **The bars**: orange filling while a seed evolves, green filling from empty while its probes read it, full green
  once it is read; red failed, dashed queued, dotted ahead. The yellow of a read seed and its glow are gone.
- **The seeds count** goes up as a seed's probes finish. When it does, the page asks for its law again
  (`LAW_NOW.refresh`), so the plots below gain the seed then.
- **One button**: more seeds, as many as fit side by side in memory with both reserves kept, three at most: `+3
  seeds`, or `+1 seed` where only one fits (`push.side_by_side`, from the reach's `at_once`), disabled where none
  does. Press again for more. `more_seeds` takes `count` (one to three) and defaults to what fits. A size not run
  keeps its push button.
- **A press shows at once**: the seeds count reads `3 +3 queued` and three dashed bars stand there before the
  server answers (`PUSH_PENDING`, until the size holds them, two minutes at most); a refusal takes them back and says
  why on the button.
- **The class box folds** (the ▾ before *class*): to its class line and one line of what runs, each size's seeds
  read and time left, so the terms and more of the plots stay in view. The page remembers it.
- **A picture of the page** (`📷 picture`, beside the last rung's button): a PNG of the page from the law's name
  down to A16 of the tab shown (the last plot of its first section on another tab), the header left out, drawn by
  the browser from the page itself (`snapshotLaw`).

**The passphrase** (`services/api/admin_link.py`, `system.js`, the law and reports pages). The first line
of the folder's file `.admin-passphrase`, four characters or more, is taken as this run's admin token, read again when
it changes; `?snek=<it>` in any page's address is moved into `#admin=` and carried as the link's token is. The file is
ignored by git and never in an archive, and no doc or test holds the operator's own: write it as the one line of
`.admin-passphrase` in the folder. `docs/OPERATIONS.md` says what a passphrase in an address is open to.

**The fleet ladder** (`app.js`): the work column is its five numbers alone, unlit; a seed cut by its budget is
counted under *cut*, as it was, and one past its own budget is now there too, as `↑k past` under the count. The
probe columns are as wide as their numbers: a column's small line (the probing memory under *sum*) no longer added
its width to the number's, which was the gap between *curv* and *sum*.

## Why work passes the cap (answered, not changed)

A seed's first chunk runs whole (with no whole chunk there is nothing to read), priced before the size is bought from
the law's seeds a size below (option C, 2026-12-02 10:08); every later chunk is cut at the budget. In 185 that price
fell short for **93 of 37,726 seeds**, each past its budget in its first chunk, at 1,024 to 16,384, by up to 4.8
times. A price from the law's two sizes below would park them over budget instead: asked as 943.

## Tests

`tests/ui/candidate_smoke.js` (the columns, the count and the queued, `+3` and `+1` with their counts, a press drawn
at once, the fold, the picture's button), `tests/ui/dashboard_smoke.js` (the ladder unlit, `↑k past`, *sum*'s width),
`tests/unit/test_the_folder_s_passphrase_is_an_admin_token.py`, the side by side count in
`test_the_push_table_prices_every_rung_from_64.py`, a count of one and four refused ones in the zone search's
integration test, `.admin-passphrase` in `test_archive_and_ignore_agree.py`. In Chromium, not a gate test: `?snek=`
left the address and went as the token, and the picture came as a PNG of 1,700 by 2,120 pixels, A16 whole.

## For the operator

- **One question** (`docs/ROADMAP.md`, "Questions for the operator"): price a first chunk from the law's two sizes below, as 943?
  Recommended: yes.

## Acceptance, line by line

| what they asked | where it is held |
|---|---|
| the columns, the bars, the count, one button of +3 or +1, a press shown at once | the push table; `candidate_smoke.js` |
| the plots gain a seed when it is read | `LAW_NOW.refresh` |
| a picture to A16; the class box folds | `snapshotLaw`; `place-folded` |
| a passphrase in the address | `admin_link.Passphrase`; its test |
| the gap between curv and sum, the work column unlit, why work passes the cap | `app.js`; `dashboard_smoke.js`; above |
| the full lane green | the Verification below |

## Verification

4581 passed, 41 skipped in 1489.50s (3 lanes at once)
