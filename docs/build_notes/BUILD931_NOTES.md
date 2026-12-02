# Build 931: verified before zoned, every tick says its failure, and study 185

**Type: a loop build and a study design, on the operator's words of 2026-12-02 09:24 ("'read in' is not the same as
verified is it?") and the plan of 10:08.** Made on 930. It changes what a folder does with a dex it takes as recorded
before its zoning, and how the controller says a failing tick; it moves no frozen source and no reading, class,
score, gate or decision. **It is not for study 184's folder**: 184 is past its check, and nothing here changes a
zoning under way; it is for the study after it, 185, designed here.

## What was missing

* **A dex taken as recorded was trusted whole.** `register.mode_for` takes a dex of this science and host model
  as recorded, and before 931 nothing of it ran again but the laws the record read from one seed: in 184, 12 of
  311. The zone search later ran a zone's centre and compared it, but only as each zone was chosen, so a reading
  that had changed would have been found halfway through the map. "One reading a zone", which the folder already
  ran for a dex of another host, was not asked of its own.
* **A zone the second size draws apart had no reading here at all**: the classes are read again at 16,384, a class
  that splits makes a new zone, and none of its laws had run in this folder.
* **A centre read again here could not be searched.** A law confirmed by a run in the edges' campaign is no longer
  carried, so the search found no reading in the dex's campaign and none as recorded: it waited until its wait
  was given up. No study had reached it, since only a dex of another host made such a run.
* **The push's ladder, the paper's shadow, the scouts and the dex pass** wrote a failure to the controller's log
  and nowhere else; 927 put only the focus's step on Home and in the bundle.

## What changed

* **Verified before zoned** (`register.SAMPLED`, `register.begin`): a dex taken as recorded owes one reading a zone
  from its read in, as one of another host did. Once the check ends and the dex is grouped, one carried law of
  every zone the folder can run (`one_of_each`, a law that cannot run left out) is bought whole in the edges'
  campaign to the check's size on the record's own seeds and judged chain by chain (`dex_check.read_again`). The
  second size and the first zone wait for it. After the second size, a zone it drew apart that has no reading
  here has one run before the first choice (`register.DRAWN_WHY`).
* **A difference is a reading, not an error**: a law whose chains differ and whose starts read otherwise is filed
  `otherwise` with where, its law stays carried and is never denied, and its zone is searched as the rest; one
  whose chains differ and whose readings agree within the probes' tolerances is filed so, and not to the bit.
* **The Dex page counts the sample from the read in** (`register.to_read_again`): the verify phase holds the laws
  being read and those owed, priced from the record's timings before a seed of them runs; the check's title and the
  words say "one reading a zone run here again ... before the zoning".
* **A centre read again elsewhere is read where it ran** (`zone_search.read_again_in`).
* **Every tick says its failure** (`operations/ticks.py`): the push's ladder, the paper's shadow, the scouts and the
  dex pass each run through `ticks.run`, which files a failing tick with its count, error and the last line of the
  tree it went through, clears it when it passes, and lets the others run; Home shows it in red
  (`CONTROLLER_TICK_FAILING`) and the bundle carries it in `focus.json`'s `ticks`, every failure counted after it
  passed.
* **Study 185** (`study_185_design.json`, `study_185_criterion.json`, `tools/study_185_reading.py`): 184's design on
  four new seeds, the dex 184 writes once its zoning is done read in as recorded and verified first. Its criterion
  is 184's with P1 "every zone verified before the first zone, none read otherwise, 95% to the bit" and P3's band
  from 184's 23 (18 to 30); P2 and P4 to P9 are 184's, kept until 184's last bundle is read.

## What moves

* A study that reads a dex as recorded runs one law a zone before its zoning: on 184's dex about 100 zones, three
  seeds each to 4,096 on the edges' campaign, before the second size. The zoning starts later by that much and its
  map rests on readings made here.
* `register.MODE_WORDS` and `mode_for`'s words for as recorded; the controller's failure events carry `where` and
  `times`; the bundle's `focus.json` gains `ticks`.
* `tests/fixtures/committed_readings.json` gains two lines, the hashes of `study_185_design.json` and
  `study_185_criterion.json`; no line before them moves.
* No frozen source, schema, engine, reading, class, score, gate or decision.

## What it does not do

* It does not read a zone otherwise on a chain alone: a chain that differs with readings that agree is "within the
  probes' tolerances", as 918 set; P1 of 185 asks 95% to the bit, so such a zone counts against it.
* A dex taken as recorded cannot be trusted whole any more: no plan word turns the sample off.
* Study 185 is not started: it waits on 184's last dex.

## Acceptance, line by line

| what | where it is held |
|---|---|
| a made-up study reading a dex as recorded verifies one reading a zone before its first zone choice, nothing bought one size up before | `tests/integration/test_a_register_of_this_host_and_science_is_read_in_with_no_law_run_again_postgres.py`, its last test |
| a difference planted in a test is caught and named, the law not denied, the zoning goes on | the same |
| a dex like 184's read in by a test, every zone to the bit; a zone the second size draws apart read before the first choice; its centre searched from where it ran | the same, its first test |
| a law read from one seed is its zone's reading; the keepers' zone has one read here | the same, its one-seed test |
| every tick of the controller says its failure, clears it when it passes, and the others run | `tests/unit/test_every_tick_of_the_controller_says_its_failure_and_the_others_go_on.py` |
| the bundle carries the ticks | `tests/unit/test_one_bundle_for_the_whole_study.py` |
| study 185's design is 184's on new seeds, its criterion and reader agree | `tests/unit/test_study_185_verifies_the_dex_it_takes_as_recorded_before_its_zoning.py` |
| the full lane green | the Verification below |

## Verification

4527 passed, 41 skipped in 1303.40s (3 lanes at once)
