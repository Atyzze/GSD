# Build 1001: the controls given up, a law hand fed through the import folder, the dex the control

**Type: a change to what a study's folder is given and to what its import folder reads** (the operator, 2026-12-07
09:55: "why is there a control showing up in the now researching? I thought we decided to ditch controls in favor of
learning to rely on the dex itself as our control? ... perhaps we just need a rebrand from 'control' to 'hand fed' ...
want to hand feed it a 'control'? then just add it to the dex and it'll automatically pick it up and verify/rerun/load
into your entire data pool"; 14:13: "we want to ditch the control campaigns, our dex becomes the control on the first
successfull completion, we will retain its classification order as its discovered them"). Made on 1000. No frozen
source, no engine, no schema; what a new folder is given changes, and what an import folder reads.

## What changed

**No new folder is given the standing controls.** `standing_controls.ensure`, which the fleet start runs
(`scratch_relief.at_fleet_start`), makes nothing now (`NOT_MADE`); a folder that holds the controls' campaign keeps
it as it is and is given only a law of theirs it lacks (189's, made by 998, runs on as it was made). What only the
making needed is gone: the campaign's cap at the study's top (962, `top_of`, `study_top`, `capped`), its exemption
from the promising bar at making (637, `exempt_from_the_bar`: a kept campaign carries it in its own spec, and the
engine still reads it there), the study's criterion stamped at making (`judged_in_the_study`), the test of a study's
folder (`a_study_s_folder`) and the record of what was made (`var/controls/made.json`, `made`: with nothing made
there is nothing not to make again).

**A law is hand fed through the import folder** (`operations/hand_fed.py`). A `.json` file put in a study's import
folder, beside where a dex goes, holding a list of laws (`[spec, ...]`, or `{"laws": [spec or {"spec": spec}, ...]}`)
or a dex, is read by the dex's own door: `dex.is_dex_path` and `imports.is_bundle` see it, `dex.files` makes it a dex
of laws alone (`gsd-dex-1`, `made_by.hand_fed`, each law validated, its id its spec's fingerprint, a law fed twice one
law), and the controller's dex pass reads it in on its next pass (`dex.absorb`, `study_seed.seed`), into the study's
campaign of what is read in. Its laws carry no reading, so every one is run here from the first size
(`register.mode_for(hand_fed=True)`: "hand fed: laws with no reading of their own, each run here as a law of a dex
is"), and the dex check reads each as it would a law of any dex. Its record says `hand_fed` (`study_seed.hand_fed`),
the Dex page's list of the import folder says *hand fed*, Now researching says "a hand-fed law, read here", and the
study's start says "the hand-fed laws of known_answers.json ... read in at the study's start". Once read here, its
readings go into this folder's dex, so the next study that reads that dex checks it against them. A law of a term its
study leaves out cannot run there, hand fed or not, and is said so (the engine stops it as `invalid_spec`; the dex
check's `cannot_run`).

**The five laws of known answer ship hand fed**: `graph_scale_dynamics/resources/hand_fed/known_answers.json`
(packaged, `pyproject.toml`), the criterion's laws in its order (`hand_fed.known_answers`, a test holding the two
equal), read only when put in an import folder. Read in, the lattice law P1 leads the zones as 903 has it
(`dex_check.known_first`), and only then: before 1001 it led whenever a dex was read in, whether or not it held P1.

**The word leaves the pages.** The group letter C reads *hand fed* (Now researching, the Campaigns page's *hand-fed
laws of known answer (before 1001)*), the Dex page's running laws and their side read *hand fed*
(`zone_live.CONTROLS`), the law page reads "hand fed P1 of campaign ...", the study's tick reads "known answers" with
the words of a folder made before 1001, the Campaigns table's verdict reads "known answers: pass", the hours bar and
the Map page's zone words name "the lattice law of known answer", and the zone's words "laws of known answer never
chosen here". A bundle's readers keep their words for what a bundle holds (`tools/study_187_reading.py`,
`tools/score_list.py`, `tools/disordered_reading.py`).

## What the controls did that nothing else does

Read first, as the plan asked, and each kept, made general or said gone.

* **The campaign** (`operations/standing_controls.py`): kept for a folder that holds it; its spec (`campaign_spec`)
  kept for `tools/positive_control.py sandbox`, which runs the known answers with no fleet; its words for the law page
  (`said_of`).
* **The verdict** (`research/control_verdict.py`, `tools/positive_control.py check`): kept, to judge a bundle that
  holds the controls (189's will).
* **The criteria** (`controls_criterion_2.json`, `controls_criterion_3.json`, the positive control's): kept, committed
  readings, and the hand-fed file is the second's laws.
* **The Home panel's tick** (`study-controls`, "known answers: pass"): kept for a folder that holds the campaign; a
  new folder has none, and its check is the dex's (the Dex page: confirmed, denied, unmatched).
* **The chain started at the answer** (`given_start_by_law`, two chains a seed, one from empty and one at the answer)
  and **the controls' run length** (four times the base's sweeps, to sixteen): **gone for a new folder**. A hand-fed
  law runs the study's starts under the study's run length and its certificate, as any law of a dex. The sandbox says
  what that costs the known answers (below).

## The sandbox: the five hand fed into a study of 189's design

A folder made on this tree (`.study_hand_fed`, a schema of its own, two workers, 1,200 s), 189's design, the
known-answers file put in its import folder before the start. The start read it in ("the hand-fed laws of
known_answers.json ... read in at the study's start: 5 laws"; the line before this build's last change still said
"the dex"); no campaign of the standing controls was made; the five went into campaign 7, the study's campaign of what
is read in, the register "every law" with the hand-fed words.

In 1,200 s the five read as follows, each by the study's own rules (its starts, its run length, a reading only where
every seed certifies):

| law | the criterion's role | here |
|---|---|---|
| P1, the lattice law at beta 2 | positive | refused at N=64: 0 of 3 seeds certified at the ceiling, and its longer chain did not come to rest either |
| P2, the lattice law at beta 4 | positive | the same, at N=64 |
| N1 | negative | the same, at N=64 |
| N2 | negative | certified at 64 and 256; at 1,024 stopped by its budget, 0 of 3 seeds certified, its longer chain running at the wall |
| C1, the cubic law | positive | cannot run here: `ollivier_curvature` is not among 189's terms |

The dex check read them as it reads any law of a dex with no record to compare: "verifying the dex first: 4 of 5 laws
read again (0 confirmed, 0 denied, 4 with no chain to compare); no law is taken into focus before every law has read".
What the known answers were positive for was the chain started at their answer, run four to sixteen times longer than
a study's: from the study's starts and run length the two lattice laws do not come to rest at 64, so under the rule
that a reading exists only where every seed certifies (989) they are refused at the first size. Hand fed, they are
read as the study reads anything; they are no control of it. The control is the dex: a study's own laws, read and
certified under its rules, read again by the next. Two things follow for the operator. Laws put in a running study's
import folder hold its focus until each has read, as a dex does (the blind draw runs on). And P1 still leads the zones
once it is read in (903), though here it is refused at 64: its zone would search around a law the study cannot read.
Asked: let P1 lead no more, a law of known answer chosen as any other law is (recommended), or keep 903's order.

## The tests

`tests/unit/test_a_law_is_hand_fed_through_the_import_folder.py`: the shipped file is the criterion's five in its
order; a list in the import folder is a dex of laws alone, hand fed, every shape of a list read alike, a dex.json passed
as it is, what is no list of laws refused by name; the register's words; the seed records' hand-fed laws.
`tests/integration/test_a_hand_fed_law_is_read_in_and_run_postgres.py`: 189's design started, nothing made of the
controls, nothing leading the zones; the file absorbed once, its five in the study's own campaign, hand fed, every law
run; P1 leading the zones once read in; four laws admitted and run from 64, C1 stopped as a law this folder cannot run.
`tests/integration/test_the_standing_controls_postgres.py`: no new folder is given them; a folder that holds them
keeps them, given what it lacks, each given chain still at its answer; one deleted is not made again.
`tests/unit/test_a_control_is_never_barred.py`: a kept campaign's exemption still read by the engine; none made.
`tests/integration/test_a_dex_s_keepers_are_parked_and_what_changes_a_lattice_is_searched_postgres.py`: the lattice
law, now hand fed beside the dex, is read, classed a keeper and parked with no step and no push, as before.
`tests/unit/test_the_controls_stop_at_the_study_s_top.py` is gone with the cap it tested. The words: the Dex page's
roles and sides, the zone's words, the law groups in Now researching (`tests/ui/dashboard_smoke.js`), the law page of
a law of known answer (`tests/ui/door_check.js`).

## Verification

5026 passed, 41 skipped in 2074.57s (3 lanes at once)
