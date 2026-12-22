**Type: the pages: the Dex page is a list of classes, and a class has a page of its own; a start that was not read makes no class; a film tells every degree apart and goes on while its energy falls.**

# Build 1126: the Dex page as a list of classes

The operator, 2026-12-21 15:45: "an updated/condensed/simplified dex page that mainly lets you browse through all the CLASSESS and then have a new class page
that then shows the overview/similarities/ranges of all the laws contained within this class". Approved as items 5 and 6 of the roadmap at 16:27; this build
makes the list and the first of the class's page, 1127 the rest. No schema change, no science source moved: 1126 opens a folder of 1123 to 1125 and changes nothing a law runs or is
judged by. A class list appears when the folder next writes its dex.

## A class is whole, or it is not a class yet

A class is what each of a law's eight starts ends as, each word the same at two sizes. Until this build a start that was refused or not read counted as a
word, so one law short of a reading made a class of its own: **104 of dex 195's 182 classes held such a start**. Now `names.numbered_laws` numbers a law only
where all eight starts were read. On that dex:

| | classes | laws |
|---|---|---|
| whole classes, listed | 78 | 628 |
| laws that wait for a start to be read, listed by their words | none (they made 104) | 293 |
| of those: fit one class, several, none | | 78, 149, 66 |
| not read at both sizes from every start, as before | | 139 |

Numbers already given stay: C9 is C9. A law whose words were not whole reads "C?" in its name from the next dex on.

## The Dex page (`/dex`)

A class a row: its number, its laws, its eight starts each with its word, degree and d_s at the largest size at least half its laws were read to, the terms every law
shares or the three most common, the best score, how many of its laws stand apart. Sorted by any of four, found by number, term, word or tag. Below, folded: the
laws that wait, by their words, with the classes they could still turn out to be. Made once when the dex is written (1.5 s on dex 195), kept as rows, asked every
second by a digest and answered with one line until it changes.

**Seen on dex 195**: C171's three laws read as "a line" from seven starts, but the line is under 2% of the graph at 65,536 and its share falls with
size: the rest has come apart. The row now says so ("1% in one piece") wherever a start's largest piece is under half.

## A class's page (`/class/9`)

Each start by size: the middle law's degree, d_s, d_V, d_B, d_w and largest piece, with the least and the most, and how many laws read it. The laws that stand
apart and by what. Its laws, best score first. Its terms and their weights. Its centre and bounds, zones and tags. In C9, the lines, 32 of 79 laws stand apart by the rule on the page,
most often by d_B.

## The page that was the Dex page (`/dex/work`)

What the folder does with its dex: the import, the sync, the work, the push. Linked beside the list's heading. Its class table, and the grouping's own classes with their
second set of names, are gone; what each class's central law must hold is one line there and on the class's page.

## The film

From the handover of 2026-12-22 (`docs/roadmap/pictures/the_film_of_a_run.md`, "Two balls and a waist"), its patch taken as written, with its defaults:

- **Every degree has its colour, and a key counts them.** Four and more edges shared one red.
- **A film goes on while H still falls**, not only while its edge count changes, still to eight times its run at the most.
- **Every piece of 12 nodes or more is laid out** and set beside the largest; before, a ball that came off was drawn as a disc on the rim.
- **"Lowest" H per node only where it is a floor.** It counted degree terms alone, so it stood too high wherever another term lowers H. On dex 195 that is 633 of 1,060 laws; they show none now.
- **A film made by an earlier build can be asked for again**: its seed is offered beside its film.
- `tools/film.py` runs on the fleet's engine; on the Python engine this film took over ten minutes to replay here.

**Checked on the film the operator asked about** (C75 924a~580cf0a7~1cce from random, N=1,024, seed 9), made here on the fleet's engine; every known answer of the handover comes out:

| | the handover | here |
|---|---|---|
| stages, frames | 204, 1,714 | 204, 1,714 |
| carried on | 7,680 to 61,440, the limit, 2,362 edges | the same |
| H per node at 7,680 and 61,440 | 1.3761, 0.8152 | 1.3761, 0.8152 |
| largest piece at 41,667 and 44,003 | 86.7%, 59.4% | 86.7%, 59.4% |
| the last frame | two balls of two colours, apart | the same: 560 nodes of degree 5, 280 of degree 6 |

**A film's thumbnail is its last frame** (the operator, 2026-12-22 00:44). A file manager took a frame from early in the film. Each film now carries its last frame as its cover, and one
command gives it to the films already made, renamed or not, with no frame encoded again: `uv run python tools/film_covers.py <folder>/video`.

## Mended on the way

- **A page at an address of two parts would not load**: the shell named its files from the address it was at. They are named from the home address, and a test asks
  the real web server for every file from every address it serves, with and without a base path.
- `/api/focus` reads its query once, where it did so in six places.

## Folded

Half the build, as asked. The class table and the grouping's classes of the Dex page; Home's leader panel and its bar of the study's hours, which no page had drawn for a
hundred builds while the browser still asked for the hours every fifteen seconds, with their route, their reader (`observability/study_hours.py`) and ten checks; every
function and constant of the pages that nothing calls (17). The program and its pages: 26 files, 575 lines in, 423 out.

## Code

- `classes/pages.py` (new): `made`, `kept`, `listing`, `page`. `resources/ui/classes.js` (new). `classes/reader.py`: `whole`. `operations/dex.py`: the table's laws that wait, contract
  `gsd-class-table-2`. `focus_folds.py`: the written classes are a fold, so the work's page no longer carries them.
- Tests: `test_the_dex_page_lists_the_whole_classes_and_a_class_has_its_own_page.py`, `test_the_page_s_files_load_at_every_address.py`,
  `test_the_classes_are_kept_beside_the_dex_and_answered_by_digest_postgres.py`, and the page checks named 1126.
- `research/film.py` (`gsd-film-3`), `research/degree_screen.floor_per_node`, `operations/films.drawn_as_now`; tests
  `test_a_film_tells_degrees_apart_lays_out_large_pieces_and_follows_a_falling_energy.py` (the handover's), `test_the_lowest_energy_a_film_names_is_a_floor.py`, and the remade film in the
  films' PostgreSQL test. `film.cover`, `tools/film_covers.py` (new), `test_a_film_s_cover_is_its_last_frame.py`.

## What the operator decides

Nothing before 1127. The order of what follows the ten builds is written down as they gave it (`docs/ROADMAP.md`, "After 1131"), with a proposed "done when" for each step and a proposed place
for the schemas; both are theirs to change.

## Verification

5788 passed, 41 skipped in 4131.40s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.64s (0:03:03)
