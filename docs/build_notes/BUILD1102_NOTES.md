# Build 1102: each start's end is kept beside its cells, in shadow; a start at the cap reads full there

**Type: a feature of what a reading keeps.** Made on 1101. The record of now (`per_start`) is unchanged and decides everything it decided; a second record
beside it keeps what it dropped. 1106 is the build to apply.

## What the record of now dropped

A size's reading keeps each start's numbers (`observability/rung_starts.py`, `per_start`): mean and error of eleven quantities. It kept nothing of how a start
ended. A start whose seeds all ended at the mean-degree cap was either refused, so it had no cells and no word, or kept cells at the cap, which scheme 916
reads as **dark**. In 194's last bundle that was 257 starts of 88 laws at 65,536: 88 without a word, 169 called dark (1099's reading). Its words never say
"full", though "full" is one of the six.

## The shadow

`rung_starts.ends_of` keeps, for each start of a size, `at_cap` (its seeds that ended at the cap, of how many), `moved` (its accepted moves an edge) and
`refused` (why it was refused); a refused start keeps its count and its reason, never a measured number, as 1092 held a refused rung. The rung's summary carries
it under each start's block, the study tables' rung rows carry it as `start_ends` beside `per_start`, and the register passes it on with a reading read in
(`register.READING_APART`: two readings that differ only in it are the same reading). `behaviours.shadow_words` reads 916's words and calls a start whose every
seed ended at the cap **full**; a start some of whose seeds did is read as 916 reads it.

Nothing decides by the shadow: not the score, the gates, the decisions, the classes or the dex's words. 195's reader reports both records side by side (1106);
the words move to the shadow only on the operator's word (`docs/ROADMAP.md`).

## On a law of 194's list

Law 325cfbd9 at N=1,024 on seeds 18 to 20 (194's design, the Rust engine), every seed ended at the cap:

    record of now (per_start): []
    shadow record (start_ends): {"empty": {"at_cap": [3, 3], "refused": "DEGREE_CAP"}, "given": {"at_cap": [3, 3], "refused": "DEGREE_CAP"},
                                 "bcc": {"at_cap": [0, 3], "refused": "DEGREE_CAP"}, ... the other four lattices alike}
    words of 916: {}
    shadow words: {"empty": "full", "given": "full"}

The lattice starts are refused because their seeds ended when the chain from empty reached the cap; they say nothing, as before.

## Tests

`tests/unit/test_each_start_s_end_is_kept_beside_its_cells.py`: a refused start at the cap keeps its count and reason and no cells, the record of now unchanged;
a rung that says nothing of its ends gives no record; the shadow reads full where every seed ended at the cap, 916's word elsewhere; a reading read in takes its
twin's ends, and two readings that differ only in them are one reading. `tests/unit/test_each_start_s_numbers_are_kept_with_its_rung.py` holds that a refused
start's end holds no measured number.

## Outputs of a law

`tools/outputs_of_a_law.py --against` the record 1099 wrote: 0 outputs changed. A rung's summary gains each start's `ends`, the study tables' rung rows
`start_ends`, and a dex written on this build carries it in its readings as a new column (`dex3` takes its columns from the rows).

## Verification

5636 passed, 41 skipped in 2416.71s (3 lanes at once); the capacity lane, alone after it: 6 passed in 183.68s (0:03:03)
