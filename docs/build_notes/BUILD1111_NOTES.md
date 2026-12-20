**Type: what the dex carries beside each class, and two statistics of the comparison of two dexes; nothing a run records, claims or decides changes, and no class moves.**

# Build 1111: the richer words beside each law's class; the landscape's statistics

The operator, 2026-12-20 00:23: "please keep building until 1111 and tomorrow when I wake up, I'll apply 1111, and then generate the
study bundle and final dex". So 1111 is the build that writes 195's last dex of the night's plan, and what it adds is what that dex
should carry.

## The richer words beside each law's class (the build map's decision 8, its recommended option)

Each law's entry in the dex the folder writes carries `tags` beside its `classes`: what each start's word holds at the size the class
is read at, as `start: tag`, from the reader 1110 holds in shadow (`research/richer_words.py`): a dark start by why (in pieces, a random
graph at its degree by the catalogue's bound, unread otherwise), a line on pieces or on a giant, and every start's shape from its
curvature (a web, branching, flat, triangled, clumps). The class table counts its members' tags on each class's row (`tags`, with
`tags_rule`). The class key is the eight settled words as before: no class moves, no number changes, and a tag never enters a key
(`operations/dex.with_classes`, `class_table`, `TAGS_RULE`). Where the scheme in force names no shaper, the shape is read from the
curvature all the same, so the tags do not depend on the scheme's choice of parts.

The night's dex made again with 1111's writer (`tools/dex.py make` on `dex_195_2026-12-20T00-16-05+0100`, here): 1,060 laws, 169
classes, 189 laws not classed, the same classes with the same words and members as the folder's own dex; 775 laws carry tags, the commonest a random graph at its degree 1,729, flat
1,108, branching 812, in pieces 605, a web 584, on a giant 469, triangled 469, on pieces 429, unread otherwise 409, clumps 141 (each a
start of a law). Its class C3, the first row: bcc a random graph at its degree on 72 of its members, bcc a web on 64.

**On the Dex page** each class's name says its members' tags on hover, and one box above the class table finds a class by any word or
tag ("find a word or tag": `in pieces`, `bcc: kept`, `a web`), the rows that do not hold it hidden, the text kept through the page's
redraws (`map.js`, `classMatches`, `tagsTitle`).

## The landscape's statistics (the outside review of 2026-12-18)

Two faults of `research/landscape.py`, held by the freeze and re-anchored:

- **A p of zero from an expectation of zero.** A combination of the eight words that no law showed before was weighed by a Poisson tail
  on an expectation read off the chance pairs; where no chance pair showed a new combination the expectation was zero, and one law found
  gave p = 0 and a verdict of changed. It is now weighed by the same one-sided exact count as the words (`fisher`: laws found among the
  laws read both ways against new combinations among the chance pairs drawn). One law found where none of 40 chance pairs showed one now
  gives p = 0.5.
- **A verdict of nothing where chance was not drawn.** With 30 laws or more read both ways and some moved, the verdict was nothing even
  where no law had been read twice to measure chance. It is now too few to say (`few`, `why: chance`), with its own headline. Nothing
  moved at all stays nothing: a change would have shown, chance or not.

Dex 194 against the night's dex, on 1110's statistics and on 1111's: the same first line, "Nothing changed beyond chance: 1 of 582 laws
read both ways at N=4,096 moved, and new seeds alone move 3 of 174", 0 combinations no law of 194 showed where chance alone gives about 12,
and 69,107 runs of 754 laws made again to N=16,384, all the same to the last move. Neither fault touched this comparison.

## Tests

- Added: each law's tags beside its class and the class's tag counts, no class moved by them, the tags the reader's of 1110
  (`test_a_dex_classes_every_law_from_its_own_readings.py`); a combination no chance pair showed weighed against the pairs drawn and
  never given a p of zero, laws that moved with chance on too few laws read too few and none moved read nothing
  (`test_two_dexes_say_whether_the_landscape_changed.py`, its Poisson known answers replaced by the exact count's); the Dex page's tags on
  hover and the class search (`tests/ui/dashboard_smoke.js`).

## Verification

5724 passed, 41 skipped in 1512.46s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.40s (0:03:03)
