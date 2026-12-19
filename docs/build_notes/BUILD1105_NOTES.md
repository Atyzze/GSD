# Build 1105: the words and the classes read again in shadow, beside scheme 916; every class that would change listed

**Type: a reading, in shadow.** Made on 1104. Nothing decides by it: the words, classes, zones, scores and decisions are scheme 916's, as they were.
It is there so the operator can see what would change before anything does. 1106 is the build to apply.

## Three ways 916 reads a start that the reviews of 1098 questioned

1. **"A line" read on scraps.** 916 calls a start a line wherever its probes read about one, though the graph is in pieces: in 194's sample 218 of 272
   such starts had their largest piece under half the graph (the review of 1098). The shadow calls a line in pieces **dark**.
2. **"Kept" read off the lattice's own degree.** 916 calls a lattice start kept wherever its probes read the lattice's own dimension, though its degree
   thinned or thickened past the 916 band, or it broke. The shadow calls it **another**.
3. **A start at the cap** is read full where every one of its seeds ended at the cap (1102's ends).

And **a class at the largest size**: 916's class is read at N=4,096; the shadow's at the largest size where all eight starts read.

`research/behaviours.shadow_state`, `shadow_words`, `class_at_the_largest`, `shadow_classes`; the words' cells are 916's own (`behaviours.cells`), so a
reading in shadow starts from exactly what 916 read.

## Every class that would change, on 194's last bundle

`tools/shadow_classes.py study_194_2026-12-18T23-22-45Z.tar.zst`:

    262 of the 616 laws a space probe reads at N=4,096 or above would change class: the class of scheme 916 at N=4,096, and the shadow's at the
    largest size where all eight starts read; no start's end was recorded in this bundle (before 1102), so the shadow reads none full
      171 read to read
      91 unread to read
      132 by the words alone (the shadow's class at N=4,096), 210 by the size alone (916's class at the largest size where all eight starts read)

80 change both ways. The commonest: 33 laws from LLLLLLLL to DDDDDDDD (lines on scraps, and at 65,536), 31 from EDDDDKDA to EDDDDADA and 22 from
DDDDDDKD to DDDDDDAD (a lattice kept off its degree), 30 with no class at 4,096 to EDDDDDDD at a larger size. Every one is named by the tool; its
`--json` keeps them.

## What it waits on

Whether the words move to the shadow is the operator's call (`docs/ROADMAP.md`), with this list in front of them. 195's reader reports both (1106).

## Tests

`tests/unit/test_the_words_and_classes_are_read_again_in_shadow.py`: the shadow's names are 916's; a line on scraps is dark, on a whole graph a line;
a lattice kept off its degree is another, kept rewired at its degree stays kept; the class is read at the largest size all eight starts read; every law
that would change is listed with whether by the words or the size; the tool's words.

## Outputs of a law

None moves. `research/behaviours.py` is a reader held by the freeze (1103): `tools/science_freeze.py --write`.

## Verification

5648 passed, 41 skipped in 1900.63s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.85s (0:03:03)
