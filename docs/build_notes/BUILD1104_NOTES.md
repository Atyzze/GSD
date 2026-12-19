# Build 1104: who is in the dex; a law read and found empty of space goes to its archive, with the reason, and is not run

**Type: a feature of the dex.** Made on 1103. A study that reads a dex in runs none of its archive. 1106 is the build to apply.

The operator, 2026-12-19 00:57: "this means the dex just keeps growing and now holds multiple sets of data? when do laws ever leave?"; "How did empty laws even
make it into the dex??"; and of what the dex is for, "selecting/finding all the patterns in the blind draw laws where some of the probes return values".
01:10: "agree with the recommendations", the rule below.

## The rule

**A law is in the dex where a space probe (d_s, d_V or d_B) reads at N=4,096 or above, from at least one of its starts.** A law read at 4,096 or above on
three seeds that no space probe read there goes to the dex's archive; a law not read at 4,096 yet is not judged, and stays in the dex and runs. The archive: its record stays, it is not counted among the dex's laws, and no study that reads the dex runs it, unless the operator presses "run again", as for
a law kept as a record only since 1097. It is the same test, made general (`operations/retired.py`): 1097 kept apart a law with nothing left to read at
4,096; 1104 keeps apart, beside it, a law nothing read (`retired.unread`, `kept_apart`). Both are made each time a dex is written and each time one is read
in, and each says why (`retired.UNREAD`).

The first release of this build failed on 26 tests of the dex read in (the release of 04:24Z): it had archived a law with no reading at 4,096 at all, so a
dex read in before its laws reached 4,096 would have run none of them, and 82 laws of dex 194 that 194 stopped below 4,096 (41 of them only because its
start from empty refused the size for the seven others, which 195's rules mend) would never have run again. Only a law read there is judged
(`retired.judged`, three seeds at N=4,096 or above, as no reading stands on fewer).

A law with nothing left to read that a probe did read stays in the dex though it is not run: two in dex 194.

## Dex 194 written again

`tools/dex.py make dex_194_2026-12-18T23-20-51Z.tar.zst` on this build (1 min 13 s here):

    counts: 1,060 laws, 754 in the dex, 306 in its archive; 308 not run (the archive and the two above)
    187 laws kept as a record only, nothing left to read at N=4,096: a study that reads this dex does not run them
    306 laws in the dex's archive, not in the dex: no space probe read them at N=4,096 or above, 185 of them with nothing left to read too
        (121 of them since the dex read in): kept as a record only and not run

So the 104 laws of the class "nothing left", all of them 194's sample laws, are in the archive, with 139 more of 194's 350 samples and 63 of dex 193. Of the
754 in the dex, 672 a space probe reads at 4,096 or above and 82 were not read at 4,096 on three seeds.

## Where it shows

- The dex's counts gain `members` and `archived` (`dex.document`).
- The Dex page's fold of laws not run is now "the archive and the records only", each law with why; a law of the archive is marked so.
- The compare page (1101) compares the two dexes' members: a law the later dex archived is "in the earlier dex alone", with its reason; a law it took back
  is "in the later dex alone".

## Not here yet

The dex's classes and zones are still made over every law it holds, archive included; 1105 reads the classes of its members in shadow beside them.

## Tests

`tests/unit/test_a_law_with_nothing_left_to_read_is_kept_as_a_record_and_not_run_again.py`: a probe read from one start at 4,096 keeps a law in; a law read only
below 4,096, or on fewer than three seeds, is not judged and runs; a law with nothing left to read keeps that reason; a law pressed to run again runs until it is read again; a dex read in holds an archived
law; the mark is made where a dex is written and says so. `tests/unit/test_two_dexes_say_whether_the_landscape_changed.py`: a law the later dex archived is
out with its reason, one it took back is in.

## Outputs of a law

None moves: nothing under `engine/`, `scaleflow/`, `measurements/` or `decisions/` changed. `operations/retired.py` is a reader held by the freeze (1103):
`tools/science_freeze.py --write`.

## Verification

5642 passed, 41 skipped in 2447.82s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.33s (0:03:03)
