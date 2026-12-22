**Type: the pages: a class's page says what tells it from the classes nearest to it, lists each law apart once, and shows the films of its laws by their last frame; a class has one name.**

# Build 1127: the rest of a class's page

The operator, 2026-12-21 15:45: "a new class page that then shows the overview/similarities/ranges of all the laws contained within this class". Approved as item 6 of the roadmap at 16:27;
1126 made the page's first cut. No schema change, no science source moved: 1127 opens a folder of 1123 to 1126 and changes nothing a law runs or is judged by.

## What tells a class from its nearest ones

For the three classes of five laws or more whose eight words differ in the fewest starts, the one number of a law (its beta, locality or share of swaps, a term's weight or its k) and
the threshold that best part the two, with the share of each class on that side (`classes/nearest.py`). Told apart means at least 90% of the one and at most 10% of the other; else the page
says no single number does, and gives the best. On dex 195, 36 pairs of classes are compared: 23 are told apart by one number, 13 are not.

**Ten of the 23 are told by the weight of induced squares.** It goes with the triangular start: of the 148 laws that keep that start, 143 weigh induced squares positively, 5 do not have the
term and none weighs them negatively. It is not the whole of it: 17 laws with a positive weight do not keep it. Counting one law of each searched zone, since a zone's laws are near
copies: 50 of 52 that keep it have a positive weight, and 17 of the 67 with a positive weight do not keep it.

## The rest of the page

- **A law apart is one row**, with where it lies farthest from the class and how many more readings are far; C9 listed 32 laws in 195 rows.
- **The films of the class's laws**, by start, each shown by its last frame and played in place.
- **How its laws' graphs look**, by look and start, in place of a list of every tag.
- On a phone the tables scroll in their box and the page does not.

## One name for a class

The number. The law page's class line opens the class's page by it (C9) and says its eight words; the older scheme's name, the K codes and the grouping's own class numbers, which looked
like C numbers and were not, are off the law page and the page of the dex's work.

## Films

- **A film renamed in `video/` is there.** A slot that started looked for each film by its exact name, so one renamed "knot_d2.013_334e~..." got a second copy beside it. Any name that
  ends as the film was named now counts.
- **Films made before 1126 get their last frame as their cover** when a slot starts, one slot doing it for all (about 2 s a film).

## Folded

- The Dex page's own merge of dexes, which no page had offered since 1070: its claim, its process, its route and its tests. `tools/dex.py make` stays the one merge.
- The program: 12 files, 208 lines in, 170 out; the tests 182 in, 173 out.

## Mended on the way

A dex's writer asked for its name in the instant it starts reads as nothing, so a press to write again could be refused with "a process this page cannot stop". It is asked again for a
second (`dex_writer._command`). Seen here once, on a busy machine.

## Code

- `classes/nearest.py` (new); `classes/pages.py`, contract `gsd-class-pages-2`; `operations/films.py`: `named_for`, `covered`, `keep_every_film_once`, `of_laws`, the part `cover`;
  `research/film.last_frame`; `GET /api/focus/class-films?number=`.
- Tests: `test_a_class_s_nearest_classes_are_told_apart_by_one_number.py`; the films' PostgreSQL test on covers and renamed films; the page checks named 1127.

## What the operator decides

Nothing new.

## Verification

5793 passed, 41 skipped in 4155.29s (3 lanes at once); the capacity lane, alone after it: 6 passed in 184.20s (0:03:04)
