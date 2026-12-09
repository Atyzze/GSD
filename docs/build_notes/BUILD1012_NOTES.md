# Build 1012: the Top page lists the classes; the Explorer stays, per law

**Type: the pages, at the operator's words of 2026-12-08 12:29 and 14:11** ("make the top page stick to listing the
actual classes themselves ranked by highest N pushed so far at its central law ... whereas explorer remains per law
and doesnt care about classess"; "dont just get rid of the explorer just yet"; at 14:11, "keep building, dont stop
until you reached the build that can heal/integrate the dex from 187 into our latest build"). Made on 1011. No
engine, no schema, no frozen source, no rule of the fleet changes; no output of a law moves.

## What changed

- **The Top page's board is one row a class** (`map.js`, `boardRows`, `classRow`): each class of the register by its
  name and how many zones it holds, the law it shows (its central law, `register.classes[].central`, else the law of
  its zones that reached the largest size, which the row says), its words, and the largest size that law reached here
  and in the dex. The zones no class holds are one row, not classed. A register that carries no classes (before 919's
  second contract) groups its zones by the class each found. The board is ranked by the size reached here (the push's),
  then in the dex, then by name; every column still sorts on a press and filters as typed.
- **The Explorer stays as it is**: a law by its hash, in every campaign it ran in, blind to classes.

## The operator's answers of 14:11, for the builds after

- The fleet's last hour is global, under Now researching (as 1011 made it).
- A law stays where it was found: the blind draw keeps it as campaign 0, the record of where it came from; a class gets
  a dedicated campaign of its own that explores its first, original law (1015).
- The order to the build that heals dex 187 and integrates it into the latest build (1016): each start its own ladder
  and budget (1013), a class keeps its number (1014), a campaign per class (1015).

## The tests

- `tests/ui/dashboard_smoke.js`: the 919 case reads a register with no classes grouped by the class each zone found;
  the leaderboard case (938's, now 1012's) draws one row a class, ranked by the size its central law reached, sorts by
  name both ways, filters by class, by its tick and by size, and keeps the zones no class holds in one row.

## Verification

5084 passed, 41 skipped in 1597.50s (3 lanes at once)
