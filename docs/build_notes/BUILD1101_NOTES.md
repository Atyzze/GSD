# Build 1101: two dexes compared on the Dex page, every difference listed, none cut

**Type: a feature of what the dashboard shows.** Made on 1100. Nothing a study runs changes. 1106 is the build to apply.

The operator, 2026-12-18 10:04: "I do think there should be a page that lets you compare two DEXs and then tells you the difference between them to see if it
made any difference at all"; 2026-12-19 00:57, of the dex's own record of what changed, which lists the first 40 of each kind: "I still would like to be able to
see the difference"; 01:10, the page built before 195.

## Made general, not a new page beside the old one

The Dex page already compared two dexes (1096, `research/landscape.py`, the fold "did anything change in the landscape?"): any two can be chosen, the work runs
in a program of its own with a bar and a time left, and the last twelve are kept. It answered one question, whether the landscape moved beyond what new seeds
alone move, and its lists stopped at 60. Now, beside that answer and judged against nothing, **every difference, law by law** (`landscape.difference`):

| table | what it lists |
|---|---|
| in the later dex alone | every law, the code it was drawn under, the size it was read to, its class |
| in the earlier dex alone | every law and why: the later dex's archive gives the reason from 1104, else "not in the later dex" |
| read to a larger size | every law, from what size to what size |
| of another class | every law, its class before and after |
| a start that ends otherwise | at every size both dexes read, every start whose word moved, a start read on one side alone included |
| a probe value that moved | d_s, d_V and the mean degree of a start that ends in the same word, moved by more than three of its errors, or at all where it has none |

The fold is now called "two dexes compared: did anything change?"; `tools/landscape.py` prints every row after its answer and `--json` keeps them. The
comparison's contract is `gsd-landscape-2`, so a comparison kept from before is made again with its difference.

## Tried on two dexes in hand

194's dexes of 2026-12-18 08:46Z and 23:20Z, the same folder half a day apart (1 min 22 s here, beside a release):

    Nothing changed. All 493 starts of the 72 laws read both ways at N=65,536 end as before; a change in 6.2% of the laws or more would have shown.
    Between the two: 0 laws in the later dex alone, 0 laws in the earlier alone, 213 laws read to a larger size, 0 laws of another class, 0 starts of 0 laws
    ending otherwise at a size both read, and 19 probe values of 3 laws moved by more than 3 errors; every one listed.

The 19 are mean degrees and dimensions of three laws read on more seeds at night, e.g. law 33b449d0ff39 at 65,536 from bcc, its mean degree 5.003 (0.00021)
then 5.002 (0.000057).

Dex 193 is not here, so 193 against 194 waits for it; the dex's own record of the change says 350 laws in, none out, 406 read deeper.

## Tests

`tests/unit/test_two_dexes_say_whether_the_landscape_changed.py`: seventy laws, one gone with an archived reason, one new, 65 read deeper (none cut), one start's
word moved, one value moved past its errors; a value moves by its errors, an exact one by any change. `tests/ui/dashboard_smoke.js`: the fold lists every
table and all 75 rows of one, and a comparison kept from before 1101 shows no empty difference.

## Outputs of a law

None moves: nothing under `engine/`, `scaleflow/`, `measurements/` or `decisions/` changed.

## Verification

5632 passed, 41 skipped in 2912.12s (3 lanes at once); the capacity lane, alone after it: 6 passed in 185.02s (0:03:05)
