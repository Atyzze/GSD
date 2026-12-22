# The page of the dex's work, in nine boxes

**Since 1126 the Dex page is a list of classes** at `/dex`, each with a page of its own at `/class/<n>` (`docs/ARCHITECTURE.md`, "The Dex page is a
list of classes"). What this document describes, what the folder does with its dex, is at `/dex/work`, one box fewer: its box of classes and the grouping's
own classes went, and what every centre must hold is a line in the first box. The rest of this page is as it was written.

**Since 1133 `/dex` opens on a box, "Checking the dex"**: the laws being checked and the size they are checked to, a bar, the size that runs with the laws through it, the time left of this size, of the
next and of all, each with its range; a button for each larger size with what it costs; and the watched folder with a line and a bar for each dex in it. Its link, "details", opens `/dex/work`,
which nothing else names. There the strip of steps is drawn only for a study that lists laws of its own; without one the sizes stand in one line, and the Top page no longer says the same again.

Written at 1061, at the operator's word of 2026-12-12 00:56 (`docs/HISTORY.md`): the page "needs to be simplified, it
is way too many long tables, bring it back down to home-page in terms of boxes and then double it". This page says
what the Dex page was, measured on the operator's own data, the rules it was made again by, what each box holds, and
what the rework did not do. How the page is drawn: `graph_scale_dynamics/resources/ui/index.html` (its shell),
`map.js` (what each box draws), `system.css` (`.dex-hero`, `.dex-scroll`, `.dex-fold`, `.dex-tiles`).

## What it was at 1060, measured

Drawn here from the operator's bundle `study_192_2026-12-11T23-40-06Z` (its focus as the folder kept it) and the
dex `dex_192_2026-12-11T23-53-06Z`, at the operator's window of 2,220 by 1,306 pixels, in Chromium. The fleet's live
rows (the sync's phases, the runs under way) are not in a bundle, so both pages are a little shorter here than on the
host, by the same rows.

| | 1060 | 1061 |
|---|---|---|
| boxes (Home has 5) | 14 | 10 |
| height as it opens | 35,842 px, 27.4 windows | 3,105 px, 2.4 windows |
| tables not behind a closed fold | 47, with 1,233 rows | 6, with 123 rows |
| height with every fold open | 56,797 to 64,180 px by width | 11,366 to 14,196 px |
| a table wider than its box, at 1,024 px | the zones' table, by 29 px | none |

The page's answer, `/api/focus`, is 2.1 MB of JSON on this data (the focus 1.48 MB, the grouping 0.50 MB), read
every four seconds. On the host, from the bundle's own dashboard record (1,377 answers): 217 ms at the median, 615 ms
at the median minute's 99th percentile, 10.6 s at the worst, against 51 ms for Home's overview; 70 ms on the morning
of the 11th, 320 to 450 ms by midnight.

Where the height was: the class table of the register 8,763 px (67 classes, each row its bounds), the mapped zones
7,373 px (28 tables, one a zone), the laws whose focus ended 5,738 px (174), the import box 4,126 px (the zones dealt
with, 127 rows, under the uploads), the queue 3,964 px (100 laws), the grouping 3,601 px.

What it said more than once: the classes three times (the register's eight words, the grouping's own classes, and
the Top page); the zones in six lists (dealt with, grouped, mapped, the queue, ended, focus next); the dex in one
sentence of about 150 words, every count and every timing in it; what the folder is doing in the sync's phases and
again in the register's five rows. Four paragraphs under headings said how the page works. And one thing it did not
say: the law pushed now read "pushing now" while it waited, so the push that stood for five and a half hours on the
11th (1061's notes) showed nowhere on this page.

## The rules it was made again by

1. **Ten boxes, twice Home's five**, in the order a dex moves through the folder: what it holds, what comes in, the
   sync, the work, the focus, the push, the classes, the zones, the record read again, what the classes tell. A thing
   added to the page goes into the box it belongs to (`tests/unit/test_the_dex_page_is_ten_boxes.py`).
2. **A box opens on its numbers**, tiles or one line, not on a table.
3. **A list that grows with the study** scrolls inside its box, 22 lines high, as Home's Top 100 does, or waits
   behind a fold that says how many rows it holds. Every fold opens closed; the shell holds the folds, so a redraw
   never closes one.
4. **What agrees is a count, what does not is named**: the 529 laws of the dex that read again as recorded are
   behind a fold, the 15 that read otherwise stand open, by law.
5. **A how-to is on its heading's own line** (its mouse-over), never a paragraph under it.
6. **Nothing is lost**: every table of 1060 is on the page, in the box it belongs to. A button stays where it acts.

## The strip across the top (1075)

Above the ten boxes, not a box of its own: one strip of steps in the order a dex moves through the folder, import,
re-run, classify, bounds, push, then one step for each entry of the measurement register that asks something of the
central laws (heal, today), then dex written (`operations/dex_strip.py`, `gsd-dex-strip-1`, drawn by `stripPanel` into
`mapStrip`). The steps after push come from the register file (`measurement_register.steps`), so a second requirement
is a step with no page edit. Each step shows done of its total and a bar; the first step not done is lit; under the
strip, one line for each step at work says what runs now (the phase's own words, the central laws that hold it with
the seed readings owed and under way, or when the dex was last written); a step's explanation is on its mouse-over.
The five phases' table, with each phase's time, what is left and when it ends, waits folded in "Syncing to the dex"
(`dexPhasesFold`), its fold kept open across a poll. The phases are named as the steps (`dex_groups.PHASES`); their
stored keys (`read`, `verify`, `class`, `zone`, `push`) stay, as do the dex's.

## The boxes (nine since 1126)

| box | opens on | behind its folds |
|---|---|---|
| The dex | tiles (zones, laws, readings, zones verified here, classes found), the last dex and its button, the register's five rows of what it is doing, what every centre must hold | what this dex adds, how it is written and kept (the rule, what the write took, the folder), the classes in the order found, merge dexes |
| In: the import folder | the folder with its buttons, each file in it as taken, waiting a pass, let go or refused (no tick or button since 1070); a run-on list when a bundle names one | |
| Syncing to the dex | what the check and the grouping found, how each dex was read in, the sizes still to run | the five phases, each a row (1075) |
| Working now | what the focus does, the fleet's order, the work by kind, each law with a run under way | the focus's settings, each run under way |
| In focus | the law or zone in focus and its search | focus next, the queue, ended |
| The push | the law pushed now, what it waits on and for how long, the list | pushes ended |
| Zones | the zone choice and its tally, how far the zoning is, the candidate zones with their light | the candidates for the next zone, the laws alone, the zones dealt with, the mapped zones' ranges, how to read a light |
| The record read again | each record's seeds by size (verified, healed, read apart, refused, unread), the laws read otherwise by name | the dex's laws as they read again |
| What the classes tell | one line each: how few rules tell the classes, the early gate, the lucky hits, the scouts | each one's table, the universality classes, the outcomes, the scheme |

Two mends came with it. **The push's first line**: a law that waits says so with since when, on the box's first line
and in its own row ("pushing now · waits for 5 h 28 min: ..."); the listing carries `waits_since`
(`operations/push.py`). **The zones' table at 1,024 px**: its term names may break, so it fits its box at every
width the pages are read at.

## What the rework did not do

- **The zones' box is "Class ranges"** since 1078 (the operator, 2026-12-13 14:31: "'zone' is ... too generic"), its
  folds and head saying class ranges; the stored keys keep the word.
- **The answer was whole**: `/api/focus` sent every list, 2.1 MB, whether its fold was open or not. Since 1076 it
  carries what the boxes and the strip show (`operations/focus_folds.py`, `gsd-focus-folds-1`): fourteen folds leave
  their rows out and keep their count under `folded`, and `map.js` reads an open fold's rows from
  `/api/focus/fold?name=` with each new payload, letting them go when it closes. A zone of one law keeps its number,
  status, laws and class, a class its number, name and whether it is parked; its light, bar and the rest come with the
  fold of the laws alone, which the grouping's classes also read when they open. On 193's first bundle's focus the
  page's parts are 180 kB of 1.7 MB, drawn the same in every box but the closed folds; the laws read otherwise wait
  closed with their count.
- **The grouping's own classes** (found by the outcomes their starts reach, 31 on this dex) stayed, folded, beside the
  register's 67 classes of eight words until 1126; the pages name the numbered classes alone since.
- **Working now and Home's Now researching** both list the runs under way; one of them could read the other.
- **The Top page and the Explorer** are as they were (`docs/agent/past/PLAN_1061.md`, 1067).

## Seeing it without a host

The payload is made from a bundle's `focus.json` by the folder's own readers (`focus.reading_of`,
`dex_groups.reading`, `push.listing`) and from a dex's manifest (`dex.class_rows` on its `document`); the page is
drawn by loading the shell with `system.js`, `term_visual.js` and `map.js` in Chromium and calling
`GSD_MAP.render(payload)`; since 1076 `focus_folds.slim` of it is what `/api/focus` sends, a fold's rows served by
`focus_folds.fold` (a page that draws it stubs `fetch` with them). The checks that hold it:
`tests/ui/dashboard_smoke.js` (the checks named 1061 and 1076), `tests/unit/test_the_dex_page_is_ten_boxes.py`,
`tests/unit/test_layout_check.py`, `tests/unit/test_the_focus_payload_carries_its_boxes_and_a_fold_s_rows_come_when_it_opens.py`.
