# Build 932: classes, the unit of the result, under names that do not move

**Type: a naming and page build, on the operator's words of 2026-12-02 09:24 ("perhaps of calling it zones, we need
to call it classes, since my bet is they'll have multiple zones showing identical behavior") and the plan of 10:08.**
Made on 931. It changes how outcomes, classes and zones are named and how the Top and Dex pages group them; it moves
no frozen source and no reading, score, gate or decision, and no zone is chosen in another order. **It is for the
next study**: applied to a running folder its classes take their new names once, at the next grouping.

## Why the names moved

* `universality.found` named an outcome O and its place in a sort of every reading, and a class K and its place
  by laws: one larger class found later pushed every name below it down by one (K11 became K12).
* A candidate zone was named by its place in the search's order (`conditions.consolidated` numbers them as it
  orders them), and the register numbered its zones again by its own order: "zone 22" on the Dex page and zone 9
  on the Top page could be one zone or two.
* The Top page listed the 40 deepest zones; the Dex page had two class tables, the scheme's words and the
  classes found, side by side.

## What changed

* **A registry of names** (`operations/names.py`, the flag `kept_names`): a zone keeps the number it was first
  given, found by its class's words, terms and dynamics (a region by its centre, a law alone by its id); an outcome
  keeps its name while a new reading of it is the same outcome; a new outcome is named `O` and a hash of its word and
  (d_s, d_V, d_w) to one decimal, a new class `K` and a hash of the outcomes it reaches, so two folders that find the
  same outcomes give them the same names. Saved merged (a key another writer saved is kept, a number taken twice is
  moved), seeded once from the dex read in, carried in the dex the folder writes.
* **One number a zone on every page**: the grouping numbers its zones from the registry and keeps the search's order
  apart as `rank`, which alone orders the search (`dex_groups.order_of`); the register numbers its zones from the
  same registry. The law page and the focus say "zone 4 of the Dex and Top pages, class K…".
* **The Top page by class** (`register.by_class`, `gsd-register-top-2`): every class, its outcomes in words, its
  zones folded under it, the scheme's words for them, how deep it was read in the dex and here, how many zones are
  verified and mapped, and its central law (the deepest verified central law among its zones); then the zones no
  class holds yet. Every zone is listed, not the 40 deepest.
* **The Dex page's classes in one table** (`classTable`): each found class with the scheme's words beside it, what
  parks it, its zones searched of those offered, and its zones and laws; the outcomes fold stays beside it.

## What moves

* Outcome and class names (`O3` becomes `O`+hash, `K11` becomes `K`+hash) once in a folder, and never again; zone
  numbers on the Dex page become the register's. The search's order does not change (`rank`).
* The Top page's register contract (`gsd-register-top-2`): `classes` and `unclassed` beside `zones`.
* No frozen source, schema, engine, reading, score, gate or decision.

## What it does not do

* It does not name a class in words of its own: its name is a code and its words are its outcomes'.
* A scheme class (the words that park) is still numbered by its rank; it is a description now, not a name.
* Study 184's dex, written on 927, carries no registry: its classes read as K1 to K46 by rank until a folder on 932
  groups them and names them.

## Acceptance, line by line

| what | where it is held |
|---|---|
| two dexes written apart name every class and zone alike: a larger class found later moves no name, zones in another order keep their numbers | `tests/unit/test_classes_and_zones_keep_their_names_as_the_dex_grows.py` |
| a number two writers took is not taken twice; with no registry the names are ranks, as before | the same |
| the Top page lists every class with its zones under it and the zones no class holds apart; a class's central law is its deepest verified | the same, and `tests/ui/dashboard_smoke.js` (932's two checks) |
| on 184's dex the Top page lists its 46 classes with their 103 zones under them and its 8 zones no class holds apart; zone 9 in its class with its central law 02c582c1 | read by hand: `register.top` on the dex of 08:09Z |
| the Dex page's one class table | `tests/ui/dashboard_smoke.js` |
| a law names its class and zone by the names that do not move | `tests/unit/test_a_dex_row_opens_on_the_centre_searched_and_a_dex_says_what_it_adds.py`, `tests/ui/candidate_smoke.js` |
| the full lane green | the Verification below |

## Verification

4530 passed, 41 skipped in 1313.47s (3 lanes at once)
